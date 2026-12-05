"""
Experiment 0 -- the tonal framework and the instrument parameter tables.

Writes
  outputs/data/sruti_table.csv        the 22 srutis, their ratios and steps
  outputs/data/instrument_strings.csv every modelled string, fully specified
  outputs/data/instrument_bodies.csv  belly / cavity / corpus parameters
  outputs/figures/fig12_sruti.png     the sruti ladder against 12-TET

Every string is also run through StringParams.check(), which flags working
stresses and inharmonicity coefficients outside physically sensible bounds.
The run fails loudly if any string is implausible, so the parameter set
cannot silently drift into nonsense.
"""

from __future__ import annotations

import csv
import os
import sys

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.instruments import all_instruments
from iks_bowed.plots import plot_model_structure, plot_sruti
from iks_bowed.resonators import build_body
from iks_bowed.shruti import SRUTI_RATIOS, cents, sruti_table


def write_sruti() -> str:
    rows = sruti_table()
    path = os.path.join(_bootstrap.DAT, "sruti_table.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["index", "svara_position", "ratio", "cents", "step_cents"])
        for i, nm, r, c, st in rows:
            wr.writerow([i, nm, f"{r.numerator}/{r.denominator}",
                         f"{c:.3f}", f"{st:.3f}"])
    return path


def write_strings() -> tuple[str, int]:
    path = os.path.join(_bootstrap.DAT, "instrument_strings.csv")
    n_bad = 0
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "instrument", "string", "svara", "material", "f0_Hz",
            "length_mm", "diameter_mm", "eff_density_kg_m3",
            "eff_youngs_GPa", "tension_N", "stress_MPa",
            "linear_density_g_per_m", "impedance_kg_per_s",
            "wave_speed_m_per_s", "inharmonicity_B", "sigma0_per_s",
            "sigma1_m2_per_s", "T60_low_s", "T60_ref_s",
        ])
        for key, inst in all_instruments().items():
            for sp in inst.main_strings:
                msgs = sp.check()
                if msgs:
                    n_bad += 1
                    print(f"  IMPLAUSIBLE  {key}/{sp.name}: {'; '.join(msgs)}")
                wr.writerow([
                    key, sp.name, sp.svara, sp.material, f"{sp.f0:.3f}",
                    f"{sp.length*1e3:.1f}", f"{sp.diameter*1e3:.3f}",
                    f"{sp.density:.0f}", f"{sp.youngs/1e9:.2f}",
                    f"{sp.tension:.3f}", f"{sp.stress/1e6:.1f}",
                    f"{sp.mu*1e3:.4f}", f"{sp.impedance:.5f}",
                    f"{sp.c:.2f}", f"{sp.inharmonicity:.3e}",
                    f"{sp.sigma0:.4f}", f"{sp.sigma1:.3e}",
                    f"{sp.t60_low:.2f}", f"{sp.t60_high:.2f}",
                ])
    return path, n_bad


def write_bodies() -> str:
    path = os.path.join(_bootstrap.DAT, "instrument_bodies.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "instrument", "body_family", "skin", "radius_mm",
            "skin_tension_N_per_m", "areal_density_kg_m2",
            "skin_wave_speed_m_per_s", "f01_Hz", "cavity_volume_litre",
            "hole_area_cm2", "helmholtz_Hz", "n_body_modes", "n_tarab",
            "tarab_raga", "sa_Hz",
        ])
        for key, inst in all_instruments().items():
            bank, info = build_body(inst.body, 88200.0)
            m = inst.body.membrane
            c = inst.body.cavity
            wr.writerow([
                key, inst.body_family,
                m.skin if m else "-",
                f"{m.radius*1e3:.1f}" if m else "-",
                f"{m.tension:.1f}" if m else "-",
                f"{m.areal_density:.3f}" if m else "-",
                f"{m.wave_speed:.2f}" if m else "-",
                f"{m.f_fundamental():.1f}" if m else "-",
                f"{c.volume*1e3:.2f}" if c else "-",
                f"{c.hole_area*1e4:.2f}" if c else "-",
                f"{c.frequency():.1f}" if c else "-",
                bank.n_modes,
                inst.n_tarab, inst.raga if inst.n_tarab else "-",
                f"{inst.sa_hz:.2f}",
            ])
    return path


def main() -> None:
    print("the 22 srutis")
    for i, nm, r, c, st in sruti_table():
        print(f"  {i:2d}  {nm:<5s} {str(r):>9s}  {c:8.2f} c "
              f"(+{st:6.2f} c)")

    p1 = write_sruti()
    print("\ninstrument strings (plausibility-checked)")
    p2, n_bad = write_strings()
    p3 = write_bodies()

    c = np.array([cents(r) for r in SRUTI_RATIOS])
    steps = np.diff(np.concatenate([[0.0], c]))
    fig = plot_sruti({
        "cents": c,
        "names": [nm for _, nm, _, _, _ in sruti_table()],
        "steps": steps,
        "tet_cents": 100.0 * np.arange(13),
    }, os.path.join(_bootstrap.FIG, "fig12_sruti.png"))

    fig0 = plot_model_structure(
        os.path.join(_bootstrap.FIG, "fig00_model.png"))
    for path in (p1, p2, p3, fig, fig0):
        print(f"wrote {path}")
    if n_bad:
        print(f"\nFAILED: {n_bad} string(s) outside physical bounds")
        sys.exit(1)
    print("\nall strings pass the plausibility checks")


if __name__ == "__main__":
    main()
