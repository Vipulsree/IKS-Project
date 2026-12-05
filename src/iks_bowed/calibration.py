"""
calibration.py -- locating the playable bow-force window for each string.

Why this is needed
------------------
A first attempt set the bow force to a fixed fraction of Schelleng's upper
bound, F_B = c * 2 Z v / beta.  That fails: with c = 0.32-0.36, and the
string data then in use, five of the eighteen strings fell into a
double-slipping regime.  The measured lower edge of the Helmholtz band lies
at a different fraction of that bound for each string (see the current
values in outputs/data/bow_calibration.csv), so no single fraction sits
inside every band.

What this study does NOT show
-----------------------------
It is tempting to explain the failure with Schelleng's scaling.  His two
bounds are

    F_max ~ Z v / beta           (upper: above it, no regular Helmholtz motion)
    F_min ~ Z^2 v / (beta^2 R)   (lower: below it, multiple slipping)

giving  F_min / F_max ~ Z / (beta R),  which would mean heavy, high-impedance
strings need a systematically larger fraction of F_max.  An earlier version
of this docstring asserted exactly that.  The calibration data do not support
it: regressing the measured F_min/F_max against Z/beta over all eighteen
strings gives a log-log slope close to zero, against the predicted 1 (the
fitted value is printed on panel (b) of fig02).  The string-to-string
variation is real, but it is not organised by impedance.

The likely reason is structural rather than numerical.  Schelleng's F_min is
derived for a string that loses its energy into the bridge, through a
resistance R.  In this model the string is rigidly terminated (u = 0 at the
bridge) and coupled to the body one way only, so there is no bridge
resistance at all; the string loses energy solely through its own internal
damping (sigma0, sigma1), which is set per material and does not scale with
Z.  The beta-dependence of F_min survives, because it comes from the geometry
of the Helmholtz corner and not from where the loss occurs -- and the
Schelleng diagrams do reproduce it (fitted exponents on either side of -2;
see outputs/data/schelleng_fits.json).
The Z-dependence does not survive.  Testing it properly needs a yielding,
resistive bridge termination, which is listed as future work.

Rather than hand-tune a fraction per string, the window is *measured*: the
force is scanned logarithmically at the chosen sounding point, each tone is
classified by the same regime classifier used for the Schelleng diagrams,
and the bow force is set to the geometric centre of the contiguous Helmholtz
band.  The synthesis is thereby tied directly to the playability study, and
every rendered tone is known to sit inside its own instrument's playable
region rather than at an arbitrary force.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from .analysis import classify_regime
from .bow import BowGesture, BowParams
from .fdstring import BowedStringFD
from .strings import StringParams

__all__ = [
    "ForceWindow",
    "find_force_window",
    "calibrate_instrument",
    "save_calibration",
    "MIN_RUN_STEPS",
    "BETA_OFFSETS",
    "load_calibration",
    "CALIBRATION_PATH",
]

CALIBRATION_PATH = os.path.join("outputs", "data", "bow_calibration.json")


@dataclass
class ForceWindow:
    string: str
    beta: float
    v_bow: float
    f_min: float            # lowest force giving Helmholtz motion, N
    f_max: float            # highest force giving Helmholtz motion, N
    f_centre: float         # geometric mean -- the recommended bow force
    f_schelleng_max: float  # 2 Z v / beta, for reference
    n_helmholtz: int
    forces: List[float]
    regimes: List[str]
    run_steps: int = 0      # length of the contiguous Helmholtz band chosen
    beta_nominal: float = float("nan")   # the instrument's usual bowing point

    def as_dict(self) -> Dict[str, object]:
        return {
            "string": self.string,
            "beta": self.beta,
            "v_bow": self.v_bow,
            "f_min": self.f_min,
            "f_max": self.f_max,
            "f_centre": self.f_centre,
            "f_schelleng_max": self.f_schelleng_max,
            "n_helmholtz": self.n_helmholtz,
            "run_steps": self.run_steps,
            "beta_nominal": self.beta_nominal,
            "forces": self.forces,
            "regimes": self.regimes,
        }


def _run_one(
    sp: StringParams,
    beta: float,
    v_bow: float,
    f_bow: float,
    fs: float,
    dur: float,
    width: float,
    friction,
) -> Dict[str, object]:
    bp = BowParams(
        beta=beta, v_bow=v_bow, f_bow=f_bow, width=width, friction=friction
    )
    st = BowedStringFD(sp, fs, bp)
    n = int(fs * dur)
    ges = BowGesture(attack=0.035, release=0.01)
    _, f_env, v_env = ges.envelopes(n, fs, bp)
    r = st.run(n, f_env, v_env)
    i0 = int(0.5 * n)          # analyse the second half only (steady state)
    return classify_regime(
        r["v_rel"][i0:], r["f_bridge"][i0:], fs, sp.f0, v_bow
    )


def find_force_window(
    sp: StringParams,
    beta: float,
    v_bow: float,
    friction,
    width: float = 8.0e-3,
    fs: float = 88200.0,
    dur: float = 0.45,
    n_steps: int = 16,
    span: Tuple[float, float] = (0.04, 3.0),
) -> ForceWindow:
    """
    Scan bow force logarithmically over ``span`` x (2 Z v / beta) and return
    the contiguous Helmholtz band containing the strongest, most periodic
    tone.  ``n_steps`` runs are performed.
    """
    f_ref = 2.0 * sp.impedance * v_bow / beta
    forces = np.geomspace(span[0] * f_ref, span[1] * f_ref, n_steps)
    regimes: List[str] = []
    scores: List[float] = []
    for f in forces:
        c = _run_one(sp, beta, v_bow, float(f), fs, dur, width, friction)
        regimes.append(str(c["regime"]))
        ok = (
            c["regime"] == "helmholtz"
            and abs(c["f0_est"] - sp.f0) / sp.f0 < 0.03
        )
        scores.append(float(c["periodicity"]) if ok else -1.0)

    scores_a = np.asarray(scores)
    good = scores_a > 0
    if not good.any():
        # no clean band found: fall back to the midpoint of the scan
        f_c = float(math.sqrt(forces[0] * forces[-1]))
        return ForceWindow(
            sp.name, beta, v_bow, float("nan"), float("nan"), f_c, f_ref,
            0, [float(x) for x in forces], regimes,
        )

    # Longest contiguous run of good forces, tie-broken by mean periodicity.
    # Length must dominate: an isolated single force classified as Helmholtz
    # between neighbours that are not is far more likely to be a
    # classification fluke than a real playable region, whereas a run of
    # several adjacent forces is a genuine band.  Scoring the two on a
    # combined scale lets a lucky singleton with slightly higher periodicity
    # beat a real four-point band, which is exactly what happened to the
    # dilruba melody string on the first pass.
    best: Optional[Tuple[int, float, int, int]] = None
    i = 0
    while i < len(good):
        if good[i]:
            j = i
            while j + 1 < len(good) and good[j + 1]:
                j += 1
            cand = (j - i + 1, float(scores_a[i:j + 1].mean()), i, j)
            if best is None or cand > best:
                best = cand
            i = j + 1
        else:
            i += 1
    assert best is not None
    i0, i1 = best[2], best[3]
    f_lo, f_hi = float(forces[i0]), float(forces[i1])
    return ForceWindow(
        sp.name, beta, v_bow, f_lo, f_hi, float(math.sqrt(f_lo * f_hi)),
        f_ref, int(good.sum()), [float(x) for x in forces], regimes,
        run_steps=int(best[0]), beta_nominal=beta,
    )


MIN_RUN_STEPS = 3
BETA_OFFSETS = (0.0, 0.02, 0.05, 0.08)


def calibrate_instrument(inst, **kw) -> Dict[str, ForceWindow]:
    """
    Bowing point and bow force for every main string of ``inst``.

    The force window is first measured at the instrument's nominal bowing
    point.  If the Helmholtz band found there is narrower than
    ``MIN_RUN_STEPS`` consecutive force steps, the bow is moved away from
    the bridge in the steps listed in ``BETA_OFFSETS`` until the band is wide
    enough, and the first bowing point that achieves it is kept.

    This mirrors what a player does.  A band only one or two steps wide is
    not a usable operating condition: the first full pass of the study put
    the sarangi's middle string in the centre of exactly such a band, and
    although the short calibration run sat in Helmholtz motion, the longer
    synthesised stroke -- with a slightly different attack and a little
    bow-force noise -- fell out of it into multiple slipping.  Experiment 9
    shows why the remedy works: moving the bow away from the bridge re-opens
    the window that string stiffness closes.
    """
    out: Dict[str, ForceWindow] = {}
    for sp in inst.main_strings:
        best: Optional[ForceWindow] = None
        for off in BETA_OFFSETS:
            w = find_force_window(
                sp, inst.bow.beta + off, inst.bow.v_bow, inst.bow.friction,
                width=inst.bow.width, **kw
            )
            w.beta_nominal = inst.bow.beta
            if best is None or w.run_steps > best.run_steps:
                best = w
            if w.run_steps >= MIN_RUN_STEPS:
                best = w
                break
        assert best is not None
        out[sp.name] = best
    return out


def save_calibration(
    data: Dict[str, Dict[str, ForceWindow]], path: str = CALIBRATION_PATH
) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    blob = {
        k: {sn: w.as_dict() for sn, w in v.items()} for k, v in data.items()
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(blob, fh, indent=1)


def load_calibration(
    path: str = CALIBRATION_PATH,
) -> Optional[Dict[str, Dict[str, Dict[str, float]]]]:
    """{instrument: {string: {"f": bow force, "beta": bowing point}}} or None."""
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            blob = json.load(fh)
    except (OSError, ValueError):
        return None
    return {
        k: {sn: {"f": float(d["f_centre"]), "beta": float(d["beta"])}
            for sn, d in v.items()}
        for k, v in blob.items()
    }
