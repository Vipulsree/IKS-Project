"""
plots.py -- figure generation.

House style
-----------
One surface colour, recessive axes, thin marks, and a fixed categorical hue
order that is never cycled.  Where seven instruments must be compared, the
figure uses small multiples or sorted single-hue bars with direct labels
rather than seven overlaid colours, so identity never rests on colour alone.
Sequential data (spectrograms) uses a single hue ramp, light to dark.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from scipy import signal as sig

__all__ = [
    "use_style",
    "SERIES",
    "REGIME_COLORS",
    "REGIME_MARKERS",
    "plot_validation",
    "plot_bow_windows",
    "plot_helmholtz",
    "plot_schelleng",
    "plot_body_resonances",
    "plot_membrane_modes",
    "plot_spectra",
    "plot_spectrograms",
    "plot_tarab",
    "plot_gamaka",
    "plot_comparison",
    "plot_sruti",
    "plot_stiffness",
    "plot_model_structure",
]

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
INK3 = "#8a8880"
GRID = "#e4e3dd"

# fixed categorical order -- assigned in order, never cycled
SERIES = [
    "#2a78d6",  # blue
    "#eb6834",  # orange
    "#1baf7a",  # aqua
    "#eda100",  # yellow
    "#e87ba4",  # magenta
    "#008300",  # green
    "#4a3aa7",  # violet
    "#e34948",  # red
]

# regimes of vibration -- a categorical state, so fixed hues plus a marker
REGIME_COLORS = {
    "helmholtz": "#2a78d6",
    "higher_mode": "#eda100",
    "raucous": "#e34948",
    "surface_sound": "#1baf7a",
    "silent": "#d8d7d0",
}
# Secondary (non-colour) encoding for the regime map.  The four regime hues
# sit at CVD Delta E 6.9 on the all-pairs test, which the validator allows
# only when a second channel carries the same information, so each regime
# also gets its own marker shape.  This keeps the Schelleng diagrams readable
# in greyscale and in print.
REGIME_MARKERS = {
    "helmholtz": "s",
    "higher_mode": "^",
    "raucous": "X",
    "surface_sound": "o",
    "silent": ".",
}
REGIME_LABELS = {
    "helmholtz": "Helmholtz (1 slip/period)",
    "higher_mode": "higher mode (multiple slipping)",
    "raucous": "raucous / aperiodic",
    "surface_sound": "surface sound (force too low)",
    "silent": "no oscillation",
}

BLUE_RAMP = LinearSegmentedColormap.from_list(
    "ramp_blue",
    ["#fcfcfb", "#d6e5f7", "#9dc2ee", "#5b9ae2", "#2a78d6", "#1b4e8c", "#0d2746"],
)


def use_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "axes.edgecolor": INK3,
        "axes.linewidth": 0.8,
        "axes.labelcolor": INK2,
        "axes.titlecolor": INK,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 9,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.7,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.frameon": False,
        "legend.fontsize": 8,
        "lines.linewidth": 1.6,
        "font.size": 9,
        "figure.dpi": 130,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
    })


def _despine(ax) -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def _save(fig, path: str) -> str:
    fig.savefig(path)
    plt.close(fig)
    return path


# --------------------------------------------------------------------------
# 1 -- solver validation
# --------------------------------------------------------------------------
def plot_validation(data: Dict[str, object], path: str) -> str:
    use_style()
    fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.2))

    # (a) energy conservation
    a = ax[0, 0]
    t = np.asarray(data["energy_t"])
    e = np.asarray(data["energy"])
    rel = (e - e[0]) / e[0]
    a.plot(t * 1e3, rel, color=SERIES[0])
    a.set_xlabel("time (ms)")
    a.set_ylabel("relative energy drift  (H - H$_0$)/H$_0$")
    a.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
    a.set_title("(a) Discrete energy is conserved\n"
                f"peak drift {np.max(np.abs(rel)):.1e} "
                "-- machine precision")
    _despine(a)

    # (b) grid convergence of the fundamental
    b = ax[0, 1]
    n = np.asarray(data["conv_n"], dtype=float)
    err = np.asarray(data["conv_err"], dtype=float)
    b.loglog(n, err, "o-", color=SERIES[0], markersize=5)
    ref = err[0] * (n / n[0]) ** -2.0
    b.loglog(n, ref, "--", color=INK3, linewidth=1.2,
             label="second order, $\\propto N^{-2}$")
    b.set_xlabel("grid points $N$")
    b.set_ylabel("relative error in $f_1$")
    order = data.get("conv_order_asymptotic")
    sub = f"\nfinest-pair order {order:.2f}" if order else ""
    b.set_title("(b) Convergence tends to second order" + sub)
    b.legend(loc="lower left")
    _despine(b)

    # (c) free-vibration modes vs stiff-string theory
    c = ax[1, 0]
    nn = np.asarray(data["mode_n"])
    meas = np.asarray(data["mode_meas"])
    theo = np.asarray(data["mode_theory"])
    c.plot(nn, theo, "-", color=INK3, linewidth=1.3, label="theory  $f_n$")
    c.plot(nn, meas, "o", color=SERIES[0], markersize=4.5,
           label="simulated (plucked)")
    c.set_xlabel("partial number $n$")
    c.set_ylabel("frequency (Hz)")
    c.set_title("(c) Free stiff-string eigenfrequencies")
    c.legend(loc="upper left")
    err_c = np.max(np.abs(meas - theo) / theo) * 100
    c.text(0.04, 0.62, f"max error {err_c:.2f} %",
           transform=c.transAxes, fontsize=8, color=INK2)
    _despine(c)

    # (d) mode locking: plucked vs bowed inharmonicity
    d = ax[1, 1]
    nn2 = np.asarray(data["inh_n"])
    d.plot(nn2, np.asarray(data["inh_theory_cents"]), "-", color=INK3,
           linewidth=1.4, label="stiff-string theory, $B$ from $EI/TL^2$")
    d.plot(nn2, np.asarray(data["inh_pluck_cents"]), "o", color=SERIES[1],
           markersize=4.5, label="plucked (free vibration)")
    d.plot(nn2, np.asarray(data["inh_bow_cents"]), "s", color=SERIES[0],
           markersize=4.5, label="bowed (self-sustained)")
    d.axhline(0.0, color=INK3, linewidth=0.8, linestyle=":")
    d.set_xlabel("partial number $n$")
    d.set_ylabel("deviation from $n f_1$ (cents)")
    d.set_title("(d) The bow mode-locks the partials")
    d.legend(loc="upper left")
    _despine(d)

    fig.suptitle("Validation of the finite-difference bowed-string solver",
                 fontsize=12, color=INK, y=0.995)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 2 -- bow force windows
# --------------------------------------------------------------------------
def plot_bow_windows(results, insts, path: str) -> str:
    use_style()
    rows: List[tuple] = []
    for key, inst in insts.items():
        for sp in inst.main_strings:
            w = results[key][sp.name]
            rows.append((key, sp.name, sp.impedance, w.f_min, w.f_max,
                         w.f_centre, w.f_schelleng_max, w.beta,
                         w.beta_nominal))
    rows.sort(key=lambda r: r[2])

    fig, (a, b) = plt.subplots(
        1, 2, figsize=(12.0, 0.33 * len(rows) + 2.2),
        gridspec_kw={"width_ratios": [1.35, 1]},
    )

    y = np.arange(len(rows))
    labels = []
    for r in rows:
        moved = abs(r[7] - r[8]) > 1e-9
        labels.append(f"{r[0]}  -  {r[1]}"
                      + (f"  (bow moved to {r[7]:.2f})" if moved else ""))
    for i, (_, _, z, flo, fhi, fc, fref, _b, _bn) in enumerate(rows):
        if flo == flo:      # not NaN
            a.plot([flo, fhi], [i, i], color=SERIES[0], linewidth=5,
                   solid_capstyle="round", alpha=0.35,
                   zorder=2)
            a.plot([fc], [i], "o", color=SERIES[0], markersize=6, zorder=3)
        a.plot([fref], [i], "|", color=SERIES[1], markersize=11,
               markeredgewidth=2, zorder=3)
    a.set_yticks(y)
    a.set_yticklabels(labels, fontsize=7.5)
    a.set_xscale("log")
    a.set_xlabel("bow force $F_B$ (N)")
    a.set_title("(a) Measured Helmholtz band per string")
    a.legend(handles=[
        Line2D([], [], color=SERIES[0], linewidth=5, alpha=0.35,
               label="playable band (Helmholtz)"),
        Line2D([], [], color=SERIES[0], marker="o", linestyle="none",
               label="bow force used for synthesis"),
        Line2D([], [], color=SERIES[1], marker="|", linestyle="none",
               markeredgewidth=2, label="Schelleng bound $2Zv/\\beta$"),
    ], loc="upper left", bbox_to_anchor=(0.0, -0.06), ncol=3)
    a.invert_yaxis()
    _despine(a)

    # (b) the theoretical prediction F_min/F_max ~ Z/(beta R), tested
    # directly on the *measured* lower bound rather than on the chosen force
    z = np.array([r[2] for r in rows])
    beta = np.array([r[7] for r in rows])
    flo = np.array([r[3] for r in rows])
    fref = np.array([r[6] for r in rows])
    xx = z / beta
    yy = flo / fref
    ok = np.isfinite(yy) & (yy > 0)
    b.loglog(xx[ok], yy[ok], "o", color=SERIES[0], markersize=6)
    if ok.sum() >= 3:
        p = np.polyfit(np.log(xx[ok]), np.log(yy[ok]), 1)
        xs = np.geomspace(xx[ok].min(), xx[ok].max(), 50)
        b.loglog(xs, np.exp(p[1]) * xs ** p[0], "-", color=SERIES[0],
                 linewidth=1.4,
                 label=f"measured: slope {p[0]:.2f}")
        b.loglog(xs, np.exp(p[1]) * xs.mean() ** (p[0] - 1.0) * xs, "--",
                 color=INK2, linewidth=1.3,
                 label="Schelleng: slope 1")
        b.legend(loc="upper left")
    from matplotlib.ticker import NullFormatter
    b.xaxis.set_minor_formatter(NullFormatter())
    b.set_xlabel("$Z/\\beta$   (kg/s)")
    b.set_ylabel("$F_{min}^{meas}/(2Zv/\\beta)$")
    b.set_title("(b) Testing $F_{min}/F_{max}\\propto Z/(\\beta R)$")
    _despine(b)

    fig.suptitle("Bow-force calibration: the playable window is measured, "
                 "not assumed", fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 3 -- Helmholtz motion
# --------------------------------------------------------------------------
def plot_helmholtz(d: Dict[str, object], path: str) -> str:
    use_style()
    fig = plt.figure(figsize=(11.2, 9.6))
    gs = fig.add_gridspec(3, 2, hspace=0.42, wspace=0.26,
                          height_ratios=[1.0, 1.0, 1.15])

    f0 = float(d["f0"])
    beta = float(d["beta"])
    v_bow = float(d["v_bow"])
    t = np.asarray(d["t"]) * 1e3
    vp = np.asarray(d["v_point"])
    vr = np.asarray(d["v_rel"])
    fr = np.asarray(d["f_fric"])
    slip = vr < -0.5 * v_bow

    # (a) bow-point velocity, the two-level Helmholtz square wave
    a = fig.add_subplot(gs[0, 0])
    a.fill_between(t, vp.min() * 1.1, vp.max() * 1.15, where=slip,
                   color=SERIES[1], alpha=0.16, linewidth=0, label="slip")
    a.plot(t, vp, color=SERIES[0], linewidth=1.4)
    a.axhline(v_bow, color=INK3, linestyle="--", linewidth=1.0)
    a.axhline(-v_bow * (1 - beta) / beta, color=INK3, linestyle=":",
              linewidth=1.0)
    a.text(t[-1], v_bow, "$v_{bow}$ (stick) ", fontsize=8, color=INK2,
           va="bottom", ha="right")
    a.text(t[-1], -v_bow * (1 - beta) / beta,
           "$-v_{bow}(1-\\beta)/\\beta$ (ideal slip) ", fontsize=8,
           color=INK2, va="top", ha="right")
    a.set_xlabel("time (ms)")
    a.set_ylabel("bow-point velocity (m/s)")
    a.set_title("(a) Helmholtz motion at the bow")
    a.legend(loc="center right")
    _despine(a)

    # (b) relative velocity -- its own axis, never shared with the force
    b = fig.add_subplot(gs[0, 1])
    b.fill_between(t, vr.min() * 1.1, max(vr.max() * 1.1, 0.05), where=slip,
                   color=SERIES[1], alpha=0.16, linewidth=0)
    b.plot(t, vr, color=SERIES[0], linewidth=1.3)
    b.axhline(0.0, color=INK3, linewidth=0.8, linestyle=":")
    b.set_xlabel("time (ms)")
    b.set_ylabel("relative velocity $v_{rel}$ (m/s)")
    b.set_title("(b) One slip per period")
    _despine(b)

    # (c) friction force -- separate panel, same time axis
    c = fig.add_subplot(gs[1, 0])
    c.fill_between(t, fr.min() * 1.1, max(fr.max() * 1.1, 1e-3), where=slip,
                   color=SERIES[1], alpha=0.16, linewidth=0)
    c.plot(t, fr, color=SERIES[1], linewidth=1.1)
    c.axhline(0.0, color=INK3, linewidth=0.8, linestyle=":")
    c.set_xlabel("time (ms)")
    c.set_ylabel("friction force on string (N)")
    c.set_title("(c) Frictional driving force")
    c.text(0.03, 0.06,
           "ripple during stick: the string vibrates against a\n"
           "steep but finite friction slope, so the regularised\n"
           "model never sticks perfectly",
           transform=c.transAxes, fontsize=7.6, color=INK2)
    _despine(c)

    # (d) the path taken across the friction characteristic
    e = fig.add_subplot(gs[1, 1])
    vv = np.asarray(d["phi_v"])
    pp = np.asarray(d["phi_f"])
    e.plot(vv, pp, "-", color=INK3, linewidth=1.3,
           label="characteristic $F_B\\,\\phi(v)$")
    e.plot(vr, fr, ".", color=SERIES[0], markersize=1.8, alpha=0.55,
           label="trajectory")
    e.axvline(0, color=INK3, linewidth=0.7, linestyle=":")
    e.set_xlabel("relative velocity $v_{rel}$ (m/s)")
    e.set_ylabel("friction force (N)")
    e.set_title("(d) Operating path on the friction curve")
    e.legend(loc="lower right")
    e.text(0.03, 0.08,
           "the regularised curve is single-valued, so the\n"
           "path lies on it; the cycle is traversed in time,\n"
           "not as an enclosed area",
           transform=e.transAxes, fontsize=7.6, color=INK2)
    _despine(e)

    # (e) the travelling corner and the Helmholtz envelope
    g = fig.add_subplot(gs[2, :])
    x = np.asarray(d["x"]) * 1e3
    snaps = np.asarray(d["snapshots"]) * 1e3
    k = max(len(snaps) // 7, 1)
    sel = list(range(0, len(snaps), k))[:7]
    for i, idx in enumerate(sel):
        shade = 0.22 + 0.70 * i / max(len(sel) - 1, 1)
        g.plot(x, snaps[idx], color=BLUE_RAMP(shade), linewidth=1.2)
    g.plot(x, snaps.max(axis=0), color=SERIES[1], linewidth=1.8)
    g.plot(x, snaps.min(axis=0), color=SERIES[1], linewidth=1.8)
    g.axvline(beta * x[-1], color=INK2, linestyle="--", linewidth=1.1)
    g.text(beta * x[-1], g.get_ylim()[1], " bow", color=INK2, fontsize=8,
           va="top")
    g.set_xlabel("position along string (mm)")
    g.set_ylabel("displacement (mm)")
    g.set_title("(e) The Helmholtz corner circulating once per period")
    g.legend(handles=[
        Line2D([], [], color=BLUE_RAMP(0.6),
               label="string shape, light to dark = advancing time"),
        Line2D([], [], color=SERIES[1], linewidth=1.8,
               label="envelope over one period (the Helmholtz lens)"),
    ], loc="lower right")
    _despine(g)

    fig.suptitle(
        f"{d.get('title', 'Bowed string')}:  $f_0$ = {f0:.1f} Hz, "
        f"$\\beta$ = {beta:.3f}, $v_{{bow}}$ = {v_bow:.2f} m/s",
        fontsize=12, color=INK, y=0.995)
    return _save(fig, path)


# --------------------------------------------------------------------------
# 4 -- Schelleng diagram
# --------------------------------------------------------------------------
def plot_schelleng(panels: Sequence[Dict[str, object]], path: str) -> str:
    use_style()
    n = len(panels)
    fig, axes = plt.subplots(1, n, figsize=(5.6 * n, 5.3), squeeze=False)
    for k, (ax, p) in enumerate(zip(axes[0], panels)):
        betas = np.asarray(p["betas"])
        forces = np.asarray(p["forces"])
        reg = np.asarray(p["regimes"])          # shape (n_force, n_beta)
        for j, bq in enumerate(betas):
            for i, fq in enumerate(forces):
                lab = str(reg[i, j])
                ax.plot([bq], [fq], REGIME_MARKERS.get(lab, "."),
                        color=REGIME_COLORS.get(lab, "#ccc"),
                        markersize=8.5, markeredgecolor=SURFACE,
                        markeredgewidth=0.7)
        # Measured boundaries of the Helmholtz region and their fitted
        # power laws, compared against Schelleng's predicted exponents.
        bb = np.geomspace(betas.min(), betas.max(), 60)
        fit_max = p.get("fit_max")
        fit_min = p.get("fit_min")
        if fit_max:
            a_, e_ = fit_max
            ax.plot(bb, a_ * bb ** e_, "-", color=INK2, linewidth=1.6,
                    label=("upper edge: fitted $\\beta^{%.2f}$, "
                           "Schelleng $-1$" % e_))
        if fit_min:
            a_, e_ = fit_min
            ax.plot(bb, a_ * bb ** e_, "--", color=INK2, linewidth=1.6,
                    label=("lower edge: fitted $\\beta^{%.2f}$, "
                           "Schelleng $-2$" % e_))
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("relative bow position  $\\beta = x_B/L$")
        if k == 0:
            ax.set_ylabel("bow force  $F_B$  (N)")
        ax.set_title(str(p["title"]))
        ax.set_xlim(betas.min() / 1.25, betas.max() * 1.25)
        ax.set_ylim(forces.min() / 1.6, forces.max() * 1.6)
        _despine(ax)
        handles = [
            Line2D([], [], marker=REGIME_MARKERS[r], linestyle="none",
                   color=REGIME_COLORS[r], label=REGIME_LABELS[r])
            for r in ("helmholtz", "higher_mode", "raucous", "surface_sound")
            if (reg == r).any()
        ]
        handles += [h for h in ax.get_legend_handles_labels()[0]]
        ax.legend(handles=handles, loc="upper left",
                  bbox_to_anchor=(0.0, -0.13), ncol=2, fontsize=7.8)

    fig.suptitle("Schelleng diagrams: the playable region of the bow "
                 "force - bow position plane", fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 5 -- body resonances (small multiples)
# --------------------------------------------------------------------------
def plot_body_resonances(panels: Sequence[Dict[str, object]], path: str) -> str:
    use_style()
    n = len(panels)
    ncol = 2
    nrow = int(math.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(11.0, 2.05 * nrow),
                             squeeze=False, sharex=True)
    for i, p in enumerate(panels):
        ax = axes[i // ncol][i % ncol]
        f = np.asarray(p["f"])
        mag = np.asarray(p["mag"])
        ax.semilogx(f, mag - mag.max(), color=SERIES[0], linewidth=1.0)
        if p.get("f_helmholtz"):
            ax.axvline(p["f_helmholtz"], color=SERIES[1], linestyle="--",
                       linewidth=1.1)
            ax.text(p["f_helmholtz"], 2, " $f_H$", color=SERIES[1],
                    fontsize=7.5, va="top")
        if p.get("f_membrane"):
            ax.axvline(p["f_membrane"], color=SERIES[2], linestyle=":",
                       linewidth=1.2)
            ax.text(p["f_membrane"], -9, " $f_{01}$", color=SERIES[2],
                    fontsize=7.5)
        ax.set_ylim(-48, 6)
        ax.set_xlim(80, 8000)
        ax.set_title(f"{p['name']}  ({p['n_modes']} modes)", fontsize=9.5)
        if i // ncol == nrow - 1:
            ax.set_xlabel("frequency (Hz)")
        if i % ncol == 0:
            ax.set_ylabel("dB")
        _despine(ax)
    for j in range(n, nrow * ncol):
        axes[j // ncol][j % ncol].axis("off")
    # With sharex the x labels are drawn only on the bottom row, but when the
    # panel count is odd the right-hand column ends one row early and would
    # be left with no frequency axis at all.  Re-enable ticks on the last
    # live panel of every column.
    for col in range(ncol):
        last = max((i for i in range(n) if i % ncol == col), default=None)
        if last is not None:
            ax = axes[last // ncol][col]
            ax.tick_params(labelbottom=True)
            ax.set_xlabel("frequency (Hz)")
    fig.suptitle("Body transfer functions: dense, heavily damped membrane "
                 "spectra against the sparse violin corpus",
                 fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 6 -- membrane mode structure
# --------------------------------------------------------------------------
def plot_membrane_modes(d: Dict[str, object], path: str) -> str:
    use_style()
    fig, ax = plt.subplots(1, 3, figsize=(13.0, 4.1))

    # (a) mode map in (m, n)
    a = ax[0]
    mm = np.asarray(d["m"])
    nn = np.asarray(d["n"])
    ff = np.asarray(d["f"])
    s = a.scatter(mm, nn, c=ff, s=34, cmap=BLUE_RAMP, edgecolor=SURFACE,
                  linewidth=0.5)
    cb = fig.colorbar(s, ax=a)
    cb.set_label("frequency (Hz)", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    a.set_xlabel("circumferential order $m$")
    a.set_ylabel("radial order $n$")
    a.set_title("(a) Skin modes $f_{mn}=c\\,j_{mn}/2\\pi a$")
    _despine(a)

    # (b) ratios to the fundamental, against Bessel-zero theory
    b = ax[1]
    r_meas = np.asarray(d["ratios_meas"])
    r_theo = np.asarray(d["ratios_theory"])
    lbl = list(d["ratio_labels"])
    xx = np.arange(len(r_meas))
    b.plot(xx, r_theo, "_", color=INK2, markersize=18, markeredgewidth=2,
           label="Bessel-zero theory $j_{mn}/j_{01}$")
    b.plot(xx, r_meas, "o", color=SERIES[0], markersize=6,
           label="model bank")
    b.set_xticks(xx)
    b.set_xticklabels(lbl, fontsize=7.5, rotation=45, ha="right")
    b.set_ylabel("$f_{mn}/f_{01}$")
    b.set_title("(b) Membrane overtone ratios are inharmonic")
    b.legend(loc="upper left")
    _despine(b)

    # (c) mode count against the Weyl estimate
    c = ax[2]
    fg = np.asarray(d["count_f"])
    cm = np.asarray(d["count_meas"])
    cw = np.asarray(d["count_weyl"])
    c.plot(fg, cm, color=SERIES[0], label="counted modes $N(f)$")
    c.plot(fg, cw, "--", color=INK2,
           label="Weyl estimate $(\\pi a f/c)^2$")
    c.set_xlabel("frequency (Hz)")
    c.set_ylabel("number of modes below $f$")
    c.set_title("(c) Quadratic mode growth of a 2-D resonator")
    c.legend(loc="upper left")
    _despine(c)

    fig.suptitle(f"Stretched-skin belly of the {d['name']}: "
                 f"a = {float(d['radius'])*1e3:.0f} mm, "
                 f"c = {float(d['c']):.1f} m/s, "
                 f"$f_{{01}}$ = {float(d['f01']):.0f} Hz",
                 fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 7 -- radiated spectra (small multiples)
# --------------------------------------------------------------------------
def plot_spectra(panels: Sequence[Dict[str, object]], path: str) -> str:
    use_style()
    n = len(panels)
    ncol = 2
    nrow = int(math.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(11.0, 2.05 * nrow),
                             squeeze=False, sharex=True)
    for i, p in enumerate(panels):
        ax = axes[i // ncol][i % ncol]
        f = np.asarray(p["f"])
        db = np.asarray(p["db"])
        ax.semilogx(f, db, color=SERIES[0], linewidth=0.75)
        hf = np.asarray(p.get("harm_f", []))
        ha = np.asarray(p.get("harm_db", []))
        if hf.size:
            ax.plot(hf, ha, "o", color=SERIES[1], markersize=2.6)
        if p.get("slope") is not None and p.get("f0"):
            f0 = float(p["f0"])
            sl = float(p["slope"])
            ff = np.array([f0, min(f0 * 24, 9000)])
            ax.plot(ff, ha[0] + sl * np.log2(ff / f0) if ha.size
                    else sl * np.log2(ff / f0),
                    "--", color=INK2, linewidth=1.1)
            ax.text(0.97, 0.9, f"{sl:.1f} dB/oct", transform=ax.transAxes,
                    ha="right", fontsize=7.5, color=INK2)
        ax.set_ylim(-78, 6)
        ax.set_xlim(70, 10000)
        ax.set_title(f"{p['name']}   $f_0$={float(p['f0']):.1f} Hz",
                     fontsize=9.5)
        if i // ncol == nrow - 1:
            ax.set_xlabel("frequency (Hz)")
        if i % ncol == 0:
            ax.set_ylabel("dB")
        _despine(ax)
    for j in range(n, nrow * ncol):
        axes[j // ncol][j % ncol].axis("off")
    for col in range(ncol):
        last = max((i for i in range(n) if i % ncol == col), default=None)
        if last is not None:
            ax = axes[last // ncol][col]
            ax.tick_params(labelbottom=True)
            ax.set_xlabel("frequency (Hz)")
    fig.suptitle("Radiated spectra of the modelled instruments "
                 "(steady bowed state)", fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 8 -- spectrograms (small multiples)
# --------------------------------------------------------------------------
def plot_spectrograms(panels: Sequence[Dict[str, object]], path: str) -> str:
    use_style()
    n = len(panels)
    ncol = 2
    nrow = int(math.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(11.0, 2.3 * nrow),
                             squeeze=False)
    for i, p in enumerate(panels):
        ax = axes[i // ncol][i % ncol]
        x = np.asarray(p["audio"])
        fs = float(p["fs"])
        f, t, S = sig.spectrogram(x, fs, nperseg=2048, noverlap=1536,
                                  window="hann")
        db = 10 * np.log10(S + 1e-16)
        db -= db.max()
        ax.pcolormesh(t, f, np.clip(db, -75, 0), cmap=BLUE_RAMP,
                      vmin=-75, vmax=0, shading="nearest", rasterized=True)
        ax.set_ylim(0, 5000)
        ax.set_title(p["name"], fontsize=9.5)
        if i // ncol == nrow - 1:
            ax.set_xlabel("time (s)")
        if i % ncol == 0:
            ax.set_ylabel("Hz")
        ax.grid(False)
    for j in range(n, nrow * ncol):
        axes[j // ncol][j % ncol].axis("off")
    fig.suptitle("Spectrograms: attack, steady state and decay "
                 "(dark = high level)", fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 9 -- effect of the sympathetic strings
# --------------------------------------------------------------------------
def plot_tarab(d: Dict[str, object], path: str) -> str:
    use_style()
    fig, ax = plt.subplots(1, 3, figsize=(13.2, 4.2))

    a = ax[0]
    a.semilogx(np.asarray(d["f"]), np.asarray(d["db_off"]), color=INK3,
               linewidth=0.8, label="tarab strings damped")
    a.semilogx(np.asarray(d["f"]), np.asarray(d["db_on"]), color=SERIES[0],
               linewidth=0.8, label="tarab strings free")
    a.set_xlim(80, 9000)
    a.set_ylim(-80, 6)
    a.set_xlabel("frequency (Hz)")
    a.set_ylabel("dB")
    a.set_title("(a) Radiated spectrum")
    a.legend(loc="lower left")
    _despine(a)

    b = ax[1]
    tt = np.asarray(d["t"])
    b.plot(tt, np.asarray(d["env_off"]), color=INK3, linewidth=1.3,
           label="damped")
    b.plot(tt, np.asarray(d["env_on"]), color=SERIES[0], linewidth=1.3,
           label="free")
    b.axvline(float(d["bow_off"]), color=SERIES[1], linestyle="--",
              linewidth=1.1)
    b.text(float(d["bow_off"]), 2, " bow lifted", color=SERIES[1],
           fontsize=8, va="top")
    b.set_xlabel("time (s)")
    b.set_ylabel("level (dB re peak)")
    b.set_ylim(-70, 6)
    b.set_title("(b) Decay: the tarab halo")
    b.legend(loc="upper right")
    _despine(b)

    c = ax[2]
    names = list(d["tarab_names"])
    vals = np.asarray(d["tarab_gain_db"])
    order = np.argsort(vals)
    c.barh(np.arange(len(vals)), vals[order], color=SERIES[0], height=0.68)
    c.set_yticks(np.arange(len(vals)))
    c.set_yticklabels([names[i] for i in order], fontsize=7.5)
    c.set_xlabel("level gain with tarab free (dB)")
    c.set_title("(c) Where the halo sits")
    c.grid(axis="y", visible=False)
    _despine(c)

    fig.suptitle(f"Sympathetic (tarab) strings of the {d['name']}",
                 fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 10 -- gamaka / meend
# --------------------------------------------------------------------------
def plot_gamaka(d: Dict[str, object], path: str) -> str:
    use_style()
    fig, ax = plt.subplots(2, 1, figsize=(10.4, 6.6), sharex=True,
                           gridspec_kw={"height_ratios": [1.5, 1]})
    x = np.asarray(d["audio"])
    fs = float(d["fs"])
    f, t, S = sig.spectrogram(x, fs, nperseg=4096, noverlap=3584,
                              window="hann")
    db = 10 * np.log10(S + 1e-16)
    db -= db.max()
    ax[0].pcolormesh(t, f, np.clip(db, -70, 0), cmap=BLUE_RAMP, vmin=-70,
                     vmax=0, shading="nearest", rasterized=True)
    ax[0].set_ylim(0, 2600)
    ax[0].set_ylabel("frequency (Hz)")
    ax[0].set_title("(a) Spectrogram of the glide")
    ax[0].grid(False)

    ti = np.asarray(d["t_inst"])
    ax[1].plot(ti, np.asarray(d["f_inst"]), color=SERIES[0], linewidth=1.8,
               label="commanded $f_0(t)$")
    if "f_meas_t" in d:
        ax[1].plot(np.asarray(d["f_meas_t"]), np.asarray(d["f_meas"]), "o",
                   color=SERIES[1], markersize=3.4, label="measured $f_0$")
    for r, name in zip(d["svara_hz"], d["svara_names"]):
        ax[1].axhline(r, color=GRID, linewidth=0.9, zorder=0)
        ax[1].text(ti[-1], r, f" {name}", fontsize=7.5, color=INK2,
                   va="center")
    ax[1].set_xlabel("time (s)")
    ax[1].set_ylabel("$f_0$ (Hz)")
    ax[1].set_title("(b) Pitch trajectory against the raga svaras")
    ax[1].legend(loc="upper left")
    _despine(ax[1])

    fig.suptitle(f"Meend (portamento) on the {d['name']}: "
                 f"{d['phrase']}", fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 11 -- comparative descriptors
# --------------------------------------------------------------------------
def plot_comparison(rows: Sequence[Dict[str, object]], path: str) -> str:
    use_style()
    fields = [
        ("centroid", "spectral centroid (Hz)", False),
        ("rolloff85", "85 % roll-off (Hz)", False),
        ("slope_db_oct", "spectral slope (dB/oct)", False),
        ("hnr_db", "harmonic-to-noise ratio (dB)", False),
        ("t60", "decay time $T_{60}$ (s)", False),
        ("normalised_centroid", "centroid / $f_0$", False),
    ]
    names = [str(r["name"]) for r in rows]
    fig, axes = plt.subplots(2, 3, figsize=(13.4, 6.4))
    for k, (key, label, _) in enumerate(fields):
        ax = axes[k // 3][k % 3]
        vals = np.array([float(r.get(key, np.nan)) for r in rows])
        ok = np.isfinite(vals)
        order = np.argsort(np.where(ok, vals, -np.inf))
        y = np.arange(ok.sum())
        sel = [i for i in order if ok[i]]
        ax.barh(y, vals[sel], color=SERIES[0], height=0.66)
        ax.set_yticks(y)
        ax.set_yticklabels([names[i] for i in sel], fontsize=7.8)
        for yy, i in zip(y, sel):
            ax.text(vals[i], yy, f" {vals[i]:.3g}", va="center",
                    fontsize=7.4, color=INK2)
        ax.set_xlabel(label)
        ax.grid(axis="y", visible=False)
        ax.margins(x=0.18)
        _despine(ax)
    fig.suptitle("Comparative timbre descriptors of the modelled "
                 "instruments", fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 12 -- the 22 srutis
# --------------------------------------------------------------------------
def plot_sruti(d: Dict[str, object], path: str) -> str:
    use_style()
    fig, ax = plt.subplots(1, 2, figsize=(12.6, 4.6),
                           gridspec_kw={"width_ratios": [1.5, 1]})
    a = ax[0]
    c = np.asarray(d["cents"])
    names = list(d["names"])
    steps = np.asarray(d["steps"])
    for i, (cc, nm) in enumerate(zip(c, names)):
        is_svara = bool(nm)
        col = SERIES[0] if is_svara else INK3
        a.plot([cc, cc], [0, 1.0 if is_svara else 0.62], color=col,
               linewidth=2.2 if is_svara else 1.1)
        if is_svara:
            a.text(cc, 1.04, nm, rotation=0, fontsize=8, ha="center",
                   color=INK)
    tet = np.asarray(d["tet_cents"])
    for tc in tet:
        a.plot([tc, tc], [-0.22, -0.04], color=SERIES[1], linewidth=1.6)
    a.text(-30, -0.13, "12-TET ", ha="right", fontsize=8, color=SERIES[1],
           va="center")
    a.set_ylim(-0.3, 1.2)
    a.set_xlim(-60, 1260)
    a.set_yticks([])
    a.set_xlabel("interval above Sa (cents)")
    a.set_title("(a) The 22 srutis, the 12 svara positions used, and 12-TET")
    a.grid(axis="y", visible=False)
    _despine(a)
    a.spines["left"].set_visible(False)

    b = ax[1]
    xx = np.arange(1, len(steps))
    b.bar(xx, steps[1:], color=SERIES[0], width=0.72)
    for lvl, lab in [(21.506, "pramana 81/80"),
                     (70.672, "nyuna 25/24"),
                     (90.225, "purna 256/243")]:
        b.axhline(lvl, color=INK2, linestyle="--", linewidth=1.0)
        n_occ = int(np.sum(np.isclose(steps[1:], lvl, atol=0.1)))
        b.text(len(steps) + 0.4, lvl, f"{lab}  ({n_occ}x)", fontsize=7.6,
               color=INK2, va="center",
               bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5))
    b.set_xlabel("sruti index")
    b.set_ylabel("step from previous sruti (cents)")
    b.set_title("(b) Only three step sizes occur")
    b.margins(x=0.02)
    b.set_xlim(0.2, len(steps) + 4.5)
    _despine(b)

    fig.suptitle("Tonal framework used to tune the instruments and their "
                 "tarab strings", fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 13 -- bending stiffness against bowability
# --------------------------------------------------------------------------
def plot_stiffness(d: Dict[str, object], path: str) -> str:
    """
    Width of the Helmholtz band against the inharmonicity coefficient B.

    One line per bowing point (four at most, each with its own marker shape
    as well as its own colour).  Vertical reference lines mark where the
    three real sarangi strings sit if their gut is treated as a solid rod.
    """
    use_style()
    fig, ax = plt.subplots(1, 2, figsize=(12.4, 4.7),
                           gridspec_kw={"width_ratios": [1.25, 1]})

    a = ax[0]
    b_vals = np.asarray(d["b_values"], dtype=float)
    markers = ["o", "s", "^", "D"]
    for k, (beta, widths) in enumerate(d["series"]):
        w = np.asarray(widths, dtype=float)
        a.plot(b_vals, w, marker=markers[k % 4], color=SERIES[k],
               markersize=6, linewidth=1.6,
               label="$\\beta$ = %.2f" % beta)
    for b_ref, lab in d.get("refs", []):
        a.axvline(b_ref, color=INK3, linestyle="--", linewidth=1.0)
        a.text(b_ref, a.get_ylim()[1], lab + " ", rotation=90, fontsize=7.6,
               color=INK2, va="top", ha="right")
    a.set_xscale("log")
    a.set_xlabel("inharmonicity coefficient  $B = \\pi^2 EI / TL^2$")
    a.set_ylabel("width of Helmholtz band  (octaves of bow force)")
    a.set_title("(a) Width of the Helmholtz range")
    a.legend(loc="upper left", bbox_to_anchor=(0.0, -0.17), ncol=4)
    _despine(a)

    # (b) the force scans themselves, as regime strips, for one bowing point
    c = ax[1]
    strips = d["strips"]                # list of (label, [regimes])
    forces_rel = np.asarray(d["forces_rel"], dtype=float)
    for row, (lab, regs) in enumerate(strips):
        for j, r in enumerate(regs):
            c.plot([forces_rel[j]], [row], REGIME_MARKERS.get(r, "."),
                   color=REGIME_COLORS.get(r, "#ccc"), markersize=7.5,
                   markeredgecolor=SURFACE, markeredgewidth=0.6)
    c.set_yticks(range(len(strips)))
    c.set_yticklabels([lab for lab, _ in strips], fontsize=7.8)
    c.set_xscale("log")
    c.set_xlabel("bow force  /  $(2Zv/\\beta)$")
    c.set_title("(b) Force scans at $\\beta$ = %.2f" % float(d["strip_beta"]))
    c.grid(axis="y", visible=False)
    present = {r for _, regs in strips for r in regs}
    c.legend(handles=[
        Line2D([], [], marker=REGIME_MARKERS[r], linestyle="none",
               color=REGIME_COLORS[r], label=REGIME_LABELS[r])
        for r in ("helmholtz", "higher_mode", "raucous", "surface_sound")
        if r in present
    ], loc="upper left", bbox_to_anchor=(0.0, -0.17), ncol=2, fontsize=7.6)
    _despine(c)

    fig.suptitle(str(d.get("title", "Bending stiffness and bowability")),
                 fontsize=12, color=INK)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------
# 0 -- structure of the model (a diagram, not data)
# --------------------------------------------------------------------------
def plot_model_structure(path: str) -> str:
    """Block diagram of the model: what drives what."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    use_style()
    fig, ax = plt.subplots(figsize=(11.0, 4.3))
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 44)
    ax.axis("off")

    def box(x, y, w, h, title, lines, accent=False):
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
            linewidth=1.8 if accent else 1.1,
            edgecolor=SERIES[0] if accent else INK3, facecolor="#ffffff"))
        ax.text(x + w / 2, y + h - 3.2, title, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color=INK)
        for i, ln in enumerate(lines):
            ax.text(x + w / 2, y + h - 7.4 - 3.6 * i, ln, ha="center",
                    va="center", fontsize=8.8, color=INK2)

    def arrow(x0, y0, x1, y1, label="", dx=0.0, dy=1.6, ha="center"):
        ax.add_patch(FancyArrowPatch(
            (x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=13,
            linewidth=1.3, color=INK2, shrinkA=0, shrinkB=0))
        if label:
            ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, label, ha=ha,
                    va="bottom", fontsize=8.4, color=INK2)

    box(1, 22.5, 17, 18.5, "Bow", ["speed", "force", "position"])
    box(27, 23, 24, 18, "Bowed string",
        ["stiff, damped string", "friction at the bow", "(nonlinear)"],
        accent=True)
    box(63, 23, 22, 18, "Body",
        ["skin membrane", "+ air cavity", "(wooden box: violin)"])
    box(63, 2, 22, 13, "Sympathetic strings",
        ["lightly damped,", "tuned to the raga"])
    box(95, 12, 14, 15, "Sound", ["radiated", "to the air"])

    arrow(18.8, 32, 26.2, 32)
    arrow(51.8, 32, 62.2, 32, "force on\nthe bridge")
    arrow(74, 22.2, 74, 15.8, "motion of\nthe belly", dx=1.2, dy=-2.4,
          ha="left")
    arrow(85.8, 30, 94.2, 22.5)
    arrow(85.8, 8.5, 94.2, 17)

    ax.text(1, 3.2,
            "Only the bowed string is nonlinear and has to be stepped "
            "forward in time;\nthe body and the sympathetic strings respond "
            "linearly to what it does.",
            ha="left", va="bottom", fontsize=8.6, color=INK2)
    return _save(fig, path)
