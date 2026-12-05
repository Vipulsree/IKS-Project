"""
Experiment 4 -- the Schelleng diagram: where the instrument is playable.

The bow force and the sounding point are swept over a logarithmic grid and
each resulting tone is classified into one of the regimes of vibration that
Raman (1918) catalogued.  The playable region is bounded above and below,
and Schelleng (1973) predicted how the two boundaries scale with the
relative bow position beta = x_B/L:

    F_max ~ 2 Z v / ( beta (mu_s - mu_d) )          exponent -1
    F_min ~ Z^2 v / ( 2 beta^2 R (mu_s - mu_d) )    exponent -2

The absolute constants depend on how the friction coefficients and the
bridge resistance R are defined, and this study does not attempt to pin
them down.  The *exponents*, however, are parameter-free predictions, and
they are what the fitted boundaries below are tested against.

Two strings are mapped: the sarangi gut melody string (low impedance, heavy
damping) and the Carnatic violin bottom string (high impedance, light
damping), so the comparison also shows how the window moves with Z.
"""

from __future__ import annotations

import csv
import json
import os
import time

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.analysis import classify_regime
from iks_bowed.bow import BowGesture, BowParams
from iks_bowed.fdstring import BowedStringFD
from iks_bowed.instruments import build_instrument
from iks_bowed.plots import plot_schelleng

FS = 88200.0
DUR = 0.40
N_BETA = 9
N_FORCE = 12


def sweep(inst, string_index, betas, force_span=(0.03, 3.0)):
    sp = inst.main_strings[string_index]
    v_bow = inst.bow.v_bow
    f_ref = 2.0 * sp.impedance * v_bow / 0.1      # common force axis
    forces = np.geomspace(force_span[0] * f_ref, force_span[1] * f_ref,
                          N_FORCE)
    reg = np.empty((N_FORCE, len(betas)), dtype=object)
    n = int(FS * DUR)
    for j, beta in enumerate(betas):
        for i, f_bow in enumerate(forces):
            bp = BowParams(beta=float(beta), v_bow=v_bow,
                           f_bow=float(f_bow), width=inst.bow.width,
                           friction=inst.bow.friction)
            st = BowedStringFD(sp, FS, bp)
            ges = BowGesture(attack=0.035, release=0.01)
            _, fe, ve = ges.envelopes(n, FS, bp)
            r = st.run(n, fe, ve)
            i0 = int(0.5 * n)
            c = classify_regime(r["v_rel"][i0:], r["f_bridge"][i0:], FS,
                                sp.f0, v_bow)
            ok = (c["regime"] == "helmholtz"
                  and abs(c["f0_est"] - sp.f0) / sp.f0 < 0.03)
            reg[i, j] = "helmholtz" if ok else str(c["regime"])
        print(f"    beta = {beta:.3f}: "
              + "".join("H" if reg[i, j] == "helmholtz" else
                        "h" if reg[i, j] == "higher_mode" else
                        "R" if reg[i, j] == "raucous" else "."
                        for i in range(N_FORCE)))
    return sp, forces, reg


def fit_boundaries(betas, forces, reg):
    """Fit power laws to the lower and upper edges of the Helmholtz band."""
    lo_b, lo_f, hi_b, hi_f = [], [], [], []
    for j, beta in enumerate(betas):
        idx = [i for i in range(len(forces)) if reg[i, j] == "helmholtz"]
        if not idx:
            continue
        lo_b.append(beta)
        lo_f.append(forces[min(idx)])
        hi_b.append(beta)
        hi_f.append(forces[max(idx)])

    def _fit(bs, fs_):
        if len(bs) < 3:
            return None
        p = np.polyfit(np.log(bs), np.log(fs_), 1)
        return float(np.exp(p[1])), float(p[0])

    return _fit(lo_b, lo_f), _fit(hi_b, hi_f), (lo_b, lo_f, hi_b, hi_f)


def main() -> None:
    t0 = time.time()
    betas = np.geomspace(0.04, 0.22, N_BETA)
    panels, summary, csv_rows = [], {}, []

    for key, ix, title in (
        ("sarangi", 0, "Sarangi melody string (gut, $Z$ = 0.120 kg/s)"),
        ("carnatic_violin", 0,
         "Carnatic violin Sa string (wound, $Z$ = 0.448 kg/s)"),
    ):
        inst = build_instrument(key)
        print(f"{key}: {N_BETA} x {N_FORCE} = {N_BETA*N_FORCE} simulations")
        sp, forces, reg = sweep(inst, ix, betas)
        fit_min, fit_max, edges = fit_boundaries(betas, forces, reg)
        panels.append({
            "betas": betas, "forces": forces, "regimes": reg,
            "title": title.replace("0.120", f"{sp.impedance:.3f}")
                          .replace("0.448", f"{sp.impedance:.3f}"),
            "fit_min": fit_min, "fit_max": fit_max,
        })
        summary[key] = {
            "string": sp.name,
            "impedance": sp.impedance,
            "lower_edge_exponent": fit_min[1] if fit_min else None,
            "upper_edge_exponent": fit_max[1] if fit_max else None,
            "schelleng_lower_exponent": -2.0,
            "schelleng_upper_exponent": -1.0,
            "n_helmholtz_cells": int((reg == "helmholtz").sum()),
            "n_cells": int(reg.size),
        }
        print(f"  lower edge exponent {fit_min[1]:+.2f} (Schelleng -2)")
        print(f"  upper edge exponent {fit_max[1]:+.2f} (Schelleng -1)\n")
        for j, b in enumerate(betas):
            for i, f in enumerate(forces):
                csv_rows.append([key, sp.name, f"{b:.4f}", f"{f:.5f}",
                                 reg[i, j]])

    fig = plot_schelleng(panels,
                         os.path.join(_bootstrap.FIG, "fig04_schelleng.png"))

    with open(os.path.join(_bootstrap.DAT, "schelleng_grid.csv"), "w",
              newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["instrument", "string", "beta", "bow_force_N", "regime"])
        wr.writerows(csv_rows)
    with open(os.path.join(_bootstrap.DAT, "schelleng_fits.json"), "w",
              encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)

    print(f"wrote {fig}")
    print(f"elapsed {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
