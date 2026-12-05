"""
analysis.py -- signal analysis used to characterise the simulated tones.

Grouped into

*   pitch and periodicity        (autocorrelation, FFT-based)
*   stick-slip diagnostics       (stick fraction, slips per period, regime)
*   spectral description         (harmonic amplitudes, centroid, tristimulus)
*   decay                        (T60 by regression on the log envelope)
*   inharmonicity                (least-squares fit of f_n = n f0 sqrt(1+Bn^2))
"""

from __future__ import annotations

import math
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy import signal as sig

__all__ = [
    "autocorrelation",
    "estimate_f0",
    "periodicity",
    "slip_metrics",
    "classify_regime",
    "harmonic_amplitudes",
    "spectral_descriptors",
    "estimate_t60",
    "hnr_db",
    "fit_inharmonicity",
    "spectrum_db",
    "ToneDescriptors",
    "describe_tone",
]


# --------------------------------------------------------------------------
# pitch / periodicity
# --------------------------------------------------------------------------
def autocorrelation(x: np.ndarray, max_lag: Optional[int] = None) -> np.ndarray:
    """
    Normalised autocorrelation via FFT, r[0] = 1.

    (The direct O(N^2) form is unusable for the signal lengths here.)
    """
    x = np.asarray(x, dtype=float)
    x = x - x.mean()
    n = len(x)
    if max_lag is None:
        max_lag = n // 2
    nfft = 1 << int(np.ceil(np.log2(2 * n)))
    f = np.fft.rfft(x, nfft)
    r = np.fft.irfft(f * np.conj(f), nfft)[: max_lag + 1]
    if r[0] <= 0.0:
        return np.zeros(max_lag + 1)
    return r / r[0]


def estimate_f0(
    x: np.ndarray, fs: float, f_lo: float = 60.0, f_hi: float = 1500.0
) -> Tuple[float, float]:
    """
    Fundamental frequency and the autocorrelation coefficient at that lag
    (a periodicity score in [-1, 1]).

    Sub-sample accuracy from a parabolic fit about the peak.  Octave errors
    are suppressed by preferring the *lowest* lag whose correlation is within
    5 % of the global maximum.
    """
    r = autocorrelation(x, max_lag=int(fs / f_lo) + 2)
    lo = max(int(fs / f_hi), 1)
    hi = min(int(fs / f_lo), len(r) - 2)
    if hi <= lo + 1:
        return 0.0, 0.0
    seg = r[lo:hi]
    peaks, _ = sig.find_peaks(seg)
    if peaks.size == 0:
        return 0.0, 0.0
    rmax = seg[peaks].max()
    good = peaks[seg[peaks] >= 0.95 * rmax]
    p = int(good[0]) + lo
    y0, y1, y2 = r[p - 1], r[p], r[p + 1]
    denom = y0 - 2.0 * y1 + y2
    delta = 0.5 * (y0 - y2) / denom if abs(denom) > 1e-15 else 0.0
    lag = p + np.clip(delta, -0.5, 0.5)
    return float(fs / lag), float(y1)


def hnr_db(x: np.ndarray, fs: float, f0: float) -> float:
    """
    Harmonic-to-noise ratio in dB, from the normalised autocorrelation
    coefficient r at one period:

        HNR = 10 log10( r / (1 - r) )

    If the signal is a periodic component plus uncorrelated noise, r is the
    fraction of the power that is periodic, so r/(1-r) is the harmonic-to-
    noise power ratio.  This is preferred here over spectral flatness, which
    saturates numerically at zero for strongly harmonic tones and therefore
    cannot distinguish a clean bowed tone from a breathy one.
    """
    r = periodicity(x, fs, f0)
    r = float(np.clip(r, 1e-6, 1.0 - 1e-6))
    return 10.0 * math.log10(r / (1.0 - r))


def periodicity(x: np.ndarray, fs: float, f0: float) -> float:
    """Autocorrelation coefficient at exactly one period of ``f0``."""
    lag = fs / f0
    r = autocorrelation(x, max_lag=int(lag) + 2)
    i = int(round(lag))
    if i >= len(r):
        return 0.0
    return float(r[i])


