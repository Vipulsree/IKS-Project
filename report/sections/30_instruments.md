## 3. The instruments modelled

### 3.1 Overview

| Instrument | Tradition | Body | Playing strings | Sympathetic strings |
|---|---|---|---|---|
| Sārangī (सारंगी) | Hindustani classical | block of *tūn* wood, belly of young-goat skin | three, plain gut | 35 |
| Dilrubā (दिलरुबा) | North India, Punjab | skin belly, long fretted neck | steel | about 18 |
| Esrāj (इसराज) | Bengal, eastern India | skin belly, long fretted neck | steel (one melody, three drones) | 15 |
| Sārindā (सारिन्दा) | Punjab, Rajasthan, Sind | lower chamber skinned, upper chamber open | metal, gut, metal | 5 or 6 |
| Rāvanahatthā (रावणहत्था) | Rajasthan, Gujarat | half coconut shell closed with hide, bamboo neck | one steel, one horsehair | a few |
| Chikārā (चिकारा) | North and central India | pear-shaped belly wholly covered with skin | three, metal or gut | none in the simplest forms |
| Carnatic violin | South Indian classical | spruce and maple box | four, wound or steel | none |

Appendix B lists every modelled string with its derived tension, stress and stiffness.

### 3.2 The sārangī, specified from the literature

The sārangī is the principal instrument of this study, and it is specified as far as possible from Bor's description of the classical instrument rather than from assumption. The facts used, and the way each enters the model, are as follows.

| What Bor reports (1986–87, ch. 2, pp. 24–30) | Use in the model |
|---|---|
| The instrument is usually 64 to 67 cm long | With the proportions of Bor's labelled drawing, gives a speaking length of about 35 cm |
| It is carved from one block of wood, usually *tūn*, with walls about 7 to 10 mm thick | Wall thickness of the air cavity, 8.5 mm |
| There is a large hole at the back, 35 to 40 mm across | Opening of the air cavity, 37.5 mm across |
| The belly is covered with the thin skin of a young goat | Body modelled as a stretched membrane |
| There are usually three heavy gut playing strings and thirty-five resonance strings | Three bowed strings, thirty-five resonance strings |
| The first string is as thick as the fourth-octave G of a harp, the middle one as the fifth-octave B, and the lowest as the D string of a double bass | String diameters 1.68, 2.18 and 2.80 mm |
| The instrument sounds best with the first string tuned to D sharp or E | First string at D♯, 311.13 Hz |
| The commonest tuning is keynote, the fifth below, and the octave below | Strings tuned Sa, lower Pa, lower Sa |
| The resonance strings form sets of 15, 9 and 11: the main set tuned in semitones, the right-hand set to the scale of the rāga, the upper set to notes chosen by the player | Tuning of the thirty-five resonance strings (Section 4.5) |
| Resonance strings are now usually of steel, 0.30 to 0.35 mm thick | Stiffness of the resonance strings |
| The strings are stopped with the side of the fingernail, and the left hand both slides between notes and articulates them separately | Continuous pitch glides (Section 7.8) |

Bor gives the thickness of the three playing strings by comparison with harp and double-bass strings rather than in millimetres. The comparison was converted using a harp maker's published gauge chart, which lists standard gut at 1.68 mm for the fourth-octave G and 2.18 mm for the fifth-octave B, and the listings of two string makers, which give a plain-gut double-bass D as 2.8 mm. The first figure is corroborated by an independent laboratory measurement: Lynch-Aird and Woodhouse (2018) measured a gut harp string one position higher, the fourth-octave A, at 1.63 mm.

These are remarkably heavy strings for so short an instrument, and that fact shapes several of the results of this report. The properties that follow from the published values are:

