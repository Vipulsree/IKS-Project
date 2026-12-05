"""
Experiment 3 -- the mechanism of tone production: Helmholtz motion.

Reproduces, for the sarangi melody string, the four things that define the
bowed-string regime first described by Helmholtz and analysed mechanically
by C. V. Raman (1918):

(a) the bow-point velocity is a two-level square wave -- the string travels
    with the bow during the stick phase and runs backwards much faster
    during the slip phase, at the ideal rate -v_bow (1-beta)/beta;
(b) exactly one slip occurs per period, and the slip occupies a fraction
    beta of the period;
(c) the operating point sweeps along the friction characteristic, resting
    near v_rel = 0 for most of the period and running far out onto the
    sliding branch during the slip.  (With the regularised, single-valued
    characteristic used here the path lies *on* the curve; the multi-valued
    hyperbolic characteristic of the classical treatments is what produces a
    genuine hysteresis loop in this plane.  The energy input per cycle comes
    from the asymmetry in time, not from an enclosed area.)
(d) the string shape is two straight segments joined by a corner that
    circulates around the string once per period.

Writes outputs/figures/fig03_helmholtz.png and a CSV of the measured
kinematics against the ideal values.
"""

from __future__ import annotations

import csv
import os

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.analysis import estimate_f0, slip_metrics
from iks_bowed.bow import BowGesture
from iks_bowed.fdstring import BowedStringFD
from iks_bowed.instruments import build_instrument
from iks_bowed.plots import plot_helmholtz

FS = 176400.0
DUR = 0.45


def main() -> None:
    inst = build_instrument("sarangi")
    sp = inst.main_strings[0]
    bp = inst.bow_for(sp)
    st = BowedStringFD(sp, FS, bp)

    period = FS / sp.f0
    n = int(FS * DUR)
    snap_every = max(int(period / 40), 1)
    ges = BowGesture(attack=0.04, release=0.01)
    _, f_env, v_env = ges.envelopes(n, FS, bp)
    r = st.run(n, f_env, v_env, snapshot_every=snap_every)

    # steady-state window: three periods well after the attack
    i0 = int(0.70 * n)
    i1 = i0 + int(3 * period)
    t = np.arange(i1 - i0) / FS
    vp = r["v_point"][i0:i1]
    vr = r["v_rel"][i0:i1]
    f_fric = bp.f_bow * np.array([bp.friction.phi(v) for v in vr])

    # snapshots covering exactly one period
    s_idx = np.flatnonzero(
        (r["snapshot_t"] >= i0 / FS) & (r["snapshot_t"] <= i0 / FS + 1.0 / sp.f0)
    )
    snaps = r["snapshots"][s_idx]
    snap_t = r["snapshot_t"][s_idx]

    # the friction characteristic itself
    vv = np.linspace(vr.min() * 1.1, max(vr.max() * 1.1, 0.05), 600)
    pp = bp.f_bow * np.array([bp.friction.phi(v) for v in vv])

    # measurements against ideal Helmholtz values
    seg_v = r["v_rel"][int(0.5 * n):]
    seg_f = r["f_bridge"][int(0.5 * n):]
    f0_est, per = estimate_f0(seg_f, FS, sp.f0 * 0.6, sp.f0 * 1.6)
    sm = slip_metrics(seg_v, FS, sp.f0, bp.v_bow)
    stick_v = float(np.mean(vp[vr > -0.2 * bp.v_bow]))
    slip_v = float(np.min(vp))
    ideal_slip = -bp.v_bow * (1 - bp.beta) / bp.beta

    rows = [
        ("fundamental frequency (Hz)", f0_est, sp.f0),
        ("periodicity (autocorrelation at 1 period)", per, 1.0),
        ("slips per period", sm["slips_per_period"], 1.0),
        ("stick fraction of period", sm["stick_fraction"], 1.0 - bp.beta),
        ("bow-point velocity during stick (m/s)", stick_v, bp.v_bow),
        ("peak backward velocity during slip (m/s)", slip_v, ideal_slip),
    ]
    print(f"sarangi melody string, f0 = {sp.f0:.2f} Hz, "
          f"beta = {bp.beta}, v_bow = {bp.v_bow} m/s, "
          f"F_B = {bp.f_bow:.4f} N\n")
    print(f"{'quantity':<44s} {'simulated':>12s} {'ideal':>12s} {'err %':>8s}")
    for nm, meas, ideal in rows:
        err = 100.0 * abs(meas - ideal) / abs(ideal) if ideal else float("nan")
        print(f"{nm:<44s} {meas:12.4f} {ideal:12.4f} {err:8.2f}")

    path = os.path.join(_bootstrap.DAT, "helmholtz_kinematics.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["quantity", "simulated", "ideal_helmholtz",
                     "relative_error_percent"])
        for nm, meas, ideal in rows:
            err = (100.0 * abs(meas - ideal) / abs(ideal)) if ideal else ""
            wr.writerow([nm, f"{meas:.6f}", f"{ideal:.6f}",
                         f"{err:.3f}" if err != "" else ""])

    fig = plot_helmholtz({
        "title": "Sarangi melody string (gut)",
        "fs": FS, "f0": sp.f0, "beta": bp.beta, "v_bow": bp.v_bow,
        "t": t, "v_point": vp, "v_rel": vr, "f_fric": f_fric,
        "phi_v": vv, "phi_f": pp,
        "x": r["x"], "snapshots": snaps, "snapshot_t": snap_t,
    }, os.path.join(_bootstrap.FIG, "fig03_helmholtz.png"))

    print(f"\nwrote {fig}\nwrote {path}")


if __name__ == "__main__":
    main()
