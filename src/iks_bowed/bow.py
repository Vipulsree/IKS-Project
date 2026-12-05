"""
bow.py -- the bow-string frictional interaction (the nonlinear heart of the
model) and the bowing gesture.

Physics
-------
The rosined bow hair couples to the string through dry friction.  The force
exerted on the string depends on the *relative* sliding velocity

    v_rel = u_t(x_B, t) - v_bow(t)

through a characteristic  f = -F_B * phi(v_rel).  Two characteristics are
provided:

1.  ``HyperbolicFriction`` -- the classical Friedlander / Schelleng curve

        mu(v) = mu_d + (mu_s - mu_d) / (1 + |v|/v0)

    This is the form used in analytic (Raman / Schelleng / McIntyre-Woodhouse)
    treatments.  It is *discontinuous* at v = 0, which is exactly what makes
    the stick-slip transition sharp -- and exactly what makes a naive
    time-stepping scheme ambiguous (the Friedlander ambiguity: up to three
    intersections of the friction curve with the string's load line).

2.  ``RegularisedFriction`` -- the smooth, odd, single-humped characteristic

        phi(v) = sqrt(2a) * v * exp(-a v^2 + 1/2),    max|phi| = 1 at
        v = +-1/sqrt(2a)

    used for the time-domain solver.  It is C^infinity, so the implicit
    equation at the bow point has a unique, Newton-solvable root for small
    bow force, and the physical hysteresis branch is tracked by seeding
    Newton with the previous sample's solution.  ``a`` sets the sharpness;
    1/sqrt(2a) is the relative velocity of peak friction.

With this normalisation the single parameter ``F_B`` absorbs the product of
normal bow force and peak friction coefficient, i.e. F_B = mu_s * F_N.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np

__all__ = [
    "RegularisedFriction",
    "HyperbolicFriction",
    "BowParams",
    "BowGesture",
]


@dataclass
class RegularisedFriction:
    """phi(v) = sqrt(2a) v exp(-a v^2 + 1/2);  |phi| <= 1."""

    a: float = 100.0

    @property
    def v_peak(self) -> float:
        """Relative velocity at which friction is maximal."""
        return 1.0 / math.sqrt(2.0 * self.a)

    def phi(self, v: float) -> float:
        return math.sqrt(2.0 * self.a) * v * math.exp(-self.a * v * v + 0.5)

    def dphi(self, v: float) -> float:
        return (
            math.sqrt(2.0 * self.a)
            * math.exp(-self.a * v * v + 0.5)
            * (1.0 - 2.0 * self.a * v * v)
        )

    def phi_vec(self, v: np.ndarray) -> np.ndarray:
        return np.sqrt(2.0 * self.a) * v * np.exp(-self.a * v * v + 0.5)


@dataclass
class HyperbolicFriction:
    """
    Classical Friedlander characteristic, used for *analysis* only
    (Schelleng's force bounds, Raman's graphical construction).
    """

    mu_s: float = 0.8
    mu_d: float = 0.3
    v0: float = 0.05

    def mu(self, v: np.ndarray | float) -> np.ndarray | float:
        av = np.abs(v)
        return self.mu_d + (self.mu_s - self.mu_d) / (1.0 + av / self.v0)

    def force(self, v: np.ndarray | float, f_normal: float) -> np.ndarray | float:
        return f_normal * np.sign(v) * self.mu(v)


@dataclass
class BowParams:
    """
    Bowing condition.

    beta      : contact point as a fraction of the speaking length measured
                from the bridge (x_B = beta * L).  Indian bowed instruments
                are played with the bow close to the bridge; beta ~ 0.08-0.15
                for the sarangi.
    v_bow     : bow transverse velocity, m/s (steady value)
    f_bow     : effective bow force parameter mu_s * F_N, N
    width     : bow hair ribbon width, m
    friction  : the regularised characteristic
    """

    beta: float = 0.12
    v_bow: float = 0.12
    f_bow: float = 0.5
    width: float = 8.0e-3
    """
    Width of the bow-hair ribbon in contact with the string, m.  A real bow
    is flattened against the string over roughly 8-10 mm; treating the
    contact as a mathematical point leaves the Helmholtz corner sharp enough
    to trigger spurious secondary slips (see BowedStringFD.set_beta).
    """
    friction: RegularisedFriction = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.friction is None:
            self.friction = RegularisedFriction()


@dataclass
class BowGesture:
    """
    Time envelopes for bow force and bow velocity.

    A real stroke is not a step: the player builds normal force over a few
    tens of milliseconds, holds, and releases.  ``attack``/``release`` are
    raised-cosine ramps.  ``vibrato_*`` optionally modulate bow velocity.
    """

    attack: float = 0.04          # s, raised-cosine rise
    release: float = 0.03         # s, raised-cosine fall
    bow_off: Optional[float] = None
    """
    Time at which the bow starts to leave the string.  If ``None`` the
    release is placed at the very end of the buffer, giving a continuously
    bowed tone.  Setting it earlier leaves a stretch of *free decay* at the
    end, which is what a decay-time measurement needs: while the bow is
    still on the string the amplitude is sustained by energy input and no
    T60 is defined.
    """
    sustain_level: float = 1.0
    f_rise_first: bool = True     # force leads velocity slightly (realistic)
    noise_frac: float = 0.0       # fractional broadband force noise
    seed: int = 12345

    def envelopes(self, n: int, fs: float, bp: BowParams):
        t = np.arange(n) / fs
        dur = n / fs
        env = np.zeros(n)

        na = max(int(self.attack * fs), 1)
        nr = max(int(self.release * fs), 1)
        off = dur - self.release if self.bow_off is None else self.bow_off
        n_off = int(np.clip(off * fs, na, n))

        na = min(na, n_off)
        if na > 0:
            env[:na] = 0.5 * (1.0 - np.cos(np.pi * np.arange(na) / na))
        env[na:n_off] = 1.0
        n_end = min(n_off + nr, n)
        if n_end > n_off:
            k = np.arange(n_end - n_off)
            env[n_off:n_end] = 0.5 * (1.0 + np.cos(np.pi * k / nr))
        env[n_end:] = 0.0
        env *= self.sustain_level

        f_env = env.copy()
        v_env = env.copy()
        if self.f_rise_first:
            # velocity ramps a little later than force: pre-slip then catch
            shift = max(int(0.15 * self.attack * fs), 1)
            v_env = np.concatenate([np.zeros(shift), env[:-shift]])

        if self.noise_frac > 0.0:
            rng = np.random.default_rng(self.seed)
            f_env = f_env * (
                1.0 + self.noise_frac * rng.standard_normal(n)
            ).clip(0.0, None)

        return t, bp.f_bow * f_env, bp.v_bow * v_env


# --------------------------------------------------------------------------
# Schelleng's force bounds (for comparison with the simulated playability map)
# --------------------------------------------------------------------------
def schelleng_max_force(
    impedance: float, v_bow: float, beta: float, fr: HyperbolicFriction
) -> float:
    """
    Upper bound on bow force for Helmholtz motion, after Schelleng (1973):

        F_max = 2 Z v_bow / ( beta (mu_s - mu_d) )

    Above it the string cannot be released at the right instant and the
    motion collapses into an irregular ("raucous") regime.  Note the
    F_max ~ beta^-1 scaling, which is the robust, parameter-free prediction.
    """
    return 2.0 * impedance * v_bow / (beta * (fr.mu_s - fr.mu_d))


def schelleng_min_force(
    impedance: float,
    v_bow: float,
    beta: float,
    fr: HyperbolicFriction,
    resistance: float,
) -> float:
    """
    Lower bound on bow force, after Schelleng (1973):

        F_min = Z^2 v_bow / ( 2 beta^2 R (mu_s - mu_d) )

    where ``resistance`` R is the effective resistive termination at the
    bridge.  Below F_min the Helmholtz corner cannot trigger the next slip
    and the tone becomes a "surface sound".  The robust prediction is the
    F_min ~ beta^-2 scaling; the constant depends on how R is defined, so
    in this study the absolute level is fitted to the simulation and only
    the exponent is treated as a test of the theory.
    """
    return (impedance ** 2) * v_bow / (
        2.0 * beta ** 2 * resistance * (fr.mu_s - fr.mu_d)
    )
