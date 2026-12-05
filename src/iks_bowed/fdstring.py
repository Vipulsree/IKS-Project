"""
fdstring.py -- finite-difference time-domain solver for a bowed stiff string.

Scheme
------
With  k = 1/fs  (time step) and  h  (grid spacing), using
    delta_tt u   = (u^{n+1} - 2u^n + u^{n-1})/k^2
    delta_tc u   = (u^{n+1} - u^{n-1})/(2k)         (centred)
    delta_tb u   = (u^n - u^{n-1})/k                (backward)
    delta_xx u_l = (u_{l+1} - 2u_l + u_{l-1})/h^2
    delta_xxxx   = delta_xx delta_xx
the PDE

    u_tt = gamma^2 u_xx - kappa^2 u_xxxx - 2 sigma0 u_t + 2 sigma1 u_txx
           + f_ext/(rho A)

discretises to the explicit update

 (1+sigma0 k) u^{n+1} = 2 u^n - (1-sigma0 k) u^{n-1}
                        + (gamma^2 k^2 + 2 sigma1 k) D u^n
                        - kappa^2 k^2 D^2 u^n
                        - 2 sigma1 k D u^{n-1}
                        + (k^2/(rho A)) f_ext

where D = delta_xx.  Simply-supported ends (u = u_xx = 0) are imposed by
keeping u_0 = u_N = 0 and (D u)_0 = (D u)_N = 0, which makes D^2 the correct
pinned biharmonic operator automatically.

Stability
---------
Von Neumann analysis of the above gives the grid-spacing condition

    h >= h_min = sqrt( ( (gamma^2 k^2 + 4 sigma1 k)
                        + sqrt( (gamma^2 k^2 + 4 sigma1 k)^2
                                + 16 kappa^2 k^2 ) ) / 2 )

which reduces to the Courant condition h >= gamma k when kappa, sigma1 -> 0.

Bow coupling
------------
The bow acts at x_B = beta L through a linear interpolant I (so beta is not
quantised by the grid) and the force is distributed by the matching spreading
operator J = I/h.  Writing A for the bow-point value of the force-free
update, the relative velocity v = I u_t(x_B) - v_bow satisfies the scalar
implicit equation

    g(v) = v + Bn * phi(v) - b = 0 ,
    Bn   = k F_B ((1-a)^2 + a^2) / ( 2 (1+sigma0 k) rho A h ),
    b    = (A - I u^{n-1})/(2k) - v_bow .

Because |phi| <= 1 we have g(b-Bn) <= 0 <= g(b+Bn): a root always exists
inside [b-Bn, b+Bn].  Newton iteration seeded with the previous sample value
of v tracks the physical stick-slip branch; bisection on that bracket is the
guaranteed fallback.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import numpy as np

from .bow import BowParams
from .strings import StringParams

__all__ = ["BowedStringFD", "JawariContact", "stable_grid"]


def max_stable_k(sp: StringParams, h: float, gamma2: Optional[float] = None) -> float:
    """
    Largest stable time step for a *given* grid spacing (the inverse of the
    usual stability relation), for the undamped case sigma1 = 0:

        h^2 = ( gamma^2 k^2 + sqrt(gamma^4 k^4 + 16 kappa^2 k^2) ) / 2
        =>  k = h^2 / sqrt( 4 kappa^2 + h^2 gamma^2 )

    Needed by the convergence study: refining the grid through ``fs`` alone
    makes N = floor(L/h_min) jump, so the Courant number lands at a
    different, essentially arbitrary value at every refinement level, and the
    dispersion-error prefactor (which vanishes as the Courant number tends to
    one) varies from point to point.  Holding a fixed stability margin
    instead isolates the true order of accuracy.
    """
    g2 = sp.gamma2 if gamma2 is None else gamma2
    return h * h / math.sqrt(4.0 * sp.kappa2 + h * h * g2)


def discrete_mode_frequencies(
    sp: StringParams, h: float, k: float, n_modes: int = 12,
    gamma2: Optional[float] = None,
) -> np.ndarray:
    """
    Exact eigenfrequencies *of the discrete scheme* (undamped case).

    For the pinned grid the spatial operator delta_xx has eigenvalues
    -s_p with

        s_p = (4/h^2) sin^2( p pi h / 2L ) ,

    and delta_xxxx therefore has s_p^2.  Substituting a solution
    u^n = z^n into the undamped update gives

        z^2 - (2 - q_p) z + 1 = 0 ,  q_p = k^2 ( gamma^2 s_p + kappa^2 s_p^2 )

    whose roots lie on the unit circle (the scheme is lossless) at
    z = exp(i omega_p k) with

        omega_p = (2/k) arcsin( (k/2) sqrt( gamma^2 s_p + kappa^2 s_p^2 ) ) .

    Comparing this with the continuous omega_p isolates the numerical
    dispersion error exactly, with no spectral-estimation noise, and is
    therefore the right way to measure the order of accuracy.
    """
    g2 = sp.gamma2 if gamma2 is None else gamma2
    p = np.arange(1, n_modes + 1, dtype=float)
    s = (4.0 / (h * h)) * np.sin(p * math.pi * h / (2.0 * sp.length)) ** 2
    root = np.sqrt(g2 * s + sp.kappa2 * s * s)
    arg = np.clip(0.5 * k * root, -1.0, 1.0)
    return (2.0 / k) * np.arcsin(arg) / (2.0 * math.pi)


def stable_grid(sp: StringParams, fs: float, gamma2: Optional[float] = None):
    """Return (h, N) satisfying the stability bound, with N = L/h cells."""
    k = 1.0 / fs
    g2 = sp.gamma2 if gamma2 is None else gamma2
    p = g2 * k * k + 4.0 * sp.sigma1 * k
    h_min = math.sqrt(0.5 * (p + math.sqrt(p * p + 16.0 * sp.kappa2 * k * k)))
    n = int(math.floor(sp.length / h_min))
    if n < 6:
        raise ValueError(
            f"string {sp.name!r}: only {n} grid cells at fs={fs} Hz; "
            "raise the sample rate"
        )
    return sp.length / n, n


@dataclass
class JawariContact:
    """
    Optional one-sided obstacle a short distance from the bridge, modelling
    the grazing contact of the string with the broad flat bridge (jawari)
    used on several Indian instruments.  Penalty contact force

        f_c = K * max(-(u + gap), 0)^exponent      (acting upwards)

    Treated explicitly, so stiffness must stay modest for stability.
    """

    position: float = 0.03      # distance from bridge, m
    gap: float = 1.0e-5         # clearance, m
    stiffness: float = 1.0e8    # K, N/m^exponent
    exponent: float = 1.5       # Hertzian-like


class BowedStringFD:
    """One bowed stiff string, steppable so it can be coupled to a body."""

    def __init__(
        self,
        sp: StringParams,
        fs: float,
        bow: BowParams,
        jawari: Optional[JawariContact] = None,
        gamma2_max: Optional[float] = None,
        n_cells: Optional[int] = None,
    ) -> None:
        self.sp = sp
        self.fs = float(fs)
        self.k = 1.0 / self.fs
        self.bow = bow
        self.jawari = jawari

        # grid sized for the largest tension that will be used (gamaka glides)
        if n_cells is not None:
            self.h, self.N = sp.length / n_cells, int(n_cells)
            h_ok, _ = stable_grid(sp, fs, gamma2_max)
            if self.h < h_ok * (1.0 - 1e-9):
                raise ValueError(
                    f"n_cells={n_cells} gives h={self.h:.3e} m, below the "
                    f"stability bound {h_ok:.3e} m at fs={fs:.0f} Hz"
                )
        else:
            self.h, self.N = stable_grid(sp, fs, gamma2_max)
        self.inv_h2 = 1.0 / (self.h * self.h)

        k, s0 = self.k, sp.sigma0
        self.inv1ps0k = 1.0 / (1.0 + s0 * k)
        self.c_prev = (1.0 - s0 * k) * self.inv1ps0k
        self.two_s1k = 2.0 * sp.sigma1 * k
        self.k2kap2 = sp.kappa2 * k * k
        self.k2 = k * k
        self.set_gamma2(sp.gamma2)

        # state buffers
        n = self.N + 1
        self.u = np.zeros(n)
        self.u_prev = np.zeros(n)
        self.u_next = np.zeros(n)
        self.d = np.zeros(n)
        self.d_prev = np.zeros(n)
        self.dd = np.zeros(n)

        self.bow_width = getattr(bow, "width", 0.0)
        self.set_beta(bow.beta)

        # force distribution constant  k^2 / ((1+sigma0 k) rho A h)
        self.c_force = self.k2 * self.inv1ps0k / (sp.mu * self.h)

        if jawari is not None:
            self.l_jaw = max(1, min(self.N - 1, int(round(jawari.position / self.h))))

        self.v_rel = 0.0
        self.newton_failures = 0

    # -- configuration -------------------------------------------------------
    def set_gamma2(self, gamma2: float) -> None:
        """Set (possibly time-varying) tension via gamma^2 = T/(rho A)."""
        self.c_d = (gamma2 * self.k2 + self.two_s1k) * self.inv1ps0k
        self.c_dd = self.k2kap2 * self.inv1ps0k
        self.c_d_prev = self.two_s1k * self.inv1ps0k
        self.c_u = 2.0 * self.inv1ps0k
        self.gamma2 = gamma2
        self.tension = gamma2 * self.sp.mu

    def set_beta(self, beta: float, width: Optional[float] = None) -> None:
        """
        Place the bow at x_B = beta L, contacting the string over a ribbon of
        width ``width`` metres.

        Why the width matters.  A point contact is the usual idealisation,
        but it leaves the Helmholtz corner perfectly sharp, and a sharp
        corner carries enough high-frequency ripple to trigger a *second*
        slip within each period.  Velocity-dependent friction models are
        known to over-predict this multiple slipping; Woodhouse (2003) showed
        that a thermal friction model, in which the rosin's state depends on
        contact temperature rather than on instantaneous velocity, suppresses
        it.  Rather than implement thermal friction, this model keeps the
        other physical smoothing mechanism that a point contact discards: a
        real bow hair ribbon is 8-10 mm wide, so the friction force is
        distributed over a finite arc of the string and the corner is
        integrated over that arc on every pass.

        The force is distributed with a raised-cosine weighting W summing to
        one; W plays the role of the interpolation operator I, the spreading
        operator is J = W/h, and the scalar bow equation is unchanged apart
        from the coupling constant I.J = sum(W^2)/h.
        """
        if width is not None:
            self.bow_width = max(width, 0.0)
        w_half = 0.5 * getattr(self, "bow_width", 0.0)
        x_b = beta * self.sp.length
        self.beta = beta

        if w_half < self.h:
            # narrower than one cell: fall back to linear interpolation
            lb = int(math.floor(x_b / self.h))
            lb = max(1, min(self.N - 2, lb))
            a = x_b / self.h - lb
            idx = np.array([lb, lb + 1])
            w = np.array([1.0 - a, a])
        else:
            lo = max(1, int(math.ceil((x_b - w_half) / self.h)))
            hi = min(self.N - 1, int(math.floor((x_b + w_half) / self.h)))
            if hi <= lo:
                hi = min(self.N - 1, lo + 1)
            idx = np.arange(lo, hi + 1)
            xi = idx * self.h
            w = 0.5 * (1.0 + np.cos(np.pi * np.clip((xi - x_b) / w_half, -1, 1)))
            tot = w.sum()
            w = w / tot if tot > 0 else np.ones_like(w) / len(w)

        self.bow_idx = idx
        self.bow_w = w
        self.i_dot_j = float(np.sum(w ** 2)) / self.h
        # kept for the two-point case so the diagnostics stay readable
        self.l_b = int(idx[0])

    # -- one time step -------------------------------------------------------
    def step(self, f_bow: float, v_bow: float) -> Tuple[float, float, float]:
        """
        Advance one sample.

        Returns (f_bridge, v_bowpoint, v_rel): transverse force on the bridge
        [N], bow-point transverse velocity [m/s], bow-string relative
        velocity [m/s].
        """
        N = self.N
        u, up, un = self.u, self.u_prev, self.u_next
        d, dp, dd = self.d, self.d_prev, self.dd
        ih2 = self.inv_h2

        # D u^n  with pinned BC  (d[0] = d[N] = 0)
        np.subtract(u[2:N + 1], 2.0 * u[1:N], out=d[1:N])
        d[1:N] += u[0:N - 1]
        d[1:N] *= ih2
        # D^2 u^n
        np.subtract(d[2:N + 1], 2.0 * d[1:N], out=dd[1:N])
        dd[1:N] += d[0:N - 1]
        dd[1:N] *= ih2

        # force-free explicit update
        un[1:N] = (
            self.c_u * u[1:N]
            - self.c_prev * up[1:N]
            + self.c_d * d[1:N]
            - self.c_dd * dd[1:N]
            - self.c_d_prev * dp[1:N]
        )
        un[0] = 0.0
        un[N] = 0.0

        # --- bow interaction (implicit, scalar) ---
        bidx, bw = self.bow_idx, self.bow_w
        a_free = float(np.dot(bw, un[bidx]))
        u_prev_bow = float(np.dot(bw, up[bidx]))
        twok = 2.0 * self.k
        b = (a_free - u_prev_bow) / twok - v_bow
        if f_bow > 1e-12:
            bn = (
                self.k * f_bow * self.i_dot_j
                * self.inv1ps0k / (2.0 * self.sp.mu)
            )
            v = self._solve_friction(b, bn)
            self.v_rel = v
            fr = f_bow * self.bow.friction.phi(v)
            un[bidx] -= (self.c_force * fr) * bw
        else:
            self.v_rel = b

        # --- optional jawari (one-sided) contact ---
        if self.jawari is not None:
            lj = self.l_jaw
            pen = -(un[lj] + self.jawari.gap)
            if pen > 0.0:
                fc = self.jawari.stiffness * pen ** self.jawari.exponent
                un[lj] += self.c_force * fc

        # bridge force  F = T du/dx at x=0,  approximated by T u_1 / h
        f_bridge = self.tension * un[1] / self.h
        v_bowpoint = (float(np.dot(bw, un[bidx])) - u_prev_bow) / twok

        # rotate buffers
        self.u_prev, self.u, self.u_next = u, un, up
        self.d_prev, self.d = d, dp
        return f_bridge, v_bowpoint, self.v_rel

    def _solve_friction(self, b: float, bn: float) -> float:
        """
        Solve g(v) = v + bn*phi(v) - b = 0.

        Stage 1: Newton, seeded with the previous sample value of v and with
        the step clamped to the bracket [b-bn, b+bn] in which a root is
        guaranteed to lie (since |phi| <= 1).

        Stage 2 (fallback, used at a small fraction of slip transitions where
        g is non-monotonic and up to three roots coexist -- the Friedlander
        ambiguity): locate every sign change on a coarse scan of the bracket
        and keep the root nearest the previous v, i.e. the branch-continuous
        one.  This is what makes stick-slip hysteresis resolve the ambiguity,
        following McIntyre and Woodhouse (1979).
        """
        fric = self.bow.friction
        lo, hi = b - bn, b + bn
        v = self.v_rel
        if not (lo <= v <= hi):
            v = b
        for _ in range(30):
            g = v + bn * fric.phi(v) - b
            gp = 1.0 + bn * fric.dphi(v)
            if abs(gp) < 1e-9:
                break
            dv = -g / gp
            v_new = v + dv
            if v_new < lo:
                v_new = 0.5 * (v + lo)
            elif v_new > hi:
                v_new = 0.5 * (v + hi)
            converged = abs(v_new - v) <= 1e-13 + 1e-12 * abs(v_new)
            v = v_new
            if converged:
                return v
        self.newton_failures += 1
        return self._branch_root(b, bn, lo, hi)

    def _branch_root(self, b: float, bn: float, lo: float, hi: float) -> float:
        """All roots on [lo, hi]; return the one closest to the previous v."""
        fric = self.bow.friction
        m = 33
        vs = [lo + (hi - lo) * i / (m - 1) for i in range(m)]
        gs = [v + bn * fric.phi(v) - b for v in vs]
        best, best_d = None, float("inf")
        v_old = self.v_rel
        for i in range(m - 1):
            if gs[i] == 0.0:
                r = vs[i]
            elif (gs[i] < 0.0) != (gs[i + 1] < 0.0):
                a, c, ga = vs[i], vs[i + 1], gs[i]
                for _ in range(50):
                    mid = 0.5 * (a + c)
                    gm = mid + bn * fric.phi(mid) - b
                    if (gm < 0.0) == (ga < 0.0):
                        a, ga = mid, gm
                    else:
                        c = mid
                r = 0.5 * (a + c)
            else:
                continue
            dd = abs(r - v_old)
            if dd < best_d:
                best, best_d = r, dd
        return best if best is not None else b

    # -- diagnostics ---------------------------------------------------------
    def energy(self) -> float:
        """
        Discrete energy of the scheme.  With sigma0 = sigma1 = 0 and no bow
        this quantity is conserved to machine precision, which is the primary
        correctness test of the solver.

            H = mu/2 h sum ((u^{n+1}-u^n)/k)^2
              + T/2  h sum (dxp u^{n+1})(dxp u^n)
              + EI/2 h sum (D u^{n+1})(D u^n)
        """
        sp, h, k = self.sp, self.h, self.k
        u1, u0 = self.u, self.u_prev          # after rotation u is newest
        N = self.N
        kin = 0.5 * sp.mu * h * float(np.sum(((u1 - u0) / k) ** 2))
        dx1 = np.diff(u1) / h
        dx0 = np.diff(u0) / h
        pot = 0.5 * self.tension * h * float(np.sum(dx1 * dx0))
        d1 = np.zeros_like(u1)
        d0 = np.zeros_like(u0)
        d1[1:N] = (u1[2:] - 2 * u1[1:N] + u1[:N - 1]) * self.inv_h2
        d0[1:N] = (u0[2:] - 2 * u0[1:N] + u0[:N - 1]) * self.inv_h2
        stiff = 0.5 * sp.youngs * sp.inertia * h * float(np.sum(d1 * d0))
        return kin + pot + stiff

    def pluck(self, position: float = 0.3, amplitude: float = 1e-4) -> None:
        """Raised-cosine initial displacement (for energy and decay tests)."""
        x = np.arange(self.N + 1) * self.h
        xc = position * self.sp.length
        w = 0.1 * self.sp.length
        mask = np.abs(x - xc) <= w
        self.u[:] = 0.0
        self.u[mask] = amplitude * 0.5 * (
            1.0 + np.cos(np.pi * (x[mask] - xc) / w)
        )
        self.u[0] = self.u[-1] = 0.0
        self.u_prev[:] = self.u

    # -- batch run -----------------------------------------------------------
    def run(
        self,
        n_samples: int,
        f_bow: np.ndarray,
        v_bow: np.ndarray,
        snapshot_every: int = 0,
        gamma2_traj: Optional[np.ndarray] = None,
    ) -> Dict[str, np.ndarray]:
        f_bridge = np.zeros(n_samples)
        v_point = np.zeros(n_samples)
        v_rel = np.zeros(n_samples)
        snaps, snap_t = [], []
        for n in range(n_samples):
            if gamma2_traj is not None:
                self.set_gamma2(float(gamma2_traj[n]))
            f_bridge[n], v_point[n], v_rel[n] = self.step(
                float(f_bow[n]), float(v_bow[n])
            )
            if snapshot_every and n % snapshot_every == 0:
                snaps.append(self.u.copy())
                snap_t.append(n / self.fs)
        out = {
            "f_bridge": f_bridge,
            "v_point": v_point,
            "v_rel": v_rel,
            "x": np.arange(self.N + 1) * self.h,
        }
        if snaps:
            out["snapshots"] = np.asarray(snaps)
            out["snapshot_t"] = np.asarray(snap_t)
        return out
