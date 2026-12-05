"""
shruti.py -- Indian tonal framework used to tune the modelled instruments.

Provides
--------
*   A 5-limit (just-intonation) reconstruction of the 22 *srutis* of the
    Natyasastra / Sangita Ratnakara tradition.
*   The 12 *svara-sthana* (note positions) of modern Hindustani practice
    expressed as just ratios drawn from that set.
*   A small library of *raga* scales, used to tune the sympathetic
    (*tarab* / *taraf*) strings of the sarangi, esraj and dilruba.

Caveat
------
The precise numerical tuning of Bharata's 22 srutis is not recoverable from
the texts alone and remains debated.  The ratio set below is the widely used
5-limit reconstruction (two sruti sizes: the pramana sruti 81/80 ~ 21.5 cents,
the nyuna 25/24 ~ 70.7 cents and the purana 256/243 ~ 90.2 cents appear as
differences between adjacent members).  It is adopted here because it makes
the *tarab* tuning reproducible, not as a historical claim.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

import numpy as np

__all__ = [
    "SRUTI_RATIOS",
    "SRUTI_SVARA",
    "SADJA_GRAMA_SRUTIS",
    "SVARA_RATIOS",
    "RAGAS",
    "cents",
    "sruti_table",
    "raga_frequencies",
    "equal_tempered",
]


# --------------------------------------------------------------------------
# The 22 srutis (5-limit reconstruction).  Index 0 is Sa (1/1); index 22 is
# the octave, listed for completeness.
# --------------------------------------------------------------------------
SRUTI_RATIOS: List[Fraction] = [
    Fraction(1, 1),        # 0   Sa
    Fraction(256, 243),
    Fraction(16, 15),
    Fraction(10, 9),
    Fraction(9, 8),        # 4   Re (suddha)
    Fraction(32, 27),
    Fraction(6, 5),
    Fraction(5, 4),
    Fraction(81, 64),      # 8   Ga (suddha)
    Fraction(4, 3),        # 9   Ma (suddha)
    Fraction(27, 20),
    Fraction(45, 32),
    Fraction(729, 512),
    Fraction(3, 2),        # 13  Pa
    Fraction(128, 81),
    Fraction(8, 5),
    Fraction(5, 3),
    Fraction(27, 16),      # 17  Dha (suddha)
    Fraction(16, 9),
    Fraction(9, 5),
    Fraction(15, 8),
    Fraction(243, 128),    # 21  Ni (suddha)
    Fraction(2, 1),        # 22  Sa'
]

# Which of the 22 positions coincide with the twelve svara-sthana used in this
# study (see SVARA_RATIOS below).  An earlier version of this file attached
# the traditional names of the individual srutis (tivra, kumudvati, ...) to
# these positions; that name-by-name assignment could not be verified against
# a source and has been removed rather than left in place.
SRUTI_SVARA: Dict[int, str] = {
    0: "Sa",
    2: "re",        # komal Re
    4: "Re",
    6: "ga",        # komal Ga
    7: "Ga",
    9: "Ma",
    11: "Ma'",      # tivra Ma
    13: "Pa",
    15: "dha",      # komal Dha
    17: "Dha",
    19: "ni",       # komal Ni
    20: "Ni",
    22: "Sa'",
}

# The Natyasastra distributes the 22 srutis among the seven svaras of the
# sadja-grama as  Sa 4, Ri 3, Ga 2, Ma 4, Pa 4, Dha 3, Ni 2.
SADJA_GRAMA_SRUTIS: Dict[str, int] = {
    "Sa": 4, "Ri": 3, "Ga": 2, "Ma": 4, "Pa": 4, "Dha": 3, "Ni": 2,
}

# The twelve svara-sthana of modern practice, as just ratios chosen from the
# sruti set above.  'k' = komal (flat), 't' = tivra (sharp).
SVARA_RATIOS: Dict[str, Fraction] = {
    "S":  Fraction(1, 1),
    "r":  Fraction(16, 15),    # komal Re
    "R":  Fraction(9, 8),
    "g":  Fraction(6, 5),      # komal Ga
    "G":  Fraction(5, 4),
    "M":  Fraction(4, 3),
    "M'": Fraction(45, 32),    # tivra Ma
    "P":  Fraction(3, 2),
    "d":  Fraction(8, 5),      # komal Dha
    "D":  Fraction(27, 16),
    "n":  Fraction(9, 5),      # komal Ni
    "N":  Fraction(15, 8),
}

# A few ragas, as ascending svara sets (aroha).  Used for tarab tuning.
RAGAS: Dict[str, Sequence[str]] = {
    "Bilawal":  ("S", "R", "G", "M", "P", "D", "N"),
    "Yaman":    ("S", "R", "G", "M'", "P", "D", "N"),
    "Bhairav":  ("S", "r", "G", "M", "P", "d", "N"),
    "Bhairavi": ("S", "R", "g", "M", "P", "d", "n"),
    "Kafi":     ("S", "R", "g", "M", "P", "D", "n"),
    "Asavari":  ("S", "R", "g", "M", "P", "d", "n"),
    "Todi":     ("S", "r", "g", "M'", "P", "d", "N"),
    "Marwa":    ("S", "r", "G", "M'", "P", "D", "N"),
    "Darbari":  ("S", "R", "g", "M", "P", "d", "n"),
}


def cents(ratio: float | Fraction) -> float:
    """Interval size in cents."""
    return 1200.0 * np.log2(float(ratio))


def sruti_table() -> List[Tuple[int, str, Fraction, float, float]]:
    """(index, svara-sthana if any, ratio, cents, step from previous)."""
    rows = []
    prev = 0.0
    for i, r in enumerate(SRUTI_RATIOS):
        c = cents(r)
        rows.append((i, SRUTI_SVARA.get(i, ""), r, c, c - prev))
        prev = c
    return rows


def raga_frequencies(
    raga: str,
    sa_hz: float,
    n_octaves: int = 3,
    start_octave: int = -1,
) -> np.ndarray:
    """
    Frequencies of the svaras of ``raga`` over ``n_octaves``, with the tonic
    (Sa) at ``sa_hz``.  ``start_octave`` shifts the lowest octave relative to
    Sa (-1 => start a mandra-saptak below the tonic).
    """
    if raga not in RAGAS:
        raise KeyError(f"unknown raga {raga!r}; have {sorted(RAGAS)}")
    out: List[float] = []
    for octv in range(start_octave, start_octave + n_octaves):
        for sv in RAGAS[raga]:
            out.append(sa_hz * float(SVARA_RATIOS[sv]) * (2.0 ** octv))
    return np.asarray(sorted(out), dtype=float)


def equal_tempered(sa_hz: float, semitones: Sequence[int]) -> np.ndarray:
    """12-TET comparison frequencies, for the just-vs-tempered discussion."""
    return sa_hz * 2.0 ** (np.asarray(semitones, dtype=float) / 12.0)
