"""
Experiment 8 -- gamaka: the continuous pitch inflection that defines the
idiom of these instruments.

The sarangi has no fingerboard.  The string is stopped by pressing the
nail-side of the left-hand fingers against it, and the player moves between
svaras by sliding rather than by lifting and placing.  Continuous
portamento (meend) is therefore not an ornament added to a line of discrete
notes; it is the default way the instrument moves, and it is a large part of
why the sarangi is described as the instrument closest to the human voice.

This experiment renders a short phrase in raga Yaman as one continuous bow
stroke with the sounding pitch sliding between svaras, and checks that the
measured pitch follows the commanded trajectory.

Modelling caveat (also stated in synthesis.gamaka_trajectory): the glide is
produced by modulating tension rather than speaking length.  The two give
the same instantaneous f0 but different trajectories for the inharmonicity
coefficient B, so the audible glide is faithful while the fine behaviour of
the upper partials during a wide meend is only qualitatively right.
"""

from __future__ import annotations

import csv
import os

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.analysis import estimate_f0
from iks_bowed.bow import BowGesture
from iks_bowed.instruments import build_instrument
from iks_bowed.plots import plot_gamaka
from iks_bowed.shruti import SVARA_RATIOS
from iks_bowed.synthesis import (
    SynthConfig,
    gamaka_trajectory,
    synthesise,
    write_wav,
)

DURATION = 4.2
FS_SIM = 88200.0
# a Yaman phrase: Sa - Re - Ga - Ma(tivra) - Pa - Ga - Re - Sa
PHRASE = ["S", "R", "G", "M'", "P", "G", "R", "S"]


def main() -> None:
    inst = build_instrument("sarangi")
    sp = inst.main_strings[0]
    ratios = [float(SVARA_RATIOS[s]) for s in PHRASE]

    gamma2, f_inst = gamaka_trajectory(
        sp, FS_SIM, DURATION, ratios, hold=0.20, glide=0.16
    )
    cfg = SynthConfig(duration=DURATION, fs_sim=FS_SIM)
    ges = BowGesture(attack=0.05, release=0.05, bow_off=DURATION - 0.25,
                     noise_frac=inst.gesture.noise_frac)
    res = synthesise(inst, 0, cfg, gesture=ges, gamma2_traj=gamma2)

    wav = os.path.join(_bootstrap.AUD, "sarangi_gamaka_yaman.wav")
    write_wav(wav, res.audio, res.fs_out)

    # track the measured pitch in short windows
    fs = res.fs_sim
    win = int(0.055 * fs)
    hop = int(0.022 * fs)
    tm, fm = [], []
    for i in range(0, len(res.f_bridge) - win, hop):
        seg = res.f_bridge[i:i + win]
        if np.sqrt(np.mean(seg ** 2)) < 1e-5:
            continue
        f0, per = estimate_f0(seg, fs, sp.f0 * 0.55, sp.f0 * 2.2)
        if per > 0.80 and f0 > 0:
            tm.append((i + win / 2) / fs)
            fm.append(f0)
    tm, fm = np.asarray(tm), np.asarray(fm)

    # error against the commanded trajectory, in cents
    cmd = np.interp(tm, np.arange(len(f_inst)) / fs, f_inst)
    cents_err = 1200.0 * np.log2(fm / cmd)
    mask = (tm > 0.25) & (tm < DURATION - 0.45)
    print(f"meend in raga Yaman on the {inst.name}: "
          f"{' '.join(PHRASE)}  (Sa = {sp.f0:.1f} Hz)")
    print(f"  pitch range {f_inst.min():.1f} - {f_inst.max():.1f} Hz")
    print(f"  tracked {mask.sum()} frames")
    print(f"  median |error| vs commanded f0: "
          f"{np.median(np.abs(cents_err[mask])):.1f} cents")
    print(f"  90th percentile |error|       : "
          f"{np.percentile(np.abs(cents_err[mask]), 90):.1f} cents")

    step = max(len(f_inst) // 4000, 1)
    fig = plot_gamaka({
        "name": inst.name,
        "phrase": " - ".join(PHRASE),
        "audio": res.audio, "fs": res.fs_out,
        "t_inst": (np.arange(len(f_inst)) / fs)[::step],
        "f_inst": f_inst[::step],
        "f_meas_t": tm, "f_meas": fm,
        "svara_hz": [sp.f0 * float(SVARA_RATIOS[s])
                     for s in ("S", "R", "G", "M'", "P")],
        "svara_names": ["Sa", "Re", "Ga", "Ma", "Pa"],
    }, os.path.join(_bootstrap.FIG, "fig10_gamaka.png"))

    path = os.path.join(_bootstrap.DAT, "gamaka_pitch_track.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["time_s", "commanded_f0_Hz", "measured_f0_Hz",
                     "error_cents"])
        for i in range(len(tm)):
            wr.writerow([f"{tm[i]:.4f}", f"{cmd[i]:.3f}", f"{fm[i]:.3f}",
                         f"{cents_err[i]:.3f}"])

    print(f"\nwrote {wav}\nwrote {fig}\nwrote {path}")


if __name__ == "__main__":
    main()
