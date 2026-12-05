"""
Experiment 7 -- the sympathetic (tarab) strings.

The classical sarangi carries thirty-five thin metal strings that are never
bowed.  They run under the playing strings, are tuned in three groups (a
chromatic set of fifteen, a set of nine tuned to the scale of the raga, and
eleven tuned to chosen notes of the raga; Bor 1986/87), and are set ringing
by the vibration of the bridge.

The same note is rendered twice, once with the resonance strings free and
once with them damped, and the two are compared in three ways:

(a) the radiated spectrum while the note is being bowed;
(b) the decay after the bow is lifted;
(c) the gain in each octave band, to show where the added sound lies.

What is and is not a result here
--------------------------------
Two parameters of the resonance strings are assumptions of this model, not
values taken from a source: how long they ring (their Q) and how strongly
they are coupled to the bridge and radiate (the gain).  The length and the
loudness of the halo follow directly from those two assumptions, so they
are illustrations of the mechanism rather than predictions.  To make that
visible instead of hiding it, the script varies the coupling by a factor of
four in each direction and reports what changes and what does not.

What does follow from sourced information is *where* the halo sits in
frequency, because that is fixed by the tuning of the thirty-five strings.

The coupling is one-way: the resonance strings are driven by the belly and
radiate, but do not react back on the bowed string.
"""

from __future__ import annotations

import csv
import os

import _bootstrap  # noqa: F401
import numpy as np
from scipy import signal as sig

from iks_bowed.analysis import estimate_t60, spectrum_db
from iks_bowed.bow import BowGesture
from iks_bowed.instruments import (
    all_instruments,
    build_instrument,
    sarangi_tarab_layout,
)
from iks_bowed.plots import plot_tarab
from iks_bowed.synthesis import SynthConfig, synthesise, write_wav

DURATION = 5.0
BOW_OFF = 2.0
STEADY = (1.0, 1.9)             # s, the "second second" of the bowed note
FACTORS = (0.25, 0.5, 1.0, 2.0, 4.0)


def envelope_db(x, fs, smooth_ms=12.0):
    env = np.abs(sig.hilbert(x))
    w = max(int(smooth_ms * 1e-3 * fs), 1)
    env = np.convolve(env, np.ones(w) / w, mode="same")
    return 20.0 * np.log10(env / (env.max() + 1e-18) + 1e-9)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def sympathetic_levels():
    """
    Realised level of the sympathetic bank, relative to the directly
    radiated tone, for every instrument that has one.  The coupling gains in
    instruments.py were set so that this comes out near -10 dB during the
    second second of a sustained note on the first string; this function
    measures what was actually achieved so that the report can state it.
    """
    fs = 88200.0
    dur = 2.2
    rows = []
    for key, inst in all_instruments().items():
        if inst.sympathetic is None:
            continue
        ges = BowGesture(attack=0.05, release=0.03, bow_off=dur - 0.3,
                         noise_frac=inst.gesture.noise_frac)
        on = synthesise(inst, 0, SynthConfig(duration=dur, fs_sim=fs,
                                             use_sympathetic=True),
                        gesture=ges).radiated
        off = synthesise(inst, 0, SynthConfig(duration=dur, fs_sim=fs,
                                              use_sympathetic=False),
                         gesture=ges).radiated
        a, b = int(STEADY[0] * fs), int(STEADY[1] * fs)
        ratio = 20.0 * np.log10(rms((on - off)[a:b]) / rms(off[a:b]))
        rows.append((key, len(inst.sympathetic.freqs),
                     inst.sympathetic.gain, ratio))
    return rows


