"""
Experiment 9 -- how bending stiffness limits bowability.

Why this experiment exists
--------------------------
Bor (1986/87) describes the sarangi's three playing strings as plain gut of
remarkable thickness: the first as thick as a harp's fourth-octave G, the
second as its fifth-octave B, and the lowest as the D string of a double
bass.  Standard gut gauges for those are
about 1.68 mm, 2.18 mm and 2.80 mm.  On a 35 cm speaking length such strings
are very stiff: with the published modulus of gut their inharmonicity
coefficients are B = 1.4e-3, 4.1e-3 and 1.5e-2, one to two orders of
magnitude above a violin string.

When the model was rebuilt on those published gauges the first string bowed
normally at the usual contact point, but the two heavier ones did not: the
lowest went straight from multiple slipping to a raucous, aperiodic tone at
every bow force, and it did the same at twice the grid resolution, so the
effect is physical rather than numerical.

This experiment maps the effect.  For the geometry of the lowest string the
bending modulus is varied from the published value downward, at four bowing
points, and for each combination sixteen bow forces are scanned and the
width of the contiguous Helmholtz band recorded.  B is the governing
parameter, so the result is a statement about bowed strings in general:

    stiffness closes the playable window, and
    moving the bow away from the bridge re-opens it.

The second half is what the study relies on.  No material constant is
adjusted to make the heavy strings playable; the calibration (experiment 2)
simply moves the bow outward until each string has a usable band, as a
player would, and this experiment is the evidence that doing so is a
legitimate remedy rather than a convenient one.  It also yields a prediction
that could be checked on a real instrument: the heavier a sarangi string,
the further from the bridge it has to be bowed.
"""

from __future__ import annotations

import csv
import json
import os
import time

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.calibration import MIN_RUN_STEPS, find_force_window
from iks_bowed.instruments import GUT_MODULUS, build_instrument
from iks_bowed.plots import plot_stiffness
from iks_bowed.strings import StringParams

E_VALUES_GPA = (6.0, 4.0, 2.5, 1.5, 1.0, 0.5)
BETAS = (0.11, 0.15, 0.19, 0.23)
N_FORCE = 16
SPAN = (0.04, 3.0)


def main() -> None:
    t0 = time.time()
    inst = build_instrument("sarangi")
    low = inst.main_strings[-1]            # the kharaj
    step_oct = float(np.log2(SPAN[1] / SPAN[0]) / (N_FORCE - 1))

    print(f"geometry of the sarangi's lowest string: d = "
          f"{low.diameter*1e3:.2f} mm, L = {low.length*1e3:.0f} mm, "
          f"f0 = {low.f0:.1f} Hz, density {low.density:.0f} kg/m3")
    print(f"{len(E_VALUES_GPA)} moduli x {len(BETAS)} bowing points x "
          f"{N_FORCE} forces = "
          f"{len(E_VALUES_GPA)*len(BETAS)*N_FORCE} simulations")
    print(f"one force step = {step_oct:.3f} octave; a band is called usable "
          f"at {MIN_RUN_STEPS} consecutive steps or more\n")
    print(f"{'E (GPa)':>8s} {'B':>10s} " + " ".join(
        f"{'beta='+format(b, '.2f'):>12s}" for b in BETAS)
        + "    (width of Helmholtz band, force steps)")

    rows, b_values = [], []
    width = {b: [] for b in BETAS}
    steps = {b: [] for b in BETAS}
    regimes_at = {}
    for e_gpa in E_VALUES_GPA:
        sp = StringParams(
            name="kharaj-test", f0=low.f0, length=low.length,
            diameter=low.diameter, density=low.density, youngs=e_gpa * 1e9,
            material="gut", t60_low=low.t60_low, t60_high=low.t60_high,
        )
        b_values.append(sp.inharmonicity)
        cells = []
        for beta in BETAS:
            w = find_force_window(
                sp, beta, inst.bow.v_bow, inst.bow.friction,
                width=inst.bow.width, n_steps=N_FORCE, span=SPAN,
            )
            width[beta].append(w.run_steps * step_oct)
            steps[beta].append(w.run_steps)
            regimes_at[(e_gpa, beta)] = (w.regimes, w.forces,
                                         w.f_schelleng_max)
            rows.append([f"{e_gpa:.2f}", f"{sp.inharmonicity:.4e}",
                         f"{beta:.2f}", w.run_steps,
                         f"{w.run_steps*step_oct:.3f}",
                         f"{w.f_min:.4f}", f"{w.f_max:.4f}",
                         "".join("H" if r == "helmholtz" else
                                 "h" if r == "higher_mode" else
                                 "R" if r == "raucous" else "."
                                 for r in w.regimes)])
            cells.append(f"{w.run_steps:d}")
        print(f"{e_gpa:8.2f} {sp.inharmonicity:10.2e} "
              + " ".join(f"{c:>12s}" for c in cells))

    # the nearest usable bowing point at each stiffness
    print("\nnearest bowing point with a usable band:")
    nearest = {}
    for k, e_gpa in enumerate(E_VALUES_GPA):
        ok = [b for b in BETAS if steps[b][k] >= MIN_RUN_STEPS]
        nearest[e_gpa] = min(ok) if ok else None
        txt = f"beta = {min(ok):.2f}" if ok else "none of those tried"
        print(f"  E = {e_gpa:4.2f} GPa (B = {b_values[k]:.1e}):  {txt}")

    with open(os.path.join(_bootstrap.DAT, "stiffness_scan.csv"), "w",
              newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["E_bend_GPa", "inharmonicity_B", "beta",
                     "helmholtz_run_steps", "band_width_octaves",
                     "band_lo_N", "band_hi_N", "regime_pattern_low_to_high"])
        wr.writerows(rows)
    with open(os.path.join(_bootstrap.DAT, "stiffness_summary.json"), "w",
              encoding="utf-8") as fh:
        json.dump({
            "string": low.name,
            "diameter_mm": low.diameter * 1e3,
            "length_mm": low.length * 1e3,
            "f0_Hz": low.f0,
            "force_step_octaves": step_oct,
            "usable_band_steps": MIN_RUN_STEPS,
            "betas": list(BETAS),
            "E_GPa": list(E_VALUES_GPA),
            "B": b_values,
            "run_steps": {f"{b:.2f}": steps[b] for b in BETAS},
            "nearest_usable_beta": {f"{e:g}": nearest[e]
                                    for e in E_VALUES_GPA},
        }, fh, indent=1)

    # reference lines: the three real strings at the published modulus
    refs = []
    for sp in inst.main_strings:
        solid = StringParams(sp.name, sp.f0, sp.length, sp.diameter,
                             sp.density, GUT_MODULUS, "gut")
        refs.append((solid.inharmonicity, sp.name))

    strip_beta = BETAS[2]
    strips = [(f"E = {e:g} GPa", regimes_at[(e, strip_beta)][0])
              for e in E_VALUES_GPA]
    first = regimes_at[(E_VALUES_GPA[0], strip_beta)]
    forces_rel = np.asarray(first[1]) / first[2]

    fig = plot_stiffness({
        "b_values": b_values,
        "series": [(b, width[b]) for b in BETAS],
        "refs": refs,
        "strips": strips,
        "forces_rel": forces_rel,
        "strip_beta": strip_beta,
        "title": "Bending stiffness against bowability "
                 f"({low.diameter*1e3:.1f} mm gut string, "
                 f"{low.f0:.0f} Hz, {low.length*1e3:.0f} mm)",
    }, os.path.join(_bootstrap.FIG, "fig13_stiffness.png"))

    print(f"\nwrote {fig}")
    print(f"elapsed {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
