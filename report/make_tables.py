"""
make_tables.py -- write the appendix tables of the report straight from the
data files, so that no number in them is copied by hand.

    python report/make_tables.py

Reads   outputs/data/*.csv
Writes  report/sections/98_appendix_b.md
"""

from __future__ import annotations

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "outputs", "data")
OUT = os.path.join(HERE, "sections", "98_appendix_b.md")

NAMES = {
    "sarangi": "Sārangī", "dilruba": "Dilrubā", "esraj": "Esrāj",
    "sarinda": "Sārindā", "ravanahatha": "Rāvanahatthā",
    "chikara": "Chikārā", "carnatic_violin": "Violin",
}


def rows(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def table(header, body):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in body]
    return "\n".join(out)


def sci(x: float) -> str:
    """1.36e-03 -> 1.4 x 10^-3 in plain text."""
    mant, exp = f"{x:.1e}".split("e")
    sup = str(int(exp)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    nb = chr(160)                 # non-breaking, so the value stays on one line
    return f"{mant}{nb}×{nb}10{sup}"


def main() -> None:
    parts = ["## Appendix B. Data tables",
             "",
             "These tables are generated directly from the data files in "
             "`outputs/data/`.",
             ""]

    # B1 strings
    body = []
    for r in rows("instrument_strings.csv"):
        body.append([
            NAMES.get(r["instrument"], r["instrument"]), r["string"],
            r["material"], f"{float(r['f0_Hz']):.1f}",
            f"{float(r['length_mm']):.0f}", f"{float(r['diameter_mm']):.2f}",
            f"{float(r['tension_N']):.1f}", f"{float(r['stress_MPa']):.0f}",
            f"{float(r['impedance_kg_per_s']):.3f}",
            sci(float(r["inharmonicity_B"])),
        ])
    parts += ["### B.1 The strings", "",
              table(["Instrument", "String", "Material", "Pitch (Hz)",
                     "Length (mm)", "Diameter (mm)", "Tension (N)",
                     "Stress (MPa)", "*Z* (kg/s)", "*B*"], body), ""]

    # B2 bodies
    body = []
    for r in rows("instrument_bodies.csv"):
        body.append([
            NAMES.get(r["instrument"], r["instrument"]), r["body_family"],
            r["radius_mm"], r["f01_Hz"], r["cavity_volume_litre"],
            r["hole_area_cm2"], r["helmholtz_Hz"], r["n_body_modes"],
            r["n_tarab"],
        ])
    parts += ["### B.2 The bodies", "",
              table(["Instrument", "Body", "Belly radius (mm)",
                     "Lowest skin resonance (Hz)", "Cavity (litres)",
                     "Opening (cm²)", "Air resonance (Hz)",
                     "Resonances below 7 kHz", "Sympathetic strings"],
                    body), ""]

    # B3 bowing
    body = []
    for r in rows("bow_calibration.csv"):
        body.append([
            NAMES.get(r["instrument"], r["instrument"]), r["string"],
            f"{float(r['beta']):.2f}",
            f"{float(r['band_lo_N']):.3f} – {float(r['band_hi_N']):.3f}",
            f"{float(r['F_chosen_N']):.3f}", r["band_width_steps"],
        ])
    parts += ["### B.3 Bowing conditions found by calibration", "",
              table(["Instrument", "String", "Bowing point β",
                     "Helmholtz band (N)", "Bow force used (N)",
                     "Band width (steps)"], body), ""]

    # B4 tones
    body = []
    for r in rows("tone_descriptors.csv"):
        t60 = r["t60"]
        body.append([
            NAMES.get(r["instrument"], r["instrument"]), r["string"],
            f"{float(r['f0_target']):.1f}", f"{float(r['f0_est']):.1f}",
            r["regime"].replace("_", " "),
            f"{float(r['slips_per_period']):.2f}",
            f"{float(r['centroid']):.0f}",
            f"{float(r['slope_db_oct']):.1f}", f"{float(r['hnr_db']):.1f}",
            f"{float(t60):.2f}" if t60 not in ("nan", "") else "—",
        ])
    parts += ["### B.4 The rendered tones", "",
              table(["Instrument", "String", "Target (Hz)", "Sounding (Hz)",
                     "Regime", "Slips per period", "Centroid (Hz)",
                     "Slope (dB/oct)", "HNR (dB)", "T₆₀ (s)"], body), ""]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
