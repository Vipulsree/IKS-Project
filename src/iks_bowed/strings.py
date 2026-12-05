"""
strings.py -- material / geometric description of a single string and the
closed-form modal theory used to validate the numerical solver.

Governing equation (stiff, damped, transversely vibrating string)

    rho*A u_tt = T u_xx - E*I u_xxxx - 2 rho*A sigma0 u_t
                 + 2 rho*A sigma1 u_txx + f_ext(x,t)

written in the normalised form used by the finite-difference solver

    u_tt = gamma^2 u_xx - kappa^2 u_xxxx - 2 sigma0 u_t + 2 sigma1 u_txx
           + f_ext/(rho A)

with   gamma^2 = T/(rho A)        [m^2/s^2]   (transverse wave speed squared)
       kappa^2 = E I/(rho A)      [m^4/s^2]   (bending stiffness parameter)
       sigma0  [1/s]      frequency-independent damping
       sigma1  [m^2/s]    frequency-dependent (viscoelastic) damping
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

__all__ = ["StringParams", "damping_from_t60", "modal_frequencies"]


@dataclass
class StringParams:
    """
    A single string.  Tension is *derived* from the requested fundamental so
    that every instrument can be specified musically (by svara) rather than
    mechanically.
    """

    name: str
    f0: float               # target fundamental, Hz (ideal-string value)
    length: float           # speaking length, m
    diameter: float         # effective diameter, m
    density: float          # effective volumetric density, kg/m^3
    youngs: float           # Young's modulus, Pa
    material: str = "steel"
    t60_low: float = 6.0    # 60 dB decay time at DC, s
    t60_high: float = 1.2   # 60 dB decay time at f_ref, s
    f_ref: float = 2000.0   # reference frequency for t60_high, Hz
    svara: str = ""         # musical label, e.g. "Sa", "Pa"

    # filled in __post_init__
    sigma0: float = field(init=False, default=0.0)
    sigma1: float = field(init=False, default=0.0)

    def __post_init__(self) -> None:
        self.sigma0, self.sigma1 = damping_from_t60(
            self.t60_low, self.t60_high, self.f_ref, self
        )

    # -- physically well-posed constructor ----------------------------------
    @classmethod
    def from_targets(
        cls,
        name: str,
        f0: float,
        length: float,
        diameter: float,
        stress: float,
        b_target: float,
        material: str = "wound",
        t60_low: float = 4.0,
        t60_high: float = 0.8,
        f_ref: float = 2000.0,
        svara: str = "",
    ) -> "StringParams":
        """
        Build a string from *musical* and *engineering* targets rather than
        from raw material constants.

        A plain homogeneous string has only one free parameter once the pitch
        and speaking length are fixed: its working stress is forced to

            sigma = T/A = rho (2 L f0)^2 ,

        independent of diameter.  Short, low-pitched strings therefore come
        out absurdly slack if modelled as plain gut -- which is precisely why
        real instruments use *loaded* or *wire-wound* strings for their lower
        courses.  A wound string is a composite: the winding adds mass
        without adding much bending stiffness, so its effective density and
        its effective bending modulus must be specified separately.

        This constructor inverts the two relations

            sigma   = rho_eff (2 L f0)^2            -> rho_eff
            B       = pi^2 E_eff I / (T L^2)        -> E_eff

        so the caller specifies the working stress (keeping the string safely
        below breaking stress) and the inharmonicity coefficient (keeping the
        partials where they physically belong).  For a plain gut string the
        constructor returns E_eff ~ 6 GPa and rho_eff ~ 1300 kg/m^3, i.e. it
        reproduces the real material, which is the consistency check that
        justifies using it for the wound courses too.
        """
        two_lf = 2.0 * length * f0
        density = stress / (two_lf * two_lf)
        area = math.pi * diameter ** 2 / 4.0
        inertia = math.pi * diameter ** 4 / 64.0
        tension = stress * area
        youngs = b_target * tension * length ** 2 / (math.pi ** 2 * inertia)
        return cls(
            name=name, f0=f0, length=length, diameter=diameter,
            density=density, youngs=youngs, material=material,
            t60_low=t60_low, t60_high=t60_high, f_ref=f_ref, svara=svara,
        )

    # -- geometry / mechanics ------------------------------------------------
    @property
    def area(self) -> float:
        """Cross-sectional area A = pi d^2 / 4  [m^2]."""
        return math.pi * self.diameter ** 2 / 4.0

    @property
    def inertia(self) -> float:
        """Second moment of area I = pi d^4 / 64  [m^4]."""
        return math.pi * self.diameter ** 4 / 64.0

    @property
    def mu(self) -> float:
        """Linear mass density rho*A  [kg/m]."""
        return self.density * self.area

    @property
    def tension(self) -> float:
        """T = mu (2 L f0)^2  [N]  -- inverts the ideal-string law."""
        return self.mu * (2.0 * self.length * self.f0) ** 2

    @property
    def c(self) -> float:
        """Transverse wave speed sqrt(T/mu)  [m/s]."""
        return math.sqrt(self.tension / self.mu)

    @property
    def gamma2(self) -> float:
        return self.tension / self.mu

    @property
    def kappa2(self) -> float:
        return self.youngs * self.inertia / self.mu

    @property
    def impedance(self) -> float:
        """Characteristic (wave) impedance Z = sqrt(T mu) = mu c  [kg/s]."""
        return math.sqrt(self.tension * self.mu)

    @property
    def inharmonicity(self) -> float:
        """
        Classical inharmonicity coefficient

            B = pi^2 E I / (T L^2) = pi^3 E d^4 / (64 T L^2)

        so that  f_n = n f0 sqrt(1 + B n^2)  for a pinned stiff string.
        """
        return math.pi ** 2 * self.youngs * self.inertia / (
            self.tension * self.length ** 2
        )

    @property
    def stress(self) -> float:
        """Tensile stress T/A [Pa] -- sanity check against breaking stress."""
        return self.tension / self.area

    def mode_frequencies(self, n_modes: int = 40) -> np.ndarray:
        return modal_frequencies(self, n_modes)

    def summary(self) -> str:
        return (
            f"{self.name:<13s} {self.svara:<12s} f0={self.f0:7.2f}Hz "
            f"L={self.length*1e3:5.1f}mm d={self.diameter*1e3:5.3f}mm "
            f"T={self.tension:6.2f}N Z={self.impedance:6.4f} "
            f"rho={self.density:5.0f} E={self.youngs/1e9:6.2f}GPa "
            f"B={self.inharmonicity:.2e} s={self.stress/1e6:5.1f}MPa"
        )

    def check(self) -> list[str]:
        """
        Flag physically implausible parameter combinations.

        Working stress must sit well below breaking stress.  The lower bound
        and the inharmonicity bound are deliberately loose, and the reason is
        worth recording.  An earlier version of this check rejected any
        string with B above 1.2e-3 or stress below 15 MPa as "implausible",
        on the reasoning that such a string would be audibly out of tune.
        The published description of the sarangi contradicts that: Bor
        (1986/87) reports that its three playing strings are plain gut of
        harp and double-bass gauge, which at the instrument's pitch and
        35 cm speaking length gives B of order 1e-3 to 1e-2 and a working
        stress as low as 16 MPa.  Such strings would indeed sound badly
        inharmonic if plucked; they are playable because bowing mode-locks
        the partials (see scripts/01_validation.py).  The bounds below
        therefore flag only values that no real string could have.
        """
        msgs: list[str] = []
        s_mpa = self.stress / 1e6
        if not 10.0 <= s_mpa <= 900.0:
            msgs.append(f"working stress {s_mpa:.0f} MPa outside 10-900 MPa")
        if not 1e-5 <= self.inharmonicity <= 2.0e-2:
            msgs.append(
                f"inharmonicity B={self.inharmonicity:.2e} outside 1e-5..2e-2"
            )
        if not 300.0 <= self.density <= 12000.0:
            msgs.append(
                f"effective density {self.density:.0f} kg/m3 outside 300-12000"
            )
        if not 3e8 <= self.youngs <= 2.5e11:
            msgs.append(
                f"effective modulus {self.youngs/1e9:.2f} GPa outside 0.3-250 GPa"
            )
        return msgs


def modal_frequencies(sp: StringParams, n_modes: int = 40) -> np.ndarray:
    """
    Exact eigenfrequencies of the *pinned* stiff string:

        omega_n^2 = gamma^2 k_n^2 + kappa^2 k_n^4 ,   k_n = n pi / L

    (equivalent to f_n = n f0 sqrt(1 + B n^2) to first order in B).
    """
    n = np.arange(1, n_modes + 1, dtype=float)
    k_n = n * math.pi / sp.length
    omega = np.sqrt(sp.gamma2 * k_n ** 2 + sp.kappa2 * k_n ** 4)
    return omega / (2.0 * math.pi)


def _wavenumber_for_frequency(sp: StringParams, f: float) -> float:
    """
    Invert  omega^2 = gamma^2 k^2 + kappa^2 k^4  for k > 0, i.e.

        k^2 = ( -gamma^2 + sqrt(gamma^4 + 4 kappa^2 omega^2) ) / (2 kappa^2)
    """
    omega = 2.0 * math.pi * f
    g2, k2 = sp.gamma2, sp.kappa2
    if k2 <= 0.0:
        return omega / math.sqrt(g2)
    disc = g2 * g2 + 4.0 * k2 * omega * omega
    return math.sqrt((-g2 + math.sqrt(disc)) / (2.0 * k2))


def damping_from_t60(
    t60_low: float,
    t60_high: float,
    f_ref: float,
    sp: "StringParams",
) -> tuple[float, float]:
    """
    Choose (sigma0, sigma1) so that the modal decay law

        alpha(k) = sigma0 + sigma1 k^2        [amplitude e-folding rate]
        T60(k)   = ln(1000)/alpha(k) = 6.9078/alpha(k)

    reproduces the requested 60 dB decay times at DC and at ``f_ref``.
    """
    ln1000 = math.log(1000.0)
    sigma0 = ln1000 / max(t60_low, 1e-6)
    k_ref = _wavenumber_for_frequency(sp, f_ref)
    alpha_ref = ln1000 / max(t60_high, 1e-6)
    sigma1 = max((alpha_ref - sigma0) / max(k_ref ** 2, 1e-12), 0.0)
    return sigma0, sigma1
