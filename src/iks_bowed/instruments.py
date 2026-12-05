"""
instruments.py -- parameter database for the modelled Indian bowed
chordophones (*tata vadya*, bowed subclass).

Instruments covered
-------------------
sarangi          North Indian classical, 3 gut playing strings, 35 resonance
                 strings, young-goat-skin belly, no fingerboard (stopped
                 with the fingernails)
dilruba          sitar-shaped body, long fretted neck, skin belly, bowed
esraj            smaller relative of the dilruba, Bengal / Eastern India
sarinda          folk fiddle, waisted body, lower part skin-covered
ravanahatha      folk fiddle of Rajasthan / Gujarat; coconut-shell
                 resonator with hide membrane, bamboo neck
chikara          folk fiddle, 3 strings, skin belly
carnatic_violin  the European violin adopted into Carnatic music, with
                 Sa-Pa-Sa-Pa tuning; the body is a wooden corpus

Where the numbers come from
---------------------------
No laboratory measurements were made for this study.  The values below fall
into three classes, and every one is tagged in a comment with its class.

[S] SOURCED -- taken from a published description or measurement:

    Bor 1986/87     J. Bor, "The Voice of the Sarangi", Quarterly Journal of
                    the National Centre for the Performing Arts 15(3-4) and
                    16(1), ch. 2 "The classical sarangi", pp. 24-30: overall
                    length 64-67 cm; single block of tun wood; belly covered
                    with the thin skin of a young goat; walls c. 7-10 mm;
                    a hole c. 35-40 mm in diameter at the back; usually
                    35 resonance strings and three heavy gut playing
                    strings; the playing strings are as thick as a harp's
                    4th-octave G and 5th-octave B and a double-bass D; resonance
                    strings of steel 0.30-0.35 mm in groups of 15, 9 and 11;
                    the commonest tuning keynote-fifth-octave; best sound
                    with the first string at D sharp or E.
    L-A & W 2018    N. Lynch-Aird and J. Woodhouse, "Comparison of mechanical
                    properties of natural gut and synthetic polymer harp
                    strings", Materials 11(11):2160: measured gut density
                    1320-1325 kg/m3; a gut harp A3 string measures 1.63 mm.
    Camac 2022      harp maker's gauge chart: standard gut 1.68 mm (4th
                    octave G) and 2.18 mm (5th octave B).
    Bass D          plain-gut double-bass D strings are listed at 2.8 mm by
                    two string makers.
    Modalys         IRCAM Modalys material table: catgut 1300 kg/m3 and
                    5.5-6.5 GPa; steel 7700 kg/m3 and 2.0e11 Pa.
    Li 2022         G.-Y. Li, A. L. Gower, M. Destrade and S.-H. Yun,
                    arXiv:2201.01847: a goat-skin drumhead measured at
                    360 +/- 30 um thick, 831 +/- 65 kg/m3, 3.79 MPa in-plane
                    stress when dry.
    Museum          catalogue records as indexed (National Music Museum:
                    esraj with fifteen sympathetic strings, 910 mm overall;
                    sarinda 630 mm; Penn Museum: dilruba 98.7 x 15.3 x
                    9.7 cm).

[D] DERIVED -- follows from sourced values by a stated formula.

[E] ESTIMATE -- chosen by the author for plausibility, not found in any
    source consulted: cavity volumes, speaking lengths of all instruments
    other than the sarangi, string gauges and tunings of the folk fiddles
    (their string *materials* are sourced), every Q factor and decay time,
    all modal amplitudes, the coupling strength of the sympathetic strings,
    and the bow speed and nominal bowing point.

The sarangi is therefore the best-constrained instrument in the set and the
folk fiddles the least.  Bor stresses that these instruments are not
standardised -- he stresses that no two are the same -- so even sourced values
describe a typical instrument, not a specification.  Results that depend only on string physics, or on
the sarangi, rest on sourced values; cross-instrument comparisons rest
largely on estimates and are flagged as such in the report.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional

import numpy as np

from .bow import BowParams, BowGesture, RegularisedFriction
from .fdstring import JawariContact
from .resonators import (
    BodySpec,
    CavitySpec,
    MembraneSpec,
    PlateSpec,
    SympatheticSpec,
)
from .shruti import SVARA_RATIOS, raga_frequencies, RAGAS
from .strings import StringParams

__all__ = [
    "Instrument",
    "build_instrument",
    "INSTRUMENT_KEYS",
    "all_instruments",
    "sarangi_tarab_layout",
    "SKIN_TENSION",
    "SKIN_AREAL_DENSITY",
    "GUT_DENSITY",
    "GUT_MODULUS",
]


# --------------------------------------------------------------------------
# material constants
# --------------------------------------------------------------------------
GUT_DENSITY = 1320.0          # [S] kg/m3, measured (L-A & W 2018, Table 1)
GUT_MODULUS = 6.0e9           # [S] Pa, middle of 5.5-6.5 GPa (Modalys);
#                                 L-A & W note this literature range is
#                                 closest to the *bending* modulus, which is
#                                 the one that sets inharmonicity
STEEL = dict(density=7850.0, youngs=2.0e11, material="steel")   # [S]

# Goat-skin drumhead, dry (Li et al. 2022).  The membrane equation needs the
# in-plane tension per unit length and the mass per unit area:
SKIN_THICKNESS = 0.36e-3                  # [S] m
SKIN_STRESS = 3.79e6                      # [S] Pa
SKIN_DENSITY = 831.0                      # [S] kg/m3
SKIN_TENSION = SKIN_STRESS * SKIN_THICKNESS            # [D] 1364 N/m
SKIN_AREAL_DENSITY = SKIN_DENSITY * SKIN_THICKNESS     # [D] 0.299 kg/m2
# These come from a frame drum, not from a sarangi; they are used because
# they are the only measured values for stretched goat skin that could be
# found, and they are applied unchanged to all six skin-bellied instruments
# so that differences between the bodies arise from geometry alone.

# TARAB_LEVEL.  How strongly the sympathetic strings are driven, and how well
# they radiate, depends on the bridge admittance, which was not available.
# The coupling gain of each sympathetic bank is therefore set by one stated
# principle rather than left at an arbitrary number: during the second second
# of a sustained bowed note on the first string, the sympathetic contribution
# to the radiated sound lies about 10 dB below the directly radiated tone.
# An earlier value made the resonance strings 5-12 dB LOUDER than the bowed
# string, which is not credible.  The level of the halo is thus an assumption
# of the model; scripts/07_tarab.py reports how the results change when this
# coupling is varied by a factor of four either way.


@dataclass
class Instrument:
    key: str
    name: str
    devanagari: str
    region: str
    body_family: str                 # "membrane" or "wooden corpus"
    main_strings: List[StringParams]
    body: BodySpec
    bow: BowParams
    gesture: BowGesture
    bow_force_fraction: float        # fallback F_B as a fraction of 2Zv/beta
    sympathetic: Optional[SympatheticSpec] = None
    jawari: Optional[JawariContact] = None
    sa_hz: float = 261.63
    raga: str = "Yaman"
    n_tarab: int = 0
    notes: str = ""

    def bow_force_for(self, sp: StringParams) -> float:
        """
        Bow force for one string.

        If a calibration file produced by scripts/02_bow_calibration.py is
        present, the measured geometric centre of that string's Helmholtz
        band is used.  Otherwise the fallback is a fixed fraction of
        Schelleng's upper bound, 2 Z v / beta.  The fallback is unreliable:
        the measured lower edge of the band varies severalfold from string
        to string as a fraction of that bound, so a single fraction leaves
        some strings double-slipping.  Run the calibration first.
        """
        cal = self._calibration(sp)
        if cal is not None and cal["f"] == cal["f"] and cal["f"] > 0.0:
            return float(cal["f"])
        return (
            self.bow_force_fraction * 2.0 * sp.impedance
            * self.bow.v_bow / self.bow.beta
        )

    def beta_for(self, sp: StringParams) -> float:
        """
        Bowing point for one string.  Normally the instrument's nominal
        value; the calibration moves it away from the bridge for a string
        whose Helmholtz band at the nominal point is too narrow to use.
        """
        cal = self._calibration(sp)
        if cal is not None and cal["beta"] == cal["beta"]:
            return float(cal["beta"])
        return self.bow.beta

    def _calibration(self, sp: StringParams):
        from .calibration import load_calibration

        cal = load_calibration()
        if cal and self.key in cal and sp.name in cal[self.key]:
            return cal[self.key][sp.name]
        return None

    def bow_for(self, sp: StringParams) -> BowParams:
        return BowParams(
            beta=self.beta_for(sp),
            v_bow=self.bow.v_bow,
            f_bow=self.bow_force_for(sp),
            width=self.bow.width,
            friction=self.bow.friction,
        )

    def summary(self) -> str:
        lines = [
            f"{self.name}  ({self.devanagari})  -- {self.region}",
            f"  body        : {self.body_family}; {self.body.description}",
            f"  main strings: {len(self.main_strings)}",
        ]
        for s in self.main_strings:
            lines.append("    " + s.summary())
        if self.sympathetic is not None:
            lines.append(
                f"  sympathetic : {len(self.sympathetic.freqs)} strings, "
                f"raga {self.raga}, Sa = {self.sa_hz:.2f} Hz"
            )
        lines.append(f"  bowing      : beta={self.bow.beta}, "
                     f"v_bow={self.bow.v_bow} m/s")
        return "\n".join(lines)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _skin(radius: float, q: float, q_falloff: float, skin: str) -> MembraneSpec:
    """Skin belly of the given equivalent radius, measured goat-skin values."""
    return MembraneSpec(
        radius=radius,
        areal_density=SKIN_AREAL_DENSITY,
        tension=SKIN_TENSION,
        q=q, q_falloff=q_falloff, f_max=7000.0, gain=1.0, skin=skin,
    )


def _tarab(sa_hz: float, raga: str, n: int, start_octave: int = -2) -> List[float]:
    """n sympathetic strings spread over the svaras of ``raga``."""
    f = raga_frequencies(raga, sa_hz, n_octaves=6, start_octave=start_octave)
    f = f[(f >= 0.45 * sa_hz) & (f <= 9.0 * sa_hz)]
    if f.size >= n:
        idx = np.linspace(0, f.size - 1, n).round().astype(int)
        return [float(x) for x in f[idx]]
    return [float(x) for x in f]


_CHROMATIC = ["S", "r", "R", "g", "G", "M", "M'", "P", "d", "D", "n", "N"]


def sarangi_tarab_layout(sa_hz: float, raga: str) -> Dict[str, List[float]]:
    """
    The 35 resonance strings of the classical sarangi, in the three groups
    described by Bor (1986/87, pp. 27-30).

    main (15)        tuned in semitones upward from komal Dha (a minor
                     sixth) on the lowest string -- a fixed scale, the
                     same for every raga
    right-hand (9)   usually tuned to the scale of the raga, beginning on
                     the keynote -- seven svaras, then the upper Sa and Re
    upper (11)       five on the left and six on the right, running over
                     two curved jivari bridges, tuned to notes of the raga
                     chosen by the player and so varying from one player
                     to another.  The pattern used here follows the one Bor
                     records for Ram Narayan, transposed onto the svaras
                     of the chosen raga.

    Octave placement is this model's reading: the chromatic set is started
    on komal Dha *below* the keynote, which keeps the highest string within
    what 0.30-0.35 mm steel wire of this length can bear.
    """
    r = {k: float(v) for k, v in SVARA_RATIOS.items()}
    scale = list(RAGAS[raga])                       # seven svaras

    # main set: 15 chromatic steps upward from komal Dha of the lower octave
    start = _CHROMATIC.index("d")
    main = []
    for i in range(15):
        j = start + i
        main.append(sa_hz * r[_CHROMATIC[j % 12]] * (0.5 if j < 12 else 1.0))

    # right-hand set: the raga scale from the keynote, plus Sa' and Re'
    right = [sa_hz * r[s] for s in scale]
    right += [sa_hz * 2.0 * r[scale[0]], sa_hz * 2.0 * r[scale[1]]]

    # upper set, after Ram Narayan: (Ni. Sa Re Ga Dha.) and
    # (Ni. Sa Re Ga Ma Sa'), using the raga's own forms of each svara
    def sv(letter: str) -> float:
        for s in scale:
            if s.rstrip("'").lower() == letter.lower():
                return r[s]
        return r[letter]

    upper = [
        sa_hz * 0.5 * sv("N"), sa_hz * sv("S"), sa_hz * sv("R"),
        sa_hz * sv("G"), sa_hz * 0.5 * sv("D"),
        sa_hz * 0.5 * sv("N"), sa_hz * sv("S"), sa_hz * sv("R"),
        sa_hz * sv("G"), sa_hz * sv("M"), sa_hz * 2.0 * sv("S"),
    ]
    return {"main": main, "right": right, "upper": upper}


def _plain_gut(name, f0, L, d, svara="", youngs=GUT_MODULUS) -> StringParams:
    """Plain gut string with the measured density; nothing fitted."""
    return StringParams(
        name=name, f0=f0, length=L, diameter=d,
        density=GUT_DENSITY, youngs=youngs, material="gut",
        t60_low=3.0, t60_high=0.45, svara=svara,        # [E] decay times
    )


def _steel(name, f0, L, d, svara="", t60=(6.0, 1.1)) -> StringParams:
    """Plain steel music wire -- handbook material constants."""
    return StringParams(
        name=name, f0=f0, length=L, diameter=d,
        t60_low=t60[0], t60_high=t60[1], svara=svara, **STEEL
    )


def _wound(name, f0, L, d, svara="", stress=95.0e6, b=1.1e-4,
           t60=(6.0, 1.3)) -> StringParams:
    """Metal-wound synthetic-core violin string (specified by targets)."""
    return StringParams.from_targets(
        name=name, f0=f0, length=L, diameter=d, stress=stress, b_target=b,
        material="wound synthetic", t60_low=t60[0], t60_high=t60[1],
        svara=svara,
    )


# --------------------------------------------------------------------------
# the instruments
# --------------------------------------------------------------------------
def _sarangi() -> Instrument:
    # [D] speaking length: Bor gives the overall length as 64-67 cm and a
    #     labelled drawing of the instrument; the nut-to-bridge distance on
    #     that drawing is about 0.53 of the total, i.e. about 35 cm.
    L = 0.350
    # [S] Bor (p. 29) reports that the instrument sounds best with the
    #     first string tuned to D sharp or E.  D sharp 4 is used.
    sa = 311.13
    raga = "Yaman"

    hole_d = 37.5e-3            # [S] 35 to 40 mm across (Bor p. 27)
    body = BodySpec(
        membrane=_skin(
            0.075,              # [E] equivalent radius of a ~15 cm wide belly
            q=20.0, q_falloff=0.45,                       # [E]
            skin="thin skin of a young goat (Bor)",
        ),
        cavity=CavitySpec(
            volume=2.4e-3,      # [E] from the outer dimensions and wall
            hole_area=math.pi * (0.5 * hole_d) ** 2,      # [D]
            wall_thickness=8.5e-3,   # [S] walls "c. 7-10 mm" (Bor p. 27)
            q=11.0, gain=0.9,   # [E]
        ),
        description=(
            "single block of tun wood, four chambers; belly covered with "
            "the thin skin of a young goat; arched bridge resting on the "
            "skin and carrying all 38 strings (after Bor 1986/87)"
        ),
    )
    layout = sarangi_tarab_layout(sa, raga)
    tarab = layout["main"] + layout["right"] + layout["upper"]

    return Instrument(
        key="sarangi", name="Sarangi", devanagari="सारंगी",
        region="North India (Hindustani classical)",
        body_family="membrane", body=body,
        main_strings=[
            # [S] gauges from Bor's harp / double-bass equivalents; the
            #     commonest tuning is keynote - fifth below - octave below.
            #     All three use the same published gut constants.  As solid
            #     rods the two lower strings are extremely stiff (B = 4e-3
            #     and 1.5e-2); the calibration therefore has to move the bow
            #     away from the bridge to make them speak, which is examined
            #     in scripts/09_stiffness.py.
            _plain_gut("sur", sa, L, 1.68e-3, "Sa"),
            _plain_gut("pancham", sa * 0.75, L, 2.18e-3, "Pa (lower)"),
            _plain_gut("kharaj", sa * 0.5, L, 2.80e-3, "Sa (lower)"),
        ],
        bow=BowParams(beta=0.11, v_bow=0.14,                # [E]
                      friction=RegularisedFriction(100.0)),
        gesture=BowGesture(attack=0.045, release=0.10, noise_frac=0.015),
        bow_force_fraction=0.45,
        sympathetic=SympatheticSpec(
            freqs=tarab,        # [S] 15 + 9 + 11 = 35 (Bor pp. 27-30)
            n_partials=9,
            inharmonicity=5.5e-4,   # [D] 0.32 mm steel, ~30 cm, ~300 Hz
            q0=620.0,               # [E] ring time of about 6 s
            gain=0.05,              # [E] see TARAB_LEVEL note below
            name="tarab",
        ),
        sa_hz=sa, raga=raga, n_tarab=len(tarab),
        notes=(
            "The strings are stopped with the side of the fingernail; the "
            "left hand both slides between notes and articulates them "
            "separately (after Bor p. 30)."
        ),
    )


def _dilruba() -> Instrument:
    L = 0.700                   # [E] on a 98.7 cm instrument (Museum)
    sa = 196.00                 # [E]
    body = BodySpec(
        membrane=_skin(0.075,   # [D] belly ~15.3 cm wide (Museum)
                       q=19.0, q_falloff=0.45, skin="parchment"),
        cavity=CavitySpec(volume=2.4e-3, hole_area=4.5e-4,       # [E]
                          wall_thickness=3.5e-3, q=11.0, gain=0.85),
        description=(
            "squarish skin-covered resonator with a long fretted neck; a "
            "bowed instrument built on sitar construction"
        ),
    )
    return Instrument(
        key="dilruba", name="Dilruba", devanagari="दिलरुबा",
        region="North India / Punjab", body_family="membrane", body=body,
        main_strings=[
            _steel("melody", sa, L, 0.30e-3, "Sa", (5.5, 1.0)),          # [E]
            _steel("drone Pa", sa * 1.5, L * 0.64, 0.30e-3, "Pa", (6.0, 1.2)),
        ],
        bow=BowParams(beta=0.13, v_bow=0.12, friction=RegularisedFriction(100.0)),
        gesture=BowGesture(attack=0.05, release=0.12, noise_frac=0.012),
        bow_force_fraction=0.45,
        sympathetic=SympatheticSpec(
            freqs=_tarab(sa, "Bhairav", 18), n_partials=9,               # [E]
            inharmonicity=5.0e-4, q0=650.0, gain=0.075,
        ),
        sa_hz=sa, raga="Bhairav", n_tarab=18,
        notes="Frets are used as a guide; the bow is drawn on the near side.",
    )


def _esraj() -> Instrument:
    L = 0.640                   # [E] on a 910 mm instrument (Museum)
    sa = 146.83                 # [E]
    body = BodySpec(
        membrane=_skin(0.070,   # [E]
                       q=20.0, q_falloff=0.45, skin="animal-skin belly"),
        cavity=CavitySpec(volume=1.8e-3, hole_area=5.0e-4,       # [E]
                          wall_thickness=3.0e-3, q=12.0, gain=0.9),
        description=(
            "skin-bellied resonator, long neck with movable frets; one "
            "melody string, three drones and fifteen sympathetic strings "
            "(museum record)"
        ),
    )
    return Instrument(
        key="esraj", name="Esraj", devanagari="इसराज",
        region="Bengal / Eastern India", body_family="membrane", body=body,
        main_strings=[
            _steel("melody", sa, L, 0.30e-3, "Sa", (5.0, 0.95)),         # [E]
        ],
        bow=BowParams(beta=0.13, v_bow=0.115, friction=RegularisedFriction(100.0)),
        gesture=BowGesture(attack=0.05, release=0.11, noise_frac=0.012),
        bow_force_fraction=0.45,
        sympathetic=SympatheticSpec(
            freqs=_tarab(sa, "Bhairavi", 15),    # [S] fifteen (Museum)
            n_partials=9, inharmonicity=5.0e-4, q0=640.0, gain=0.06,
        ),
        sa_hz=sa, raga="Bhairavi", n_tarab=15,
        notes="Closely related to the dilruba, lighter and smaller.",
    )


def _sarinda() -> Instrument:
    # After Bor (1986/87, ch. 1 "The sarangi family", p. 13): the belly has
    # a lower chamber covered with skin and a wider upper chamber open at the
    # front; the first string is metal, tuned to the upper tonic, the middle
    # one gut, tuned to the tonic, and the lowest metal, tuned to the fifth;
    # there are usually five or six sympathetic strings.
    L = 0.330                   # [E] on a 630 mm instrument (Museum)
    sa = 220.0                  # [E] tonic
    body = BodySpec(
        membrane=_skin(0.070, q=17.0, q_falloff=0.42,                    # [E]
                       skin="skin over the lower chamber"),
        cavity=CavitySpec(volume=1.6e-3, hole_area=7.0e-4,               # [E]
                          wall_thickness=5.0e-3, q=9.0, gain=0.95),
        description=(
            "ladle- or heart-shaped belly: a lower resonance chamber "
            "covered with skin and a wider upper chamber open in the "
            "front (after Bor 1986/87)"
        ),
    )
    return Instrument(
        key="sarinda", name="Sarinda", devanagari="सारिन्दा",
        region="Punjab, Rajasthan, Sind (folk)", body_family="membrane",
        body=body,
        main_strings=[
            # [S] materials and tuning; [E] gauges
            _steel("first", sa * 2.0, L, 0.30e-3, "Sa (upper)", (4.5, 0.8)),
            _plain_gut("middle", sa, L, 1.00e-3, "Sa"),
            _steel("lowest", sa * 0.75, L, 0.45e-3, "Pa (lower)", (4.5, 0.8)),
        ],
        bow=BowParams(beta=0.10, v_bow=0.15, friction=RegularisedFriction(100.0)),
        gesture=BowGesture(attack=0.035, release=0.07, noise_frac=0.025),
        bow_force_fraction=0.45,
        sympathetic=SympatheticSpec(
            # [S] five strings; [E] their tuning: Sa Ma Pa Sa' Pa'
            freqs=[sa, sa * 4.0 / 3.0, sa * 1.5, sa * 2.0, sa * 3.0],
            n_partials=8, inharmonicity=6.0e-4, q0=500.0, gain=0.019,
        ),
        sa_hz=sa, raga="Kafi", n_tarab=5,
        notes="Fingerboardless like the sarangi; the simpler north-eastern "
              "forms have no sympathetic strings (Bor).",
    )


def _ravanahatha() -> Instrument:
    L = 0.550                   # [E] on a 70-90 cm bamboo stem
    sa = 220.0                  # [E]
    body = BodySpec(
        membrane=_skin(0.055,   # [E] half a coconut shell
                       q=15.0, q_falloff=0.40,
                       skin="goat hide on coconut shell"),
        cavity=CavitySpec(volume=5.5e-4, hole_area=2.0e-4,               # [E]
                          wall_thickness=6.0e-3, q=8.0, gain=1.0),
        description=(
            "half coconut shell closed with hide, bamboo neck; two "
            "principal strings, one of steel and one of horsehair"
        ),
    )
    return Instrument(
        key="ravanahatha", name="Ravanahatha", devanagari="रावणहत्था",
        region="Rajasthan / Gujarat (folk, devotional)",
        body_family="membrane", body=body,
        main_strings=[
            _steel("melody", sa, L, 0.35e-3, "Sa", (4.5, 0.8)),          # [E]
            # the second string is of horsehair; it is modelled here with
            # the constants of gut, the nearest material with measured data
            _plain_gut("drone", sa * 1.3348, L * 0.8, 0.70e-3, "Ma"),
        ],
        bow=BowParams(beta=0.12, v_bow=0.16, friction=RegularisedFriction(100.0)),
        gesture=BowGesture(attack=0.03, release=0.06, noise_frac=0.035),
        bow_force_fraction=0.45,
        sympathetic=SympatheticSpec(
            freqs=[sa, 1.5 * sa, 2.0 * sa],     # [E] Sa, Pa, upper Sa
            n_partials=8, inharmonicity=7.0e-4, q0=480.0, gain=0.09,
        ),
        sa_hz=sa, raga="Bhairav", n_tarab=3,
        notes=(
            "Tradition associates the instrument with Ravana; that account "
            "is legendary rather than historical.  The bow often carries "
            "jingling bells, which are not modelled."
        ),
    )


def _chikara() -> Instrument:
    L = 0.300                   # [E]
    sa = 293.66                 # [E]
    body = BodySpec(
        membrane=_skin(0.060, q=16.0, q_falloff=0.42, skin="hide"),      # [E]
        cavity=CavitySpec(volume=9.0e-4, hole_area=3.0e-4,               # [E]
                          wall_thickness=4.0e-3, q=9.0, gain=0.95),
        description=(
            "pear-shaped, waisted belly completely covered with skin, "
            "tapering into a hollowed-out neck (after Bor 1986/87)"
        ),
    )
    return Instrument(
        key="chikara", name="Chikara", devanagari="चिकारा",
        region="Uttar Pradesh / Rajasthan (folk)", body_family="membrane",
        body=body,
        main_strings=[
            # [S] Bor (p. 17): usually three playing strings, of metal or
            #     gut; the chikara of the Meos of Alwar has three, all of
            #     metal.  [E] tuning and gauges.
            _steel("melody", sa, L, 0.28e-3, "Sa", (4.0, 0.7)),
            _steel("second", sa * 0.75, L, 0.34e-3, "Pa (lower)", (4.0, 0.7)),
            _steel("third", sa * 0.5, L, 0.42e-3, "Sa (lower)", (4.0, 0.7)),
        ],
        bow=BowParams(beta=0.10, v_bow=0.15, friction=RegularisedFriction(100.0)),
        gesture=BowGesture(attack=0.03, release=0.06, noise_frac=0.03),
        bow_force_fraction=0.45,
        sa_hz=sa, raga="Kafi",
        notes="Pear-shaped, waisted belly completely covered with skin; "
              "more elaborate forms add five to eleven sympathetic strings "
              "(Bor), which are not modelled here.",
    )


def _carnatic_violin() -> Instrument:
    L = 0.325
    sa = 146.83          # D3 tonic: Sa-Pa-Sa-Pa tuning
    # Typical corpus modes of a violin: (f [Hz], Q, relative amplitude).
    # A0 is the Helmholtz air mode, CBR the centre-bout rotation, B1- and
    # B1+ the first corpus bending pair, and the cluster near 2.5 kHz is the
    # bridge hill.  [E] representative textbook values, not one instrument.
    plate = PlateSpec(modes=[
        (275.0, 18.0, 1.00),    # A0 (air)
        (405.0, 24.0, 0.45),    # CBR
        (460.0, 22.0, 0.90),    # B1-
        (530.0, 25.0, 1.00),    # B1+
        (700.0, 28.0, 0.60),
        (900.0, 30.0, 0.50),
        (1200.0, 32.0, 0.45),
        (1600.0, 30.0, 0.40),
        (2300.0, 22.0, 0.80),   # bridge hill
        (2800.0, 24.0, 0.60),
        (3500.0, 28.0, 0.35),
        (4500.0, 30.0, 0.22),
        (5400.0, 32.0, 0.16),
        (6500.0, 34.0, 0.11),
        (7800.0, 36.0, 0.07),
    ])
    body = BodySpec(
        plate=plate,
        description=(
            "European violin corpus (spruce top, maple back, f-holes); the "
            "Carnatic adaptation changes the tuning and the playing posture, "
            "not the acoustics of the box"
        ),
    )
    return Instrument(
        key="carnatic_violin", name="Carnatic violin", devanagari="वायोलिन",
        region="South India (Carnatic classical)",
        body_family="wooden corpus", body=body,
        main_strings=[
            _wound("Sa (mandra)", sa, L, 0.80e-3, "Sa", 85.0e6, 1.2e-4),
            _wound("Pa (mandra)", sa * 1.4983, L, 0.70e-3, "Pa", 95.0e6, 1.1e-4),
            _wound("Sa (madhya)", sa * 2.0, L, 0.60e-3, "Sa'", 110.0e6, 1.0e-4),
            _steel("Pa (madhya)", sa * 2.9966, L, 0.35e-3, "Pa'", (6.5, 1.4)),
        ],
        bow=BowParams(beta=0.13, v_bow=0.18, friction=RegularisedFriction(100.0)),
        gesture=BowGesture(attack=0.03, release=0.03, noise_frac=0.008),
        bow_force_fraction=0.45,
        sa_hz=sa, raga="Yaman",
        notes=(
            "Tuned in fifths-and-fourths as Sa-Pa-Sa-Pa rather than in "
            "fifths; C. V. Raman used the violin family as the experimental "
            "testbed for his 1918 mechanical theory of bowed strings."
        ),
    )


_BUILDERS = {
    "sarangi": _sarangi,
    "dilruba": _dilruba,
    "esraj": _esraj,
    "sarinda": _sarinda,
    "ravanahatha": _ravanahatha,
    "chikara": _chikara,
    "carnatic_violin": _carnatic_violin,
}

INSTRUMENT_KEYS = list(_BUILDERS)


def build_instrument(key: str) -> Instrument:
    if key not in _BUILDERS:
        raise KeyError(f"unknown instrument {key!r}; have {INSTRUMENT_KEYS}")
    return _BUILDERS[key]()


def all_instruments() -> Dict[str, Instrument]:
    return {k: b() for k, b in _BUILDERS.items()}
