"""
Experiment 5 -- the radiating body.

Two figures:

fig05  body transfer functions of all seven instruments, side by side.  The
       six skin-bellied instruments show the dense, heavily overlapping
       spectrum of a stretched membrane; the Carnatic violin shows the
       sparse, high-Q corpus modes of a wooden box.  This single contrast
       explains most of the timbral distance between a sarangi and a violin
       playing the same note with the same bow stroke, because the string
       physics of the two is nearly identical.

fig06  the mode structure of the sarangi belly in detail: the (m, n) map,
       the overtone ratios against the Bessel-zero theory, and the mode
       count against the Weyl estimate N(f) = (pi a f / c)^2, which is the
       quantitative statement that a membrane is a two-dimensional
       resonator and therefore has a mode density growing linearly with
       frequency.
"""

from __future__ import annotations

import csv
import math
import os

import _bootstrap  # noqa: F401
import numpy as np
from scipy.special import jn_zeros

from iks_bowed.instruments import all_instruments, build_instrument
from iks_bowed.plots import plot_body_resonances, plot_membrane_modes
from iks_bowed.resonators import build_body, membrane_modes, transfer_function

FS = 88200.0


def main() -> None:
    panels = []
    rows = []
    for key, inst in all_instruments().items():
        bank, info = build_body(inst.body, FS)
        f, mag = transfer_function(bank, 80.0, 9000.0, 3000)
        panels.append({
            "name": inst.name,
            "f": f, "mag": mag,
            "n_modes": info["n_modes"],
            "f_helmholtz": info.get("helmholtz_f"),
            "f_membrane": info.get("membrane_f01"),
        })
        # spread of the transfer function: how even is the response?
        m = (f >= 200) & (f <= 6000)
        norm = mag[m] - mag[m].max()
        rows.append([
            key, inst.body_family, info["n_modes"],
            f"{info.get('membrane_f01', float('nan')):.1f}"
            if "membrane_f01" in info else "-",
            f"{info.get('helmholtz_f', float('nan')):.1f}"
            if "helmholtz_f" in info else "-",
            f"{float(np.std(norm)):.2f}",
            f"{float(np.mean(bank.t60())) * 1e3:.2f}",
        ])
        print(f"{key:<16s} {info['n_modes']:5d} modes   "
              f"response std {np.std(norm):5.2f} dB   "
              f"mean mode T60 {np.mean(bank.t60())*1e3:6.1f} ms")

    fig1 = plot_body_resonances(
        panels, os.path.join(_bootstrap.FIG, "fig05_body_resonances.png"))

    with open(os.path.join(_bootstrap.DAT, "body_response.csv"), "w",
              newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["instrument", "body_family", "n_modes", "f01_Hz",
                     "helmholtz_Hz", "response_std_dB", "mean_mode_T60_ms"])
        wr.writerows(rows)

    # --- detailed membrane analysis for the sarangi belly ---
    inst = build_instrument("sarangi")
    ms = inst.body.membrane
    f_all, labels = membrane_modes(ms.radius, ms.tension, ms.areal_density,
                                   ms.f_max)
    c_m = ms.wave_speed
    f01 = ms.f_fundamental()

    # first few distinct modes against Bessel-zero theory
    seen, r_meas, r_theo, lbls = set(), [], [], []
    j01 = jn_zeros(0, 1)[0]
    for f, (m, n) in zip(f_all, labels):
        if (m, n) in seen:
            continue
        seen.add((m, n))
        r_meas.append(f / f01)
        r_theo.append(jn_zeros(m, n)[n - 1] / j01)
        lbls.append(f"({m},{n})")
        if len(r_meas) >= 12:
            break

    grid = np.linspace(f01, ms.f_max, 240)
    count_meas = np.array([(f_all <= g).sum() for g in grid], dtype=float)
    count_weyl = (math.pi * ms.radius * grid / c_m) ** 2

    fig2 = plot_membrane_modes({
        "name": inst.name,
        "radius": ms.radius, "c": c_m, "f01": f01,
        "m": [m for m, _ in labels], "n": [n for _, n in labels],
        "f": f_all,
        "ratios_meas": r_meas, "ratios_theory": r_theo,
        "ratio_labels": lbls,
        "count_f": grid, "count_meas": count_meas, "count_weyl": count_weyl,
    }, os.path.join(_bootstrap.FIG, "fig06_membrane_modes.png"))

    err = np.max(np.abs(np.array(r_meas) - np.array(r_theo)))
    print(f"\nsarangi belly: a = {ms.radius*1e3:.0f} mm, "
          f"T_s = {ms.tension:.0f} N/m, sigma_s = {ms.areal_density:.3f} kg/m2")
    print(f"  skin wave speed c = {c_m:.2f} m/s, f01 = {f01:.1f} Hz")
    print(f"  modes below {ms.f_max:.0f} Hz: {f_all.size} "
          f"(Weyl estimate {count_weyl[-1]:.0f})")
    print(f"  max error in overtone ratios vs Bessel zeros: {err:.2e}")
    print(f"\nwrote {fig1}\nwrote {fig2}")


if __name__ == "__main__":
    main()
