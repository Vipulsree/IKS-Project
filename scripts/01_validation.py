"""
Experiment 1 -- validation of the numerical solver.

Four independent checks, each comparing the simulation against something
known in closed form:

(a) Energy conservation.  With sigma0 = sigma1 = 0 and no bow, the discrete
    energy of the scheme must be conserved exactly.  This tests the spatial
    operators, the boundary conditions and the time stepping together.

(b) Grid convergence.  The error in the computed fundamental must fall as
    h^2, confirming the scheme is second-order accurate as derived.

(c) Free eigenfrequencies.  A plucked, undamped stiff string must reproduce
    f_n from  omega_n^2 = gamma^2 k_n^2 + kappa^2 k_n^4.  This is the test
    of the fourth-derivative (bending stiffness) term specifically.

(d) Mode locking.  The same string, plucked and then bowed.  Plucked, its
    partials must show the full stiffness-stretched inharmonicity.  Bowed,
    the stick-slip mechanism is a self-sustained nonlinear oscillation whose
    partials are harmonics of one period, so the stretching must disappear.
    This is a physical result rather than a numerical check, and it explains
    why inharmonicity is audible on a plucked or struck string but not on a
    steadily bowed one.
"""

from __future__ import annotations

import csv
import json
import os

import _bootstrap  # noqa: F401
import numpy as np

from iks_bowed.analysis import (
    estimate_f0,
    fit_inharmonicity,
    harmonic_amplitudes,
)
from iks_bowed.bow import BowGesture, BowParams
from iks_bowed.calibration import find_force_window
from iks_bowed.fdstring import (
    BowedStringFD,
    discrete_mode_frequencies,
    max_stable_k,
)
from iks_bowed.instruments import build_instrument
from iks_bowed.plots import plot_validation
from iks_bowed.strings import StringParams, modal_frequencies


def sur_string() -> StringParams:
    """The sarangi's first playing string, as specified in instruments.py."""
    return build_instrument("sarangi").main_strings[0]


def undamped() -> StringParams:
    """
    The same string with its damping switched off, for the checks that need
    a lossless system.  Validating on the string the study actually uses --
    a thick, stiff gut string with B = 1.4e-3 -- is a harder test of the
    bending-stiffness term than a thin generic string would be.
    """
    sp = sur_string()
    sp.sigma0 = 0.0
    sp.sigma1 = 0.0
    return sp


def check_energy(fs=88200.0, n=6000):
    sp = undamped()
    st = BowedStringFD(sp, fs, BowParams(f_bow=0.0))
    st.pluck(0.3, 1e-4)
    e = np.empty(n)
    for i in range(n):
        st.step(0.0, 0.0)
        e[i] = st.energy()
    return np.arange(n) / fs, e


def check_convergence(margin=0.90, dur=0.5):
    """
    Fundamental of a plucked undamped string against theory, vs grid size.

    The grid is refined directly (N is prescribed) and the time step is then
    set to a *fixed fraction* ``margin`` of the largest stable step for that
    grid.  Holding the stability margin constant keeps the Courant number the
    same at every refinement level; refining through the sample rate instead
    lets N = floor(L/h_min) jump around, which changes the dispersion-error
    prefactor from point to point and corrupts the fitted order.
    """
    sp = undamped()
    f_theory = float(modal_frequencies(sp, 1)[0])
    ns, errs = [], []
    for n_cells in (40, 60, 90, 135, 200, 300, 450, 675):
        h = sp.length / n_cells
        k = margin * max_stable_k(sp, h)
        f_disc = float(discrete_mode_frequencies(sp, h, k, 1)[0])
        ns.append(n_cells)
        errs.append(abs(f_disc - f_theory) / f_theory)
    return np.array(ns), np.array(errs), f_theory


def check_scheme_matches_theory(n_cells=90, margin=0.90, dur=0.6):
    """
    Cross-check: the *simulated* fundamental must equal the scheme's own
    exact discrete eigenfrequency (not the continuous one).  This confirms
    that the implementation realises the scheme whose order was measured
    analytically above.
    """
    sp = undamped()
    h = sp.length / n_cells
    k = margin * max_stable_k(sp, h)
    fs = 1.0 / k
    f_disc = float(discrete_mode_frequencies(sp, h, k, 1)[0])
    st = BowedStringFD(sp, fs, BowParams(f_bow=0.0), n_cells=n_cells)
    st.pluck(0.3, 1e-4)
    n = int(fs * dur)
    y = np.empty(n)
    for i in range(n):
        y[i] = st.step(0.0, 0.0)[0]
    f_sim = _fft_peak(y, fs, f_disc * 0.8, f_disc * 1.2)
    return f_sim, f_disc, abs(f_sim - f_disc) / f_disc