| String | Pitch | Diameter | Tension | Working stress | Wave impedance *Z* | Inharmonicity *B* |
|---|---|---|---|---|---|---|
| *sur* (first) | Sa, 311.1 Hz | 1.68 mm | 139 N | 62.6 MPa | 0.637 kg/s | 1.4 × 10⁻³ |
| *pancham* (middle) | lower Pa, 233.4 Hz | 2.18 mm | 131 N | 35.2 MPa | 0.805 kg/s | 4.1 × 10⁻³ |
| *kharaj* (lowest) | lower Sa, 155.6 Hz | 2.80 mm | 96 N | 15.7 MPa | 0.885 kg/s | 1.5 × 10⁻² |

The three strings together pull with a force of about 367 N, before the thirty-five resonance strings are counted. This agrees with Bor's observation that the strings load the body so heavily that its walls have to be made thick. It is a small check on the string data, obtained from a source that was not used to derive them.

The last column is the important one. The inharmonicity coefficient *B*, defined in Section 4.1, measures how far bending stiffness pulls a string's overtones out of tune. For the strings of a violin it is about 10⁻⁴. For the sārangī it is ten to more than a hundred times larger. Sections 7.2 and 7.4 examine what this does.

### 3.3 Material constants

| Quantity | Value used | Source |
|---|---|---|
| Density of gut | 1320 kg/m³ | Measured, 1320–1325 kg/m³ (Lynch-Aird and Woodhouse 2018) |
| Young's modulus of gut | 6.0 GPa | Tabulated range 5.5–6.5 GPa (IRCAM Modalys material table); Lynch-Aird and Woodhouse note that this range corresponds most closely to the modulus measured in bending |
| Density, modulus of steel | 7850 kg/m³, 200 GPa | Standard values |
| Thickness of goat-skin drumhead | 0.36 mm | Measured, 360 ± 30 µm (Li *et al.* 2022) |
| Density of the skin, dry | 831 kg/m³ | Measured, 831 ± 65 kg/m³ (Li *et al.* 2022) |
| In-plane stress in the skin, dry | 3.79 MPa | Measured (Li *et al.* 2022); 1.31 MPa when damp |

The membrane model of Section 4.3 needs two quantities, the tension per unit length of the skin and its mass per unit area. Both follow from the measured values:

$$T_s = 3.79\ \text{MPa} \times 0.36\ \text{mm} = 1364\ \text{N/m}, \qquad \sigma_s = 831\ \text{kg/m}^3 \times 0.36\ \text{mm} = 0.299\ \text{kg/m}^2$$

A caution is needed here. The measurements of Li and co-workers were made on the goat-skin head of an Irish frame drum, not on a sārangī. They are used because they are the only measured values for a stretched goat skin that could be found, and they are applied unchanged to all six skin-bellied instruments, so that the differences between the modelled bodies come from their geometry alone and not from six separate guesses about their skins. The same measurements show how strongly a skin responds to moisture: the stress fell to about a third when the skin was damp. A real instrument's belly resonances will move accordingly with the weather, which is a reason not to attach much meaning to the exact frequency of any single resonance in the model.

### 3.4 What is sourced and what is estimated

| | Sourced or derived from sources | Estimated |
|---|---|---|
| Sārangī | overall size, wall thickness, sound hole, skin belly, number, material, gauge and tuning of all strings | air-cavity volume, width of the belly |
| Skin of every belly | thickness, density, tension | — |
| Gut and steel | density, modulus | — |
| Esrāj, dilrubā | overall length, number of strings (museum catalogue records) | speaking length, string gauge, cavity |
| Sārindā, chikārā | construction, string materials, tuning pattern of the sārindā (Bor) | string gauges, sizes, cavity |
| Rāvanahatthā | construction and string materials (published descriptions) | all dimensions |
| Violin | string length, tuning | body resonances are representative textbook values |
| All instruments | — | damping of strings and of body resonances; strength of each body resonance; how strongly the sympathetic strings are driven; bow speed and nominal bowing point |

The pattern is clear. What vibrates — the strings and the skin — is known from sources. How quickly the vibration dies away, and how efficiently each resonance radiates sound, is not, and had to be estimated. Results that depend on damping or on loudness are therefore weaker than results that depend on frequency, and Section 8.2 separates the two.
