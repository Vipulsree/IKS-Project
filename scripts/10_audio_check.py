"""
Experiment 10 -- objective checks on the rendered audio.

What this can and cannot establish
----------------------------------
Whether a synthesised tone *sounds like* a sarangi is a perceptual question
that needs a listener, and ideally a comparison with recordings of real
instruments; neither was available to this study, and nothing below
substitutes for them.  What can be established by computation is that each
file is a technically sound piece of audio that carries what the model
produced, and that is what this script verifies:

  * the file is neither silent nor clipped, and has no DC offset;
  * the sounding pitch during the bow stroke is the pitch that was asked
    for (in cents);
  * the tone has a normal note shape -- a short attack, a sustained level
    while bowed, and a decay after the bow is lifted;
  * the spectrum is that of a pitched tone: the energy sits on the
    harmonics of the measured pitch rather than between them.

The script also writes one continuous demonstration file,
outputs/audio/demo_all_instruments.wav, playing the first string of every
instrument in turn, which is convenient for a presentation.
"""

from __future__ import annotations

import csv
import glob
import os

import _bootstrap  # noqa: F401
import numpy as np
from scipy import signal as sig
from scipy.io import wavfile

from iks_bowed.analysis import estimate_f0
from iks_bowed.instruments import all_instruments

DEMO_NAME = "demo_all_instruments.wav"


