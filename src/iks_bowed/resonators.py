"""
resonators.py -- the radiating sub-system: stretched-skin belly, enclosed air
cavity, wooden plates, and the sympathetic (tarab) string bank.

Three physically distinct resonator families appear in Indian bowed
chordophones, and they are what separate the sound of a sarangi from that of
a violin far more than the string physics does:

1.  **Stretched membrane belly** (sarangi, esraj, dilruba, sarinda, chikara,
    ravanahatha).  A parchment of goat or lizard skin is glued over the
    resonator mouth.  Its modes are those of a circular membrane,

        f_mn = (c_m / 2 pi) * (j_mn / a),     c_m = sqrt(T_s / sigma_s)

    where j_mn is the n-th positive zero of the Bessel function J_m, a the
    radius, T_s the surface tension [N/m] and sigma_s the areal density
    [kg/m^2].  Unlike a wooden plate the membrane spectrum is dense and
    strongly inharmonic, and its damping is high -- this is the origin of
    the breathy, vocal, quickly-decaying sarangi timbre.

2.  **Helmholtz air resonance** of the enclosed cavity,

        f_H = (c_air / 2 pi) sqrt( A / (V L_eff) ),
        L_eff = t + 1.7 a_hole      (both ends approximately flanged)

    which supplies the low-frequency support.

3.  **Wooden plate / corpus modes** (the Carnatic violin), modelled as a
    measured-style list of named modes (A0, CBR, B1-, B1+, bridge hill).

Sympathetic strings
-------------------
The sarangi carries roughly 35 thin steel *tarab* strings, the dilruba and
esraj 12-18.  They are not bowed; they are driven through the bridge and
radiate a sustained halo.  Each is represented by its first few partials,
including stiffness inharmonicity, as very high-Q resonators.

The coupling used here is *one-way* (weak-coupling) : the bridge signal
drives the tarab bank, and the bank output is added to the radiated field.
This is justified because the mechanical impedance presented by thirty-odd
0.25 mm wires is small compared with that of the loaded bridge, so the
reaction on the main string is a second-order effect.  It does mean the
model cannot reproduce the detuning of the bowed string *by* the tarab bank;
see the Limitations section of the report.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy import signal as sig
from scipy.special import jn_zeros

__all__ = [
    "ModalBank",
    "membrane_modes",
    "helmholtz_frequency",
    "MembraneSpec",
    "CavitySpec",
    "PlateSpec",
    "BodySpec",
    "build_body",
    "SympatheticSpec",
    "build_sympathetic",
    "transfer_function",
]

C_AIR = 343.0       # m/s at ~20 C
RHO_AIR = 1.21      # kg/m^3


# --------------------------------------------------------------------------
# generic bank of second-order resonators
# --------------------------------------------------------------------------
class ModalBank:
    """
    Parallel bank of damped second-order resonators, driven by a scalar.

    Each mode is the two-pole recursion

        y_i[n] = g_i x[n] + 2 r_i cos(w_i) y_i[n-1] - r_i^2 y_i[n-2]
        w_i = 2 pi f_i / fs ,      r_i = exp(-pi f_i / (Q_i fs))

    so the pole pair sits at radius r_i, giving a -3 dB bandwidth f_i/Q_i and
    a 60 dB decay time T60_i = ln(1000) Q_i / (pi f_i).  The feed-forward gain
    is normalised, g_i = amp_i (1 - r_i), so ``amp_i`` is the resonant peak
    magnitude irrespective of Q.
    """

    def __init__(
        self,
        freqs: Sequence[float],
        qs: Sequence[float],
        amps: Sequence[float],
        fs: float,
    ) -> None:
        f = np.asarray(freqs, dtype=float)
        q = np.asarray(qs, dtype=float)
        a = np.asarray(amps, dtype=float)
        keep = (f > 0.0) & (f < 0.45 * fs)      # discard unrepresentable modes
        self.f, self.q, self.amp = f[keep], q[keep], a[keep]
        self.fs = float(fs)
        w = 2.0 * np.pi * self.f / fs
        self.r = np.exp(-np.pi * self.f / (self.q * fs))
        self.a1 = 2.0 * self.r * np.cos(w)
        self.a2 = -self.r ** 2
        self.g = self.amp * (1.0 - self.r)
        self.y1 = np.zeros_like(self.f)
        self.y2 = np.zeros_like(self.f)
        self._s0 = np.zeros_like(self.f)   # becomes the next y1
        self._s1 = np.zeros_like(self.f)   # scratch

    @property
    def n_modes(self) -> int:
        return int(self.f.size)

    def t60(self) -> np.ndarray:
        return math.log(1000.0) * self.q / (np.pi * self.f)

    def reset(self) -> None:
        self.y1[:] = 0.0
        self.y2[:] = 0.0

    def step(self, x: float) -> float:
        """
        Advance one sample, return the summed output.

        Uses three rotating buffers so that no array is read after being
        overwritten (y1 and y2 must both survive until the new state is
        fully formed).
        """
        b, t = self._s0, self._s1
        np.multiply(self.a1, self.y1, out=b)
        np.multiply(self.a2, self.y2, out=t)
        b += t
        np.multiply(self.g, x, out=t)
        b += t
        self._s0 = self.y2      # free for reuse
        self.y2 = self.y1
        self.y1 = b
        return float(b.sum())

    def process(self, x: np.ndarray) -> np.ndarray:
        """Vectorised offline filtering (sum of second-order sections)."""
        out = np.zeros(len(x))
        for gi, a1, a2 in zip(self.g, self.a1, self.a2):
            out += sig.lfilter([gi], [1.0, -a1, -a2], x)
        return out

    def frequency_response(self, freqs: np.ndarray) -> np.ndarray:
        """Complex transfer function evaluated on ``freqs`` [Hz]."""
        z = np.exp(2j * np.pi * freqs[:, None] / self.fs)
        num = self.g[None, :]
        den = 1.0 - self.a1[None, :] / z - self.a2[None, :] / z ** 2
        return np.sum(num / den, axis=1)


# --------------------------------------------------------------------------
# membrane, cavity, plate
# --------------------------------------------------------------------------
def membrane_modes(
    radius: float,
    tension: float,
    areal_density: float,
    f_max: float = 7000.0,
    degenerate: bool = True,
) -> Tuple[np.ndarray, List[Tuple[int, int]]]:
    """
    Circular-membrane eigenfrequencies f_mn = c_m j_mn / (2 pi a), for every
    mode below ``f_max``.

    ``tension`` is the surface tension T_s [N/m], ``areal_density`` is
    sigma_s [kg/m^2].  Returns (frequencies, [(m, n), ...]) sorted ascending.

    Completeness matters here.  A membrane is a two-dimensional resonator, so
    its mode count below f grows quadratically -- the Weyl estimate is
    N(f) ~ (A/4 pi)(omega/c)^2 = (pi a f / c)^2.  Truncating at a few dozen
    modes (as a one-dimensional intuition suggests) leaves the bank with no
    poles above a couple of kHz, and the two-pole roll-off of the highest
    mode then removes about 12 dB/octave from the radiated tone.  That is a
    modelling artefact, not skin physics, and it is why the truncation is
    specified by a frequency limit rather than by mode indices.

    With ``degenerate`` set, each m >= 1 mode is returned twice, since
    cos(m theta) and sin(m theta) are independent modes at the same
    frequency which couple differently to an off-centre bridge.
    """
    c_m = math.sqrt(tension / areal_density)
    j_max = 2.0 * math.pi * radius * f_max / c_m
    freqs: List[float] = []
    labels: List[Tuple[int, int]] = []
    n_est = max(int(j_max / math.pi) + 2, 1)
    m = 0
    while m < 2000:
        z = jn_zeros(m, n_est)
        z = z[z <= j_max]
        if z.size == 0:
            break
        reps = 2 if (degenerate and m >= 1) else 1
        for n, j in enumerate(z, start=1):
            f = c_m * j / (2.0 * math.pi * radius)
            for _ in range(reps):
                freqs.append(f)
                labels.append((m, n))
        m += 1
    if not freqs:
        return np.zeros(0), []
    order = np.argsort(freqs)
    return np.asarray(freqs)[order], [labels[i] for i in order]


def helmholtz_frequency(
    volume: float, hole_area: float, wall_thickness: float
) -> float:
    """
    f_H = (c/2 pi) sqrt(A / (V L_eff)),  L_eff = t + 1.7 a_hole.

    The 1.7 a end correction corresponds to an aperture flanged on both
    sides, which is the closest simple idealisation of a sound hole cut in a
    thin resonator wall.
    """
    a_hole = math.sqrt(hole_area / math.pi)
    l_eff = wall_thickness + 1.7 * a_hole
    return (C_AIR / (2.0 * math.pi)) * math.sqrt(
        hole_area / (volume * l_eff)
    )


@dataclass
class MembraneSpec:
    """Stretched-skin belly."""

    radius: float               # equivalent-area radius, m
    tension: float              # surface tension, N/m
    areal_density: float        # kg/m^2
    q: float = 22.0             # modal Q (skin is heavily damped)
    q_falloff: float = 0.45     # Q decreases with frequency as f^-q_falloff
    amp_exponent: float = 0.30  # modal amplitude falls as f^-amp_exponent
    f_max: float = 7000.0       # truncation frequency of the modal bank
    gain: float = 1.0
    skin: str = "goat parchment"

    @property
    def wave_speed(self) -> float:
        return math.sqrt(self.tension / self.areal_density)

    def f_fundamental(self) -> float:
        return self.wave_speed * 2.404825557695773 / (
            2.0 * math.pi * self.radius
        )


@dataclass
class CavitySpec:
    """Enclosed air volume with one or more sound apertures."""

    volume: float               # m^3
    hole_area: float            # total aperture area, m^2
    wall_thickness: float = 3.0e-3
    q: float = 12.0
    gain: float = 1.0

    def frequency(self) -> float:
        return helmholtz_frequency(
            self.volume, self.hole_area, self.wall_thickness
        )


@dataclass
class PlateSpec:
    """Explicit list of corpus modes (f, Q, amplitude), for wooden bodies."""

    modes: Sequence[Tuple[float, float, float]]
    gain: float = 1.0


@dataclass
class BodySpec:
    """Complete radiating body of one instrument."""

    membrane: Optional[MembraneSpec] = None
    cavity: Optional[CavitySpec] = None
    plate: Optional[PlateSpec] = None
    radiation_hp_hz: float = 70.0   # DC-blocking / radiation roll-off
    seed: int = 2024
    description: str = ""


def build_body(spec: BodySpec, fs: float) -> Tuple[ModalBank, Dict[str, object]]:
    """
    Assemble the body modal bank.

    Modal amplitudes are not measured quantities.  They are assigned by a
    reproducible coupling heuristic, and the exponent matters, so it is
    worth stating the reasoning.  A single mode driven by a bridge force
    responds in displacement as 1/f^2 well above its resonance, while the
    far-field pressure radiated by a small source is proportional to surface
    *acceleration*, i.e. to f^2 times displacement.  The force-to-pressure
    transfer across a family of modes is therefore roughly flat, not 1/f,
    and the overall -6 dB/octave slope of a bowed tone comes from the
    sawtooth source itself rather than from the body.  A weak residual
    roll-off f^-0.3 is retained for the loss of radiation efficiency of the
    higher, more finely subdivided mode shapes, and each amplitude is
    multiplied by a fixed pseudo-random factor in [0.35, 1] standing for the
    unknown overlap between the mode shape and the bridge location.
    Mode *frequencies*, by contrast, follow directly from the physics.
    """
    rng = np.random.default_rng(spec.seed)
    freqs: List[float] = []
    qs: List[float] = []
    amps: List[float] = []
    info: Dict[str, object] = {}

    if spec.membrane is not None:
        ms = spec.membrane
        mf, labels = membrane_modes(
            ms.radius, ms.tension, ms.areal_density, ms.f_max
        )
        f_ref = mf[0]
        mq = ms.q * (mf / f_ref) ** (-ms.q_falloff)
        mq = np.clip(mq, 4.0, 200.0)
        ma = (
            ms.gain
            * (f_ref / mf) ** ms.amp_exponent
            * rng.uniform(0.35, 1.0, mf.size)
            * rng.choice([-1.0, 1.0], mf.size)
        )
        freqs += list(mf)
        qs += list(mq)
        amps += list(ma)
        info["membrane_freqs"] = mf
        info["membrane_labels"] = labels
        info["membrane_c"] = ms.wave_speed
        info["membrane_f01"] = ms.f_fundamental()

    if spec.cavity is not None:
        cs = spec.cavity
        f_h = cs.frequency()
        freqs.append(f_h)
        qs.append(cs.q)
        amps.append(cs.gain)
        info["helmholtz_f"] = f_h

    if spec.plate is not None:
        for f, q, a in spec.plate.modes:
            freqs.append(f)
            qs.append(q)
            amps.append(a * spec.plate.gain)
        info["plate_modes"] = list(spec.plate.modes)

    bank = ModalBank(freqs, qs, amps, fs)
    info["n_modes"] = bank.n_modes
    return bank, info


# --------------------------------------------------------------------------
# sympathetic (tarab) strings
# --------------------------------------------------------------------------
@dataclass
class SympatheticSpec:
    """
    A bank of sympathetic strings.

    freqs        : fundamental frequencies, Hz
    n_partials   : partials retained per string
    inharmonicity: B in f_n = n f0 sqrt(1 + B n^2)
    q0           : Q of the fundamental (steel wire on a loaded bridge)
    gain         : overall contribution to the radiated field
    """

    freqs: Sequence[float]
    n_partials: int = 10
    inharmonicity: float = 3.0e-4
    q0: float = 600.0
    q_falloff: float = 0.5
    amp_exponent: float = 0.30
    gain: float = 0.35
    name: str = "tarab"

    def partials(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        f0 = np.asarray(self.freqs, dtype=float)
        n = np.arange(1, self.n_partials + 1, dtype=float)
        f = f0[:, None] * n[None, :] * np.sqrt(
            1.0 + self.inharmonicity * n[None, :] ** 2
        )
        # Amplitude taper across the partials of one sympathetic string.
        # The same radiation argument used for the body modes applies: the
        # force-to-radiated-pressure transfer of a resonator family is
        # roughly flat, so a 1/n taper is too steep and biases the whole
        # tarab contribution towards the lowest partials, which measurably
        # darkens the radiated spectrum.  A weak n^-0.3 roll-off is used.
        amp = (n[None, :] ** (-self.amp_exponent)) * np.ones_like(f)
        q = self.q0 * (n[None, :]) ** (-self.q_falloff) * np.ones_like(f)
        return f.ravel(), q.ravel(), amp.ravel()


def build_sympathetic(spec: SympatheticSpec, fs: float) -> ModalBank:
    f, q, a = spec.partials()
    return ModalBank(f, q, a * spec.gain, fs)


def transfer_function(
    bank: ModalBank, f_lo: float = 20.0, f_hi: float = 8000.0, n: int = 4096
):
    """Magnitude response of a bank in dB, for the body-resonance figures."""
    f = np.logspace(math.log10(f_lo), math.log10(f_hi), n)
    h = bank.frequency_response(f)
    mag = 20.0 * np.log10(np.abs(h) + 1e-18)
    return f, mag