# --------------------------------------------------------------------------
# stick-slip diagnostics
# --------------------------------------------------------------------------
def slip_metrics(
    v_rel: np.ndarray, fs: float, f0: float, v_bow: float
) -> Dict[str, float]:
    """
    Quantify the stick-slip cycle.

    During *stick* the string travels with the bow, so v_rel ~ 0.  During
    *slip* it runs backwards, v_rel ~ -v_bow(1/beta - 1) < 0.  A slip is
    detected as a downward crossing of -0.5 v_bow, with hysteresis at
    -0.15 v_bow to avoid double-counting ripple.

    Ideal Helmholtz motion gives exactly one slip per period and a stick
    fraction of (1 - beta).
    """
    v_rel = np.asarray(v_rel, dtype=float)
    if f0 <= 0 or v_rel.size == 0:
        return {"slips_per_period": 0.0, "stick_fraction": 0.0, "n_slips": 0.0}
    period = fs / f0

    # Light smoothing removes the ripple that rides on the Helmholtz corner
    # (and the numerical ringing of the stiff-string scheme) without
    # blurring a genuine slip, whose duration is ~beta of a period.
    w = max(int(period / 32.0), 1)
    if w > 1:
        v_s = np.convolve(v_rel, np.ones(w) / w, mode="same")
    else:
        v_s = v_rel

    hi_th = -0.5 * v_bow
    lo_th = -0.15 * v_bow
    refractory = int(0.25 * period)   # two slips cannot be closer than this
    slipping = False
    n_slips = 0
    slip_samples = 0
    last_onset = -(10 ** 9)
    for i, v in enumerate(v_s):
        if slipping:
            slip_samples += 1
            if v > lo_th:
                slipping = False
        elif v < hi_th:
            slipping = True
            slip_samples += 1
            if i - last_onset >= refractory:
                n_slips += 1
                last_onset = i
    n_periods = len(v_rel) * f0 / fs
    return {
        "slips_per_period": n_slips / n_periods if n_periods > 0 else 0.0,
        "stick_fraction": 1.0 - slip_samples / max(len(v_rel), 1),
        "n_slips": float(n_slips),
    }


def classify_regime(
    v_rel: np.ndarray,
    f_bridge: np.ndarray,
    fs: float,
    f0_target: float,
    v_bow: float,
) -> Dict[str, object]:
    """
    Label the steady-state vibration regime, following the categories
    established by Raman (1918) and used in the Schelleng (1973) diagram.

    helmholtz      one slip per period, strongly periodic at f0
    higher_mode    periodic but with several slips per period ("higher modes
                   of bowing" in Raman's terminology)
    raucous        aperiodic / irregular -- too much bow force
    surface_sound  too little bow force: the Helmholtz corner cannot trigger
                   the next slip, the string never fully sticks, output is
                   weak and rich in partials but at low amplitude
    silent         essentially no oscillation
    """
    f0_est, per = estimate_f0(f_bridge, fs, 0.4 * f0_target, 4.0 * f0_target)
    sm = slip_metrics(v_rel, fs, f0_target, v_bow)
    amp = float(np.sqrt(np.mean(f_bridge ** 2)))
    rel_err = abs(f0_est - f0_target) / f0_target if f0_target > 0 else 1.0

    if amp < 1e-6:
        label = "silent"
    elif per < 0.60:
        label = "raucous"
    elif sm["slips_per_period"] < 0.35:
        label = "surface_sound"
    elif sm["slips_per_period"] > 1.45:
        label = "higher_mode"
    elif rel_err > 0.12:
        label = "higher_mode" if f0_est > f0_target else "raucous"
    else:
        label = "helmholtz"
    out: Dict[str, object] = {
        "regime": label,
        "f0_est": f0_est,
        "f0_rel_error": rel_err,
        "periodicity": per,
        "rms": amp,
    }
    out.update(sm)
    return out


