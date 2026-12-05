"""
Experiment 2 -- bow calibration: where and how hard each string is bowed.

For every string of every instrument the bow force is scanned
logarithmically and each resulting tone is classified by regime.  The scan
starts at the instrument's nominal bowing point.  If the Helmholtz band
found there is narrower than three consecutive force steps -- too narrow to
be a usable operating condition -- the bow is moved away from the bridge in
steps until the band is wide enough, as a player would do.  Experiment 9
shows why that works.

Outputs

  * outputs/data/bow_calibration.json  -- per string: the bowing point
    finally used, the measured Helmholtz band, and the bow force adopted
    (the geometric centre of the band).  Every later synthesis run reads it.
  * outputs/data/bow_calibration.csv   -- the same as a flat table.
  * outputs/figures/fig02_bow_windows.png -- panel (a) shows the measured
    band of every string; panel (b) tests Schelleng's prediction that
    F_min/F_max should scale as Z/(beta R).  It does not come out that way;
    see calibration.py for why a rigidly terminated string cannot be
    expected to show that scaling.
"""

from __future__ import annotations

import csv
import os
import time

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.calibration import (
    CALIBRATION_PATH,
    calibrate_instrument,
    save_calibration,
)
from iks_bowed.instruments import all_instruments
from iks_bowed.plots import plot_bow_windows

ROOT = _bootstrap.ROOT


def main() -> None:
    insts = all_instruments()
    results = {}
    t_start = time.time()
    print("scanning bow force for every string (16 simulations per bowing "
          "point tried)\n")
    print(f"{'instrument':<16s} {'string':<14s} {'Z':>7s} {'beta':>5s} "
          f"{'F_Schel':>8s} {'band lo':>8s} {'band hi':>8s} {'chosen':>8s} "
          f"{'frac':>6s} {'steps':>5s}")
    for key, inst in insts.items():
        wins = calibrate_instrument(inst)
        results[key] = wins
        for sp in inst.main_strings:
            w = wins[sp.name]
            frac = w.f_centre / w.f_schelleng_max
            moved = ""
            if abs(w.beta - w.beta_nominal) > 1e-9:
                moved = f"  <- bow moved from {w.beta_nominal:.2f}"
            print(f"{key:<16s} {sp.name:<14s} {sp.impedance:7.4f} "
                  f"{w.beta:5.2f} {w.f_schelleng_max:8.3f} {w.f_min:8.3f} "
                  f"{w.f_max:8.3f} {w.f_centre:8.3f} {frac:6.2f} "
                  f"{w.run_steps:5d}{moved}")

    save_calibration(results, os.path.join(ROOT, CALIBRATION_PATH))
    # also write it to the default relative location used at import time
    save_calibration(results, CALIBRATION_PATH)

    csv_path = os.path.join(_bootstrap.DAT, "bow_calibration.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "instrument", "string", "f0_Hz", "impedance_kg_per_s", "beta",
            "beta_nominal", "v_bow_m_per_s", "F_schelleng_max_N",
            "band_lo_N", "band_hi_N", "F_chosen_N", "fraction_of_F_max",
            "band_width_steps", "n_helmholtz_of_16",
        ])
        for key, inst in insts.items():
            for sp in inst.main_strings:
                w = results[key][sp.name]
                wr.writerow([
                    key, sp.name, f"{sp.f0:.3f}", f"{sp.impedance:.5f}",
                    f"{w.beta:.3f}", f"{w.beta_nominal:.3f}",
                    f"{w.v_bow:.3f}",
                    f"{w.f_schelleng_max:.4f}", f"{w.f_min:.4f}",
                    f"{w.f_max:.4f}", f"{w.f_centre:.4f}",
                    f"{w.f_centre / w.f_schelleng_max:.4f}", w.run_steps,
                    w.n_helmholtz,
                ])

    fig_path = os.path.join(_bootstrap.FIG, "fig02_bow_windows.png")
    plot_bow_windows(results, insts, fig_path)

    print(f"\nwrote {CALIBRATION_PATH}")
    print(f"wrote {csv_path}")
    print(f"wrote {fig_path}")
    print(f"elapsed {time.time() - t_start:.1f} s")


if __name__ == "__main__":
    main()
