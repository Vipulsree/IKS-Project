"""
Experiment 6 -- synthesis and comparative analysis.

Renders one bowed stroke on every string of every instrument, writes the
audio, and measures a common descriptor set on the steady part of each
tone.  The bow force comes from the calibration of experiment 2, so every
tone is produced inside its own string's measured Helmholtz band and the
comparison is between instruments rather than between accidental bowing
conditions.

Outputs
  outputs/audio/<instrument>_<string>.wav
  outputs/data/tone_descriptors.csv
  outputs/figures/fig07_spectra.png
  outputs/figures/fig08_spectrograms.png
  outputs/figures/fig11_comparison.png
"""

from __future__ import annotations

import csv
import os
import re
import time

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.analysis import (
    describe_tone,
    harmonic_amplitudes,
    spectrum_db,
)
from iks_bowed.bow import BowGesture
from iks_bowed.instruments import all_instruments
from iks_bowed.plots import plot_comparison, plot_spectra, plot_spectrograms
from iks_bowed.synthesis import SynthConfig, synthesise, write_wav

DURATION = 4.5
BOW_OFF = 1.30
FS_SIM = 88200.0
STEADY = (0.14, 0.28)      # fractions of the buffer inside the bowed part
# The buffer is long because T60 here reaches 5-8 s: measuring a decay
# time needs a tail long enough for the level to fall 15 dB after the
# bow is lifted, otherwise the longest-ringing strings simply report
# 'not measurable'.


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def main() -> None:
    t0 = time.time()
    cfg = SynthConfig(duration=DURATION, fs_sim=FS_SIM)
    rows, spectra, spectrograms, comp = [], [], [], []

    for key, inst in all_instruments().items():
        for ix, sp in enumerate(inst.main_strings):
            ges = BowGesture(attack=inst.gesture.attack, release=0.03,
                             bow_off=BOW_OFF,
                             noise_frac=inst.gesture.noise_frac)
            res = synthesise(inst, ix, cfg, gesture=ges)
            d = describe_tone(
                f"{inst.name} / {sp.name}", res.radiated, res.f_bridge,
                res.v_rel, res.fs_sim, sp.f0, res.bow.v_bow,
                steady_from=STEADY[0], steady_to=STEADY[1],
                t60_from=(BOW_OFF + 0.08) / DURATION,
            ).as_dict()
            d["instrument"] = key
            d["string"] = sp.name
            d["bow_force_N"] = res.bow.f_bow
            d["normalised_centroid"] = (
                d["centroid"] / d["f0_est"] if d["f0_est"] > 0 else float("nan")
            )
            rows.append(d)

            wav = os.path.join(_bootstrap.AUD, f"{key}__{slug(sp.name)}.wav")
            write_wav(wav, res.audio, res.fs_out)

            if ix == 0:
                i0 = int(STEADY[0] * len(res.radiated))
                i1 = int(STEADY[1] * len(res.radiated))
                seg = res.radiated[i0:i1]
                f, db = spectrum_db(seg, res.fs_sim)
                hf, ha = harmonic_amplitudes(seg, res.fs_sim, d["f0_est"], 26)
                keep = hf > 0
                hdb = 20 * np.log10(ha[keep] / (ha[keep].max() + 1e-18))
                spectra.append({
                    "name": inst.name, "f": f, "db": db, "f0": d["f0_est"],
                    "harm_f": hf[keep], "harm_db": hdb,
                    "slope": d["slope_db_oct"],
                })
                spectrograms.append({
                    "name": inst.name, "audio": res.audio, "fs": res.fs_out,
                })
                comp.append({
                    "name": inst.name,
                    "centroid": d["centroid"],
                    "rolloff85": d["rolloff85"],
                    "slope_db_oct": d["slope_db_oct"],
                    "hnr_db": d["hnr_db"],
                    "t60": d["t60"],
                    "normalised_centroid": d["normalised_centroid"],
                })

            print(f"{key:<16s} {sp.name:<13s} f0 {d['f0_est']:7.2f} Hz  "
                  f"{d['regime']:<12s} slip/p {d['slips_per_period']:4.2f}  "
                  f"cen {d['centroid']:6.0f} Hz  HNR {d['hnr_db']:5.1f} dB  "
                  f"T60 {d['t60']:5.2f} s")

    fields = ["instrument", "string", "f0_target", "f0_est", "bow_force_N",
              "regime", "periodicity", "slips_per_period", "stick_fraction",
              "centroid", "normalised_centroid", "spread", "rolloff85",
              "flatness", "hnr_db", "slope_db_oct", "t1", "t2", "t3",
              "odd_even", "t60", "b_fit"]
    path = os.path.join(_bootstrap.DAT, "tone_descriptors.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.5g}" if isinstance(v, float) else v)
                         for k, v in r.items() if k in fields})

    f1 = plot_spectra(spectra, os.path.join(_bootstrap.FIG,
                                            "fig07_spectra.png"))
    f2 = plot_spectrograms(spectrograms,
                           os.path.join(_bootstrap.FIG,
                                        "fig08_spectrograms.png"))
    f3 = plot_comparison(comp, os.path.join(_bootstrap.FIG,
                                            "fig11_comparison.png"))

    n_helm = sum(1 for r in rows if r["regime"] == "helmholtz")
    print(f"\n{n_helm}/{len(rows)} tones in the Helmholtz regime")
    print(f"wrote {path}\nwrote {f1}\nwrote {f2}\nwrote {f3}")
    print(f"wrote {len(rows)} WAV files to {_bootstrap.AUD}")
    print(f"elapsed {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
