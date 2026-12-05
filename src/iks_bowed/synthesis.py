"""
synthesis.py -- assembles string, body and tarab bank into a playable
instrument and renders audio.

Signal chain
------------
        bow gesture
             |
             v
    [ bowed string : FDTD, nonlinear friction ]
             |  F_bridge(t) = T du/dx at the bridge
             v
    [ body : membrane + cavity, or wooden corpus ]      -> belly motion
             |                                   \\
             |                                    \\  (weak coupling)
             |                                     v
             |                           [ tarab bank : high-Q modes ]
             v                                     |
          radiation high-pass  <-------------------+
             |
             v
       decimation to 44.1 kHz, peak normalisation, WAV

The tarab bank is driven by the *belly motion* rather than by the bridge
force directly, which is the correct causal order: the bowed string loads
the bridge, the bridge moves the belly, and the belly end of each
sympathetic string is what shakes it into resonance.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy import signal as sig
from scipy.io import wavfile

from .bow import BowGesture, BowParams
from .fdstring import BowedStringFD, JawariContact
from .instruments import Instrument
from .resonators import ModalBank, build_body, build_sympathetic
from .strings import StringParams

__all__ = [
    "SynthConfig",
    "SynthResult",
    "synthesise",
    "gamaka_trajectory",
    "write_wav",
]


@dataclass
class SynthConfig:
    fs_sim: float = 88200.0     # oversampled simulation rate
    fs_out: int = 44100         # audio rate
    duration: float = 2.0       # s
    use_body: bool = True
    use_sympathetic: bool = True
    use_jawari: bool = False
    snapshot_every: int = 0     # >0 stores string shapes for the figures


@dataclass
class SynthResult:
    name: str
    string: StringParams
    fs_sim: float
    fs_out: int
    audio: np.ndarray           # at fs_out, peak-normalised
    radiated: np.ndarray        # at fs_sim
    f_bridge: np.ndarray
    v_point: np.ndarray
    v_rel: np.ndarray
    body_info: Dict[str, object]
    bow: BowParams
    n_grid: int
    newton_failures: int
    snapshots: Optional[np.ndarray] = None
    snapshot_t: Optional[np.ndarray] = None
    x_grid: Optional[np.ndarray] = None


def _radiation_filter(x: np.ndarray, fs: float, f_hp: float) -> np.ndarray:
    """
    Radiation / DC-blocking stage.

    Sound pressure in the far field is proportional to the *acceleration* of
    the radiating surface, so radiation acts as a high-pass.  A second-order
    Butterworth high-pass at ``f_hp`` is used: it removes the slow drift that
    the modal bank would otherwise accumulate while leaving the body
    resonances untouched.
    """
    if f_hp <= 0.0:
        return x
    b, a = sig.butter(2, f_hp / (0.5 * fs), btype="highpass")
    return sig.lfilter(b, a, x)


def synthesise(
    inst: Instrument,
    string_index: int = 0,
    cfg: Optional[SynthConfig] = None,
    bow: Optional[BowParams] = None,
    gesture: Optional[BowGesture] = None,
    gamma2_traj: Optional[np.ndarray] = None,
) -> SynthResult:
    """Render one bowed stroke on one string of ``inst``."""
    cfg = cfg or SynthConfig()
    sp = inst.main_strings[string_index]
    bp = bow or inst.bow_for(sp)
    ges = gesture or inst.gesture
    fs = cfg.fs_sim
    n = int(round(fs * cfg.duration))

    jaw = inst.jawari if cfg.use_jawari else None
    if cfg.use_jawari and jaw is None:
        jaw = JawariContact()

    g2max = float(np.max(gamma2_traj)) if gamma2_traj is not None else None
    st = BowedStringFD(sp, fs, bp, jawari=jaw, gamma2_max=g2max)

    body: Optional[ModalBank] = None
    info: Dict[str, object] = {}
    if cfg.use_body:
        body, info = build_body(inst.body, fs)
    tarab: Optional[ModalBank] = None
    if cfg.use_sympathetic and inst.sympathetic is not None:
        tarab = build_sympathetic(inst.sympathetic, fs)
        info["n_tarab_modes"] = tarab.n_modes

    _, f_env, v_env = ges.envelopes(n, fs, bp)

    f_bridge = np.zeros(n)
    v_point = np.zeros(n)
    v_rel = np.zeros(n)
    snaps: List[np.ndarray] = []
    snap_t: List[float] = []

    # --- stage 1: the nonlinear string, stepped sample by sample ---
    for i in range(n):
        if gamma2_traj is not None:
            st.set_gamma2(float(gamma2_traj[i]))
        fb, vp, vr = st.step(float(f_env[i]), float(v_env[i]))
        f_bridge[i] = fb
        v_point[i] = vp
        v_rel[i] = vr
        if cfg.snapshot_every and i % cfg.snapshot_every == 0:
            snaps.append(st.u.copy())
            snap_t.append(i / fs)

    # --- stage 2: the linear radiating sub-system, filtered offline ---
    # Body and tarab bank are linear and the coupling is feed-forward
    # (string -> bridge -> belly -> tarab), so the whole stage is an LTI
    # filter.  Running it with lfilter instead of a Python per-sample loop is
    # arithmetically identical and about an order of magnitude faster, which
    # is what makes the parameter sweeps affordable.
    if body is not None:
        belly = body.process(f_bridge)
    else:
        belly = f_bridge
    rad = belly + tarab.process(belly) if tarab is not None else belly

    rad = _radiation_filter(rad, fs, inst.body.radiation_hp_hz)

    # decimate to the audio rate (resample_poly applies the anti-alias filter)
    g = math.gcd(int(fs), int(cfg.fs_out))
    audio = sig.resample_poly(rad, int(cfg.fs_out) // g, int(fs) // g)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0.0:
        audio = audio / peak * 0.89

    return SynthResult(
        name=f"{inst.key}:{sp.name}",
        string=sp,
        fs_sim=fs,
        fs_out=cfg.fs_out,
        audio=audio,
        radiated=rad,
        f_bridge=f_bridge,
        v_point=v_point,
        v_rel=v_rel,
        body_info=info,
        bow=bp,
        n_grid=st.N,
        newton_failures=st.newton_failures,
        snapshots=np.asarray(snaps) if snaps else None,
        snapshot_t=np.asarray(snap_t) if snap_t else None,
        x_grid=np.arange(st.N + 1) * st.h,
    )


# --------------------------------------------------------------------------
# gamaka / meend
# --------------------------------------------------------------------------
def gamaka_trajectory(
    sp: StringParams,
    fs: float,
    duration: float,
    pitch_ratios: Sequence[float],
    hold: float = 0.22,
    glide: float = 0.13,
    shape: str = "cosine",
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Build a gamma^2(t) trajectory that slides the sounding pitch through
    ``pitch_ratios`` (multiples of the string's nominal f0).

    Mechanism and its limits
    ------------------------
    On a sarangi the pitch is changed by sliding the fingernail along the
    string, i.e. by changing the *speaking length* L.  Changing L in a
    fixed-grid finite-difference scheme means moving a termination between
    grid points, which injects audible switching noise.  Here the same
    instantaneous frequency is instead produced by modulating the tension,
    since f0 = sqrt(T/mu)/(2L) depends on T and L only through the
    combination sqrt(T)/L.

    The two mechanisms are *not* equivalent in their fine detail: changing L
    at fixed T leaves the inharmonicity coefficient B ~ 1/(T L^2) rising as
    the pitch falls, whereas changing T at fixed L makes B ~ 1/T fall as the
    pitch rises.  The audible glide is faithful; the drift of the upper
    partials during a wide meend is only qualitatively right.  This is noted
    as a limitation in the report.

    Returns (gamma2 over time, instantaneous f0 over time).
    """
    n = int(round(fs * duration))
    t = np.arange(n) / fs
    ratios = np.asarray(pitch_ratios, dtype=float)
    if ratios.size == 1:
        r = np.full(n, ratios[0])
    else:
        seg = hold + glide
        total = ratios.size * seg
        scale = duration / total if total > 0 else 1.0
        hold_s, glide_s = hold * scale, glide * scale
        r = np.empty(n)
        for i in range(n):
            tt = t[i]
            k = min(int(tt // (hold_s + glide_s)), ratios.size - 1)
            local = tt - k * (hold_s + glide_s)
            if local <= hold_s or k == ratios.size - 1:
                r[i] = ratios[k]
            else:
                frac = (local - hold_s) / glide_s
                if shape == "cosine":
                    w = 0.5 * (1.0 - math.cos(math.pi * min(frac, 1.0)))
                else:
                    w = min(frac, 1.0)
                # glide in log-frequency, as a player hears it
                r[i] = ratios[k] * (ratios[k + 1] / ratios[k]) ** w
    f_inst = sp.f0 * r
    gamma2 = sp.gamma2 * r ** 2          # f0 ~ sqrt(gamma2) => gamma2 ~ r^2
    return gamma2, f_inst


# --------------------------------------------------------------------------
# audio output
# --------------------------------------------------------------------------
def write_wav(path: str, audio: np.ndarray, fs: int) -> None:
    """16-bit PCM WAV."""
    x = np.clip(audio, -1.0, 1.0)
    wavfile.write(path, int(fs), (x * 32767.0).astype(np.int16))
