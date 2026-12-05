"""
Run the whole study, in order.

    python scripts/run_all.py

Experiment 2 (bow-force calibration) must run before experiments 6-8,
because those read the calibrated bow force for every string.  Expect
roughly fifteen minutes in total on a laptop.
"""

from __future__ import annotations

import importlib
import os
import sys
import time

import _bootstrap  # noqa: F401

STEPS = [
    ("00_parameters", "tonal framework and instrument parameter tables"),
    ("01_validation", "validation of the finite-difference solver"),
    ("02_bow_calibration", "bow-force calibration (slowest step)"),
    ("03_helmholtz", "Helmholtz motion and the stick-slip cycle"),
    ("04_schelleng", "Schelleng playability diagrams"),
    ("05_body", "body resonances: membrane against wooden corpus"),
    ("06_synthesis", "synthesis of all instruments and comparison"),
    ("07_tarab", "effect of the sympathetic strings"),
    ("08_gamaka", "gamaka / meend"),
    ("09_stiffness", "how bending stiffness limits bowability"),
    ("10_audio_check", "objective checks on the rendered audio"),
]


def main() -> None:
    only = sys.argv[1:]
    t0 = time.time()
    for name, desc in STEPS:
        if only and not any(o in name for o in only):
            continue
        print("\n" + "=" * 74)
        print(f"  {name}  --  {desc}")
        print("=" * 74)
        t = time.time()
        mod = importlib.import_module(name)
        mod.main()
        print(f"[{name} finished in {time.time() - t:.0f} s]")
    print(f"\nall done in {time.time() - t0:.0f} s")
    print(f"figures : {_bootstrap.FIG}")
    print(f"audio   : {_bootstrap.AUD}")
    print(f"data    : {_bootstrap.DAT}")


if __name__ == "__main__":
    main()