def main() -> None:
    inst = build_instrument("sarangi")
    sp = inst.main_strings[0]
    gain = inst.sympathetic.gain
    ges = BowGesture(attack=0.05, release=0.03, bow_off=BOW_OFF,
                     noise_frac=inst.gesture.noise_frac)

    out = {}
    for label, use_sym in (("on", True), ("off", False)):
        cfg = SynthConfig(duration=DURATION, fs_sim=88200.0,
                          use_sympathetic=use_sym)
        out[label] = synthesise(inst, 0, cfg, gesture=ges)
        write_wav(os.path.join(_bootstrap.AUD, f"sarangi_tarab_{label}.wav"),
                  out[label].audio, out[label].fs_out)

    fs = out["on"].fs_sim
    direct = out["off"].radiated
    total = out["on"].radiated
    # The radiating stage is linear, so the sympathetic contribution at unit
    # gain can be separated exactly and rescaled without re-simulating.
    symp_unit = (total - direct) / gain

    i0, i1 = int(STEADY[0] * fs), int(STEADY[1] * fs)
    j0 = int((BOW_OFF + 1.0) * fs)
    j1 = j0 + int(0.2 * fs)
    tail = int((BOW_OFF + 0.12) * fs)

    def measures(x):
        return (
            20.0 * np.log10(rms(x[j0:j1]) / rms(x[i0:i1])),
            estimate_t60(x[tail:], fs),
        )

    res_off, t60_off = measures(direct)
    res_on, t60_on = measures(total)
    ratio_on = 20.0 * np.log10(gain * rms(symp_unit[i0:i1]) / rms(direct[i0:i1]))

    # spectra on a common reference
    f_on, raw_on = spectrum_db(total[i0:i1], fs, normalise=False)
    f_off, raw_off = spectrum_db(direct[i0:i1], fs, normalise=False)
    ref = raw_off.max()
    db_on, db_off = raw_on - ref, raw_off - ref

    edges = [100, 200, 400, 800, 1600, 3200, 6400]
    names, gains = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (f_on >= lo) & (f_on < hi)
        p_on = np.sum(10.0 ** (raw_on[m] / 10.0))
        p_off = np.sum(10.0 ** (raw_off[m] / 10.0))
        names.append(f"{lo}-{hi} Hz")
        gains.append(float(10.0 * np.log10(p_on / p_off)))

    layout = sarangi_tarab_layout(inst.sa_hz, inst.raga)
    print(f"sarangi first string ({sp.name}, {sp.f0:.1f} Hz); "
          f"{inst.n_tarab} resonance strings: "
          f"{len(layout['main'])} chromatic + {len(layout['right'])} on the "
          f"scale of raga {inst.raga} + {len(layout['upper'])} on chosen notes")
    print(f"resonance strings span {min(inst.sympathetic.freqs):.0f} - "
          f"{max(inst.sympathetic.freqs):.0f} Hz\n")
    print(f"{'quantity':<52s} {'free':>9s} {'damped':>9s}")
    print(f"{'sympathetic / direct level while bowing (dB)':<52s} "
          f"{ratio_on:9.1f} {'-':>9s}")
    print(f"{'level 1 s after the bow is lifted (dB re bowed)':<52s} "
          f"{res_on:9.1f} {res_off:9.1f}")
    print(f"{'T60 after the bow is lifted (s)':<52s} "
          f"{t60_on:9.2f} {t60_off:9.2f}")
    print("\ngain in power, octave bands, while bowing:")
    for nm, g in zip(names, gains):
        print(f"  {nm:<14s} {g:+6.2f} dB")

    print("\nsensitivity to the assumed coupling strength:")
    print(f"  {'coupling':>9s} {'symp/direct dB':>15s} "
          f"{'level after 1 s dB':>19s} {'T60 s':>7s}")
    sens = []
    for fac in FACTORS:
        x = direct + fac * gain * symp_unit
        ratio = 20.0 * np.log10(
            fac * gain * rms(symp_unit[i0:i1]) / rms(direct[i0:i1]))
        res, t60 = measures(x)
        sens.append((fac, ratio, res, t60))
        print(f"  {'x' + format(fac, 'g'):>9s} {ratio:15.1f} {res:19.1f} "
              f"{t60:7.2f}")

    tt = np.arange(len(total)) / fs
    step = max(len(tt) // 4000, 1)
    fig = plot_tarab({
        "name": inst.name,
        "f": f_on, "db_on": db_on, "db_off": db_off,
        "t": tt[::step],
        "env_on": envelope_db(total, fs)[::step],
        "env_off": envelope_db(direct, fs)[::step],
        "bow_off": BOW_OFF,
        "tarab_names": names, "tarab_gain_db": gains,
    }, os.path.join(_bootstrap.FIG, "fig09_tarab.png"))

    path = os.path.join(_bootstrap.DAT, "tarab_effect.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["quantity", "tarab_free", "tarab_damped"])
        wr.writerow(["sympathetic_over_direct_while_bowing_dB",
                     f"{ratio_on:.3f}", ""])
        wr.writerow(["level_1s_after_lift_dB", f"{res_on:.3f}",
                     f"{res_off:.3f}"])
        wr.writerow(["T60_after_bow_lift_s", f"{t60_on:.4f}",
                     f"{t60_off:.4f}"])
        wr.writerow([])
        wr.writerow(["octave_band", "gain_dB", ""])
        for nm, g in zip(names, gains):
            wr.writerow([nm, f"{g:.3f}", ""])
        wr.writerow([])
        wr.writerow(["coupling_factor", "sympathetic_over_direct_dB",
                     "level_1s_after_lift_dB", "T60_s"])
        for fac, ratio, res, t60 in sens:
            wr.writerow([f"{fac:g}", f"{ratio:.3f}", f"{res:.3f}",
                         f"{t60:.4f}"])

    print("\nrealised sympathetic level, all instruments "
          "(target about -10 dB):")
    levels = sympathetic_levels()
    for key, n_str, g, ratio in levels:
        print(f"  {key:<14s} {n_str:3d} strings  gain {g:5.3f}  "
              f"{ratio:+6.1f} dB")
    with open(os.path.join(_bootstrap.DAT, "sympathetic_levels.csv"), "w",
              newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["instrument", "n_sympathetic_strings", "coupling_gain",
                     "sympathetic_over_direct_dB"])
        for key, n_str, g, ratio in levels:
            wr.writerow([key, n_str, f"{g:.4f}", f"{ratio:.2f}"])

    print(f"\nwrote {fig}\nwrote {path}")


if __name__ == "__main__":
    main()