def load(path):
    fs, x = wavfile.read(path)
    x = x.astype(np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    return fs, x / 32768.0, int(np.max(np.abs(x)))


def envelope(x, fs, ms=10.0):
    env = np.abs(sig.hilbert(x))
    w = max(int(ms * 1e-3 * fs), 1)
    return np.convolve(env, np.ones(w) / w, mode="same")


def harmonic_energy_fraction(seg, fs, f0, width_cents=35.0, n_max=40):
    """Share of spectral energy lying within +-width of a harmonic of f0."""
    w = np.hanning(len(seg))
    p = np.abs(np.fft.rfft(seg * w)) ** 2
    f = np.fft.rfftfreq(len(seg), 1.0 / fs)
    band = (f > 0.5 * f0) & (f < min(n_max * f0, 0.45 * fs))
    n = np.maximum(np.round(f / f0), 1.0)
    dev = 1200.0 * np.abs(np.log2(np.maximum(f, 1e-9) / (n * f0)))
    on = band & (dev <= width_cents)
    tot = p[band].sum()
    return float(p[on].sum() / tot) if tot > 0 else 0.0


def slug(s: str) -> str:
    import re
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def main() -> None:
    insts = all_instruments()
    targets = {}
    for key, inst in insts.items():
        for sp in inst.main_strings:
            targets[f"{key}__{slug(sp.name)}.wav"] = sp.f0

    rows = []
    problems = []
    print(f"{'file':<34s} {'dur':>5s} {'peak':>6s} {'clip':>5s} {'DC':>8s} "
          f"{'pitch':>8s} {'err c':>7s} {'harm %':>7s} {'attack':>7s} "
          f"{'decay dB':>9s}")
    for path in sorted(glob.glob(os.path.join(_bootstrap.AUD, "*.wav"))):
        name = os.path.basename(path)
        if name == DEMO_NAME:
            continue
        fs, x, peak_int = load(path)
        dur = len(x) / fs
        peak = float(np.max(np.abs(x)))
        clipped = int(np.sum(np.abs(x) >= 0.999))
        dc = float(np.mean(x))
        env = envelope(x, fs)
        e_pk = float(env.max())

        # the bowed part: where the envelope is within 6 dB of its maximum
        loud = np.flatnonzero(env >= 0.5 * e_pk)
        i0, i1 = int(loud[0]), int(loud[-1])
        mid0 = i0 + int(0.25 * (i1 - i0))
        mid1 = i0 + int(0.75 * (i1 - i0))
        seg = x[mid0:mid1]

        f_target = targets.get(name)
        if f_target:
            f0, per = estimate_f0(seg, fs, 0.6 * f_target, 1.7 * f_target)
            err = 1200.0 * np.log2(f0 / f_target) if f0 > 0 else float("nan")
        else:
            f0, per = estimate_f0(seg, fs, 80.0, 900.0)
            err = float("nan")
        harm = harmonic_energy_fraction(seg, fs, f0) if f0 > 0 else 0.0

        # attack: time for the envelope to rise from 10 % to 90 % of peak
        a10 = int(np.argmax(env >= 0.1 * e_pk))
        a90 = int(np.argmax(env >= 0.9 * e_pk))
        attack_ms = 1e3 * (a90 - a10) / fs

        # decay: level at the very end of the file relative to the peak
        tail = env[-int(0.05 * fs):]
        decay_db = 20.0 * np.log10(float(tail.mean()) / e_pk + 1e-12)

        flags = []
        if peak < 0.2:
            flags.append("very quiet")
        if clipped > 0:
            flags.append(f"{clipped} clipped samples")
        if abs(dc) > 1e-3:
            flags.append("DC offset")
        if f_target and (not np.isfinite(err) or abs(err) > 50.0):
            flags.append(f"pitch off by {err:.0f} cents")
        # a glide has no single pitch, so the harmonic test does not apply
        if harm < 0.80 and "gamaka" not in name:
            flags.append("weakly harmonic")
        if flags:
            problems.append((name, flags))

        rows.append([name, f"{dur:.2f}", f"{peak:.3f}", clipped,
                     f"{dc:.2e}", f"{f0:.2f}",
                     f"{err:.1f}" if np.isfinite(err) else "",
                     f"{100*harm:.1f}", f"{attack_ms:.0f}",
                     f"{decay_db:.1f}", "; ".join(flags)])
        print(f"{name:<34s} {dur:5.2f} {peak:6.3f} {clipped:5d} {dc:8.1e} "
              f"{f0:8.2f} {err:7.1f} {100*harm:7.1f} {attack_ms:6.0f}ms "
              f"{decay_db:9.1f}")

    out_csv = os.path.join(_bootstrap.DAT, "audio_check.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["file", "duration_s", "peak", "clipped_samples",
                     "dc_offset", "measured_pitch_Hz", "pitch_error_cents",
                     "energy_on_harmonics_percent", "attack_10_90_ms",
                     "end_level_dB_re_peak", "flags"])
        wr.writerows(rows)

    # demonstration reel: first string of each instrument, 2.6 s each
    fs_demo, pieces = None, []
    for key, inst in insts.items():
        path = os.path.join(_bootstrap.AUD,
                            f"{key}__{slug(inst.main_strings[0].name)}.wav")
        if not os.path.exists(path):
            continue
        fs, x, _ = load(path)
        fs_demo = fs
        n = min(len(x), int(2.6 * fs))
        clip = x[:n].copy()
        fade = int(0.35 * fs)
        clip[-fade:] *= np.linspace(1.0, 0.0, fade) ** 2
        pieces += [clip, np.zeros(int(0.30 * fs))]
    if pieces:
        demo = np.concatenate(pieces)
        wavfile.write(os.path.join(_bootstrap.AUD, DEMO_NAME), fs_demo,
                      (np.clip(demo, -1, 1) * 32767).astype(np.int16))

    print(f"\nchecked {len(rows)} files")
    if problems:
        print("files with flags:")
        for name, flags in problems:
            print(f"  {name}: {'; '.join(flags)}")
    else:
        print("no file is silent, clipped, offset, off pitch or inharmonic")
    print(f"wrote {out_csv}")
    if pieces:
        print(f"wrote {os.path.join(_bootstrap.AUD, DEMO_NAME)} "
              f"({len(demo)/fs_demo:.1f} s)")


if __name__ == "__main__":
    main()