# --------------------------------------------------------------------------
# spectral description
# --------------------------------------------------------------------------
def spectrum_db(
    x: np.ndarray,
    fs: float,
    n_fft: Optional[int] = None,
    window: str = "hann",
    normalise: bool = True,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Single-sided magnitude spectrum in dB.

    ``normalise`` subtracts the peak so the spectrum reads 0 dB at its
    maximum.  Set it to False when two spectra are to be *compared*: peak
    normalising each one separately destroys the level difference between
    them, which is usually the quantity of interest.
    """
    x = np.asarray(x, dtype=float)
    if n_fft is None:
        n_fft = 1 << int(np.ceil(np.log2(len(x))))
    w = sig.get_window(window, len(x))
    xw = x * w
    sp = np.abs(np.fft.rfft(xw, n_fft)) / np.sum(w) * 2.0
    f = np.fft.rfftfreq(n_fft, 1.0 / fs)
    db = 20.0 * np.log10(sp + 1e-16)
    return (f, db - db.max()) if normalise else (f, db)


def harmonic_amplitudes(
    x: np.ndarray, fs: float, f0: float, n_harm: int = 30, bw_cents: float = 45.0
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Peak magnitude of the first ``n_harm`` partials, with *progressive*
    partial tracking.

    A fixed window around n*f0 fails for a stiff string: with B = 4e-4 the
    30th partial sits 270 cents sharp of 30*f0, far outside any sensible
    fixed window, and the search then locks onto the window edge and
    corrupts the inharmonicity fit.  Instead the expected position of
    partial n is predicted from the stiff-string law using the value of B
    estimated from the partials already found,

        f_n^pred = n f0 sqrt(1 + B_est n^2),

    and only a narrow window around that prediction is searched.  Returns
    (frequencies_found, linear_amplitudes); zeros mark partials not found.
    """
    x = np.asarray(x, dtype=float)
    n_fft = 1 << (int(np.ceil(np.log2(max(len(x), 1024)))) + 1)
    w = sig.get_window("blackmanharris", len(x))
    mag = np.abs(np.fft.rfft(x * w, n_fft)) / np.sum(w) * 2.0
    f = np.fft.rfftfreq(n_fft, 1.0 / fs)
    fac = 2.0 ** (bw_cents / 1200.0)

    found_f = np.zeros(n_harm)
    found_a = np.zeros(n_harm)
    b_est = 0.0
    for i in range(1, n_harm + 1):
        fc = i * f0 * math.sqrt(max(1.0 + b_est * i * i, 1e-12))
        if fc > 0.45 * fs:
            break
        m = (f >= fc / fac) & (f <= fc * fac)
        if not np.any(m):
            continue
        idx = np.flatnonzero(m)
        j = idx[int(np.argmax(mag[idx]))]
        found_f[i - 1] = f[j]
        found_a[i - 1] = mag[j]
        # refresh the B estimate from the partials found so far (n >= 4)
        if i >= 4:
            ns = np.arange(1, i + 1, dtype=float)
            ff = found_f[:i]
            ok = ff > 0
            if ok.sum() >= 4:
                y = (ff[ok] / ns[ok]) ** 2
                xx = ns[ok] ** 2
                slope, intercept = np.polyfit(xx, y, 1)
                if intercept > 0 and slope > 0:
                    b_est = float(np.clip(slope / intercept, 0.0, 5e-3))
    return found_f, found_a


def spectral_descriptors(x: np.ndarray, fs: float) -> Dict[str, float]:
    """
    Timbre descriptors computed from the power spectrum.

    centroid  : brightness, Hz
    spread    : spectral standard deviation, Hz
    rolloff85 : frequency below which 85 % of the energy lies, Hz
    flatness  : geometric/arithmetic mean ratio (1 = noise-like, 0 = tonal)
    """
    x = np.asarray(x, dtype=float)
    w = sig.get_window("hann", len(x))
    n_fft = 1 << int(np.ceil(np.log2(len(x))))
    p = np.abs(np.fft.rfft(x * w, n_fft)) ** 2
    f = np.fft.rfftfreq(n_fft, 1.0 / fs)
    band = (f >= 30.0) & (f <= 0.45 * fs)
    f, p = f[band], p[band]
    tot = p.sum()
    if tot <= 0.0:
        return {"centroid": 0.0, "spread": 0.0, "rolloff85": 0.0, "flatness": 0.0}
    centroid = float(np.sum(f * p) / tot)
    spread = float(np.sqrt(np.sum((f - centroid) ** 2 * p) / tot))
    c = np.cumsum(p) / tot
    rolloff = float(f[int(np.searchsorted(c, 0.85))])
    # Floor the spectrum 120 dB below its peak before taking the geometric
    # mean: without a floor the empty bins of a strongly harmonic spectrum
    # drive the geometric mean to zero and the measure saturates at 0.
    pf = p + 1e-12 * p.max()
    gm = float(np.exp(np.mean(np.log(pf))))
    am = float(np.mean(pf))
    return {
        "centroid": centroid,
        "spread": spread,
        "rolloff85": rolloff,
        "flatness": gm / am if am > 0 else 0.0,
    }


def tristimulus(amps: np.ndarray) -> Tuple[float, float, float]:
    """
    Tristimulus coefficients (Pollard and Jansson):
        T1 = a1 / sum(a),  T2 = (a2+a3+a4)/sum(a),  T3 = sum(a>=5)/sum(a)
    """
    a = np.asarray(amps, dtype=float)
    s = a.sum()
    if s <= 0.0:
        return 0.0, 0.0, 0.0
    t1 = a[0] / s if a.size >= 1 else 0.0
    t2 = a[1:4].sum() / s if a.size >= 2 else 0.0
    t3 = a[4:].sum() / s if a.size >= 5 else 0.0
    return float(t1), float(t2), float(t3)


def odd_even_ratio(amps: np.ndarray) -> float:
    a = np.asarray(amps, dtype=float)
    odd = a[0::2].sum()      # partials 1, 3, 5, ...
    even = a[1::2].sum()     # partials 2, 4, 6, ...
    return float(odd / even) if even > 0 else float("inf")


def spectral_slope_db_per_octave(freqs: np.ndarray, amps: np.ndarray) -> float:
    """
    Least-squares slope of 20log10(a) against log2(f) -- the Helmholtz
    sawtooth has amplitude ~ 1/n, i.e. -6 dB/octave.
    """
    m = (freqs > 0) & (amps > 0)
    if m.sum() < 3:
        return float("nan")
    x = np.log2(freqs[m])
    y = 20.0 * np.log10(amps[m])
    return float(np.polyfit(x, y, 1)[0])


# --------------------------------------------------------------------------
# decay and inharmonicity
# --------------------------------------------------------------------------
def estimate_t60(
    x: np.ndarray,
    fs: float,
    drop_db: float = 15.0,
    smooth_ms: float = 8.0,
    from_frac: float = 0.0,
) -> float:
    """
    T60 by linear regression on the decaying log envelope.

    The fit is taken over the ``drop_db`` dB below the peak and
    extrapolated to 60 dB.  The default of 15 dB is deliberately modest:
    these instruments ring for several seconds, so a 20 or 30 dB fall does
    not fit inside the decay tail of a rendered stroke, and demanding one
    simply returns 'not measurable' for the longest-ringing strings.  ``from_frac`` restricts
    the analysis to the tail of the signal, which is what is needed here:
    during the bow stroke the amplitude is sustained, so a decay time is
    only defined after the bow is lifted.
    """
    x = np.asarray(x, dtype=float)
    if from_frac > 0.0:
        x = x[int(from_frac * len(x)):]
    env = np.abs(sig.hilbert(x))
    w = max(int(smooth_ms * 1e-3 * fs), 1)
    env = np.convolve(env, np.ones(w) / w, mode="same")
    # Where does the decay start?  Two failure modes have to be avoided when
    # the caller has already windowed the signal to the tail (from_frac > 0).
    # Taking the global argmax is wrong, because beating between sympathetic
    # strings can put a local envelope maximum well into the tail and leave
    # too little data after it to fit.  Taking the first sample is also
    # wrong, because the sympathetic bank keeps building for a moment after
    # the bow is lifted, so the envelope can still rise several dB before it
    # turns over.  The decay onset is therefore the maximum within the first
    # part of the window only.
    if from_frac > 0.0:
        head = max(int(0.30 * env.size), 1)
        i_pk = int(np.argmax(env[:head]))
    else:
        i_pk = int(np.argmax(env))
    env = env[i_pk:]
    if env.size < 10 or env[0] <= 0:
        return float("nan")
    db = 20.0 * np.log10(env / env[0] + 1e-18)
    end = np.flatnonzero(db <= -drop_db)
    if end.size == 0:
        return float("nan")
    i_end = int(end[0])
    if i_end < 10:
        return float("nan")
    t = np.arange(i_end) / fs
    slope = np.polyfit(t, db[:i_end], 1)[0]     # dB/s, negative
    if slope >= -1e-9:
        return float("nan")
    return float(-60.0 / slope)


def fit_inharmonicity(
    freqs: np.ndarray, amps: Optional[np.ndarray] = None, min_amp_db: float = -60.0
) -> Tuple[float, float]:
    """
    Least-squares fit of the stiff-string law f_n = n f0 sqrt(1 + B n^2).

    Linearised as  (f_n / n)^2 = f0^2 + (f0^2 B) n^2, a straight line in
    n^2, giving f0 from the intercept and B from the slope.
    """
    f = np.asarray(freqs, dtype=float)
    n = np.arange(1, f.size + 1, dtype=float)
    m = f > 0
    if amps is not None:
        a = np.asarray(amps, dtype=float)
        peak = a.max() if a.max() > 0 else 1.0
        m &= 20.0 * np.log10(a / peak + 1e-18) > min_amp_db
    if m.sum() < 4:
        return float("nan"), float("nan")
    y = (f[m] / n[m]) ** 2
    xx = n[m] ** 2
    slope, intercept = np.polyfit(xx, y, 1)
    if intercept <= 0.0:
        return float("nan"), float("nan")
    f0 = math.sqrt(intercept)
    return f0, float(slope / intercept)


# --------------------------------------------------------------------------
# one-stop description
# --------------------------------------------------------------------------
@dataclass
class ToneDescriptors:
    name: str
    f0_target: float
    f0_est: float
    periodicity: float
    regime: str
    slips_per_period: float
    stick_fraction: float
    centroid: float
    spread: float
    rolloff85: float
    flatness: float
    hnr_db: float
    slope_db_oct: float
    t1: float
    t2: float
    t3: float
    odd_even: float
    t60: float
    b_fit: float

    def as_dict(self) -> Dict[str, object]:
        return asdict(self)


def describe_tone(
    name: str,
    radiated: np.ndarray,
    f_bridge: np.ndarray,
    v_rel: np.ndarray,
    fs: float,
    f0_target: float,
    v_bow: float,
    steady_from: float = 0.35,
    steady_to: float = 1.0,
    n_harm: int = 30,
    t60_from: float = 0.0,
) -> ToneDescriptors:
    """
    Full descriptor set for one synthesised tone.

    ``steady_from`` and ``steady_to`` bracket the *bowed steady state* as
    fractions of the buffer.  Both matter: including the attack transient
    biases the regime classification, and including the free decay after the
    bow is lifted biases every spectral measure, because the high partials
    die away faster than the low ones and the measured spectral slope then
    steepens by several dB per octave for reasons that have nothing to do
    with the instrument.
    """
    n = len(radiated)
    i0, i1 = int(steady_from * n), int(steady_to * n)
    i1 = max(i1, i0 + 64)
    rad = radiated[i0:i1]
    reg = classify_regime(v_rel[i0:i1], f_bridge[i0:i1], fs, f0_target, v_bow)
    f0 = reg["f0_est"] if reg["f0_est"] > 0 else f0_target
    hf, ha = harmonic_amplitudes(rad, fs, f0, n_harm)
    sd = spectral_descriptors(rad, fs)
    t1, t2, t3 = tristimulus(ha)
    hf_s, hb = harmonic_amplitudes(f_bridge[i0:i1], fs, f0, n_harm)
    _, b_fit = fit_inharmonicity(hf_s, hb)
    return ToneDescriptors(
        name=name,
        f0_target=f0_target,
        f0_est=float(f0),
        periodicity=float(reg["periodicity"]),
        regime=str(reg["regime"]),
        slips_per_period=float(reg["slips_per_period"]),
        stick_fraction=float(reg["stick_fraction"]),
        centroid=sd["centroid"],
        spread=sd["spread"],
        rolloff85=sd["rolloff85"],
        flatness=sd["flatness"],
        hnr_db=hnr_db(rad, fs, f0),
        slope_db_oct=spectral_slope_db_per_octave(hf, ha),
        t1=t1,
        t2=t2,
        t3=t3,
        odd_even=odd_even_ratio(ha),
        t60=estimate_t60(radiated, fs, from_frac=t60_from),
        b_fit=b_fit,
    )