def _fft_peak(y, fs, f_lo, f_hi):
    n_fft = 1 << (int(np.ceil(np.log2(len(y)))) + 2)
    w = np.hanning(len(y))
    mag = np.abs(np.fft.rfft(y * w, n_fft))
    f = np.fft.rfftfreq(n_fft, 1.0 / fs)
    m = (f >= f_lo) & (f <= f_hi)
    idx = np.flatnonzero(m)
    j = idx[int(np.argmax(mag[idx]))]
    # parabolic interpolation on the log magnitude
    a, b, c = (np.log(mag[j - 1] + 1e-30), np.log(mag[j] + 1e-30),
               np.log(mag[j + 1] + 1e-30))
    delta = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
    return float(f[j] + delta * (f[1] - f[0]))


def check_modes(fs=352800.0, n_modes=12):
    sp = undamped()
    st = BowedStringFD(sp, fs, BowParams(f_bow=0.0))
    st.pluck(0.233, 1e-4)
    n = int(fs * 0.5)
    y = np.empty(n)
    for i in range(n):
        y[i] = st.step(0.0, 0.0)[0]
    theory = modal_frequencies(sp, n_modes)
    meas = np.array([
        _fft_peak(y, fs, ft * 0.985, ft * 1.015) for ft in theory
    ])
    return np.arange(1, n_modes + 1), meas, theory


def check_mode_locking(fs=176400.0, n_harm=20):
    """Plucked vs bowed partial stretching, in cents."""
    inst = build_instrument("sarangi")
    sp = inst.main_strings[0]
    b_theory = sp.inharmonicity
    nn = np.arange(1, n_harm + 1, dtype=float)
    theory_cents = 1200.0 * np.log2(np.sqrt(1.0 + b_theory * nn ** 2))

    # --- plucked (free vibration) ---
    st = BowedStringFD(sp, fs, BowParams(f_bow=0.0))
    st.pluck(0.18, 2e-4)
    n = int(fs * 1.2)
    y = np.empty(n)
    for i in range(n):
        y[i] = st.step(0.0, 0.0)[0]
    f1_p = _fft_peak(y, fs, sp.f0 * 0.9, sp.f0 * 1.1)
    hf_p, ha_p = harmonic_amplitudes(y, fs, f1_p, n_harm)
    _, b_pluck = fit_inharmonicity(hf_p, ha_p, min_amp_db=-80)
    cents_p = np.where(hf_p > 0, 1200.0 * np.log2(
        np.where(hf_p > 0, hf_p, 1.0) / (nn * f1_p)), np.nan)

    # --- bowed (self-sustained) ---
    # The bow force is located here rather than read from the calibration
    # file, so that this script stands on its own and can run first.
    win = find_force_window(sp, inst.bow.beta, inst.bow.v_bow,
                            inst.bow.friction, width=inst.bow.width,
                            n_steps=12)
    bp = BowParams(beta=inst.bow.beta, v_bow=inst.bow.v_bow,
                   f_bow=win.f_centre, width=inst.bow.width,
                   friction=inst.bow.friction)
    st = BowedStringFD(sp, fs, bp)
    n = int(fs * 1.2)
    ges = BowGesture(attack=0.04, release=0.01)
    _, fe, ve = ges.envelopes(n, fs, bp)
    r = st.run(n, fe, ve)
    seg = r["f_bridge"][int(0.35 * n):]
    f1_b, _ = estimate_f0(seg, fs, sp.f0 * 0.7, sp.f0 * 1.4)
    hf_b, ha_b = harmonic_amplitudes(seg, fs, f1_b, n_harm)
    _, b_bow = fit_inharmonicity(hf_b, ha_b, min_amp_db=-80)
    cents_b = np.where(hf_b > 0, 1200.0 * np.log2(
        np.where(hf_b > 0, hf_b, 1.0) / (nn * f1_b)), np.nan)

    return {
        "n": nn, "theory_cents": theory_cents,
        "pluck_cents": cents_p, "bow_cents": cents_b,
        "b_theory": b_theory, "b_pluck": b_pluck, "b_bow": b_bow,
        "f1_pluck": f1_p, "f1_bow": f1_b, "f0_ideal": sp.f0,
    }


def main() -> None:
    print("(a) energy conservation ...")
    te, e = check_energy()
    drift = float((e.max() - e.min()) / e.mean())
    print(f"    relative energy drift = {drift:.3e}")

    print("(b) grid convergence ...")
    ns, errs, f_th = check_convergence()
    order = float(np.polyfit(np.log(ns), np.log(errs), 1)[0])
    local = np.log(errs[1:] / errs[:-1]) / np.log(ns[1:] / ns[:-1])
    for i, (n_, er) in enumerate(zip(ns, errs)):
        loc = f"   local order {local[i-1]:+.2f}" if i else ""
        print(f"    N = {n_:5d}   relative error = {er:.3e}{loc}")
    print(f"    overall fitted order   = {order:+.2f}")
    print(f"    asymptotic (finest pair) = {local[-1]:+.2f}  (theory -2)")

    f_sim, f_disc, rel_sd = check_scheme_matches_theory()
    print(f"    simulated f1 = {f_sim:.6f} Hz vs scheme eigenvalue "
          f"{f_disc:.6f} Hz  (rel. {rel_sd:.2e})")

    print("(c) free stiff-string eigenfrequencies ...")
    mn, meas, theo = check_modes()
    rel = np.abs(meas - theo) / theo
    print(f"    max relative error over 12 modes = {rel.max():.3e}")

    print("(d) mode locking (plucked vs bowed) ...")
    ml = check_mode_locking()
    print(f"    B from EI/(T L^2)      = {ml['b_theory']:.3e}")
    print(f"    B fitted, plucked      = {ml['b_pluck']:.3e}")
    print(f"    B fitted, bowed        = {ml['b_bow']:.3e}")
    print(f"    partial 20 stretch: theory {ml['theory_cents'][-1]:7.1f} c, "
          f"plucked {ml['pluck_cents'][-1]:7.1f} c, "
          f"bowed {ml['bow_cents'][-1]:7.1f} c")

    fig = plot_validation({
        "energy_t": te, "energy": e,
        "conv_n": ns, "conv_err": errs,
        "conv_order_asymptotic": float(local[-1]),
        "mode_n": mn, "mode_meas": meas, "mode_theory": theo,
        "inh_n": ml["n"], "inh_theory_cents": ml["theory_cents"],
        "inh_pluck_cents": ml["pluck_cents"],
        "inh_bow_cents": ml["bow_cents"],
    }, os.path.join(_bootstrap.FIG, "fig01_validation.png"))

    summary = {
        "energy_drift_relative": drift,
        "convergence_order_overall": order,
        "convergence_order_asymptotic": float(local[-1]),
        "convergence_N": ns.tolist(),
        "convergence_error": errs.tolist(),
        "sim_vs_scheme_eigenvalue_rel": float(rel_sd),
        "mode_max_relative_error": float(rel.max()),
        "B_theory": float(ml["b_theory"]),
        "B_fit_plucked": float(ml["b_pluck"]),
        "B_fit_bowed": float(ml["b_bow"]),
        "f1_plucked_Hz": float(ml["f1_pluck"]),
        "f1_bowed_Hz": float(ml["f1_bow"]),
        "f0_ideal_Hz": float(ml["f0_ideal"]),
    }
    with open(os.path.join(_bootstrap.DAT, "validation.json"), "w",
              encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)

    with open(os.path.join(_bootstrap.DAT, "validation_partials.csv"), "w",
              newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["partial_n", "theory_cents", "plucked_cents",
                     "bowed_cents"])
        for i in range(len(ml["n"])):
            wr.writerow([int(ml["n"][i]),
                         f"{ml['theory_cents'][i]:.3f}",
                         f"{ml['pluck_cents'][i]:.3f}",
                         f"{ml['bow_cents'][i]:.3f}"])

    print(f"\nwrote {fig}")
    print(f"wrote {os.path.join(_bootstrap.DAT, 'validation.json')}")


if __name__ == "__main__":
    main()
