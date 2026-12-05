---
title: Mathematical Modelling and Investigation of the Vibration and Sound Characteristics of Indian Bowed Stringed Musical Instruments
subtitle: Project report — Indian Knowledge Systems
fields: Submitted by=Vipul S (USN 1RV23EC185); Anay Katti (USN 1RV23EC194)|Department=Electronics and Communication Engineering|Institution=RV College of Engineering, Bengaluru|Guided by
footer: Seventh semester, academic year 2026–27
---

## Abstract

This project builds and investigates a mathematical model of the bowed stringed instruments of the Indian tradition: the sārangī, dilrubā, esrāj, sārindā, rāvanahatthā and chikārā, with the Carnatic violin for comparison. The model consists of a stiff, damped string set in motion by the friction of a bow, a body formed by a stretched skin and an enclosed volume of air, and a set of sympathetic strings. The string is solved by a finite-difference method in space and time. The solver was verified against exact results: it conserves energy to better than one part in 10¹⁴ and converges at the theoretical second-order rate.

The sārangī is specified from the published literature, chiefly Joep Bor's monograph on the instrument, and from published measurements of gut and of goat skin; every value that had to be estimated is identified. Its three gut strings prove to be ten to more than a hundred times stiffer than violin strings, and this governs two of the main results. First, bowing makes a stiff string harmonic: the same string has its twentieth overtone 368 cents sharp when plucked and exactly in tune when bowed. Second, stiffness restricts where a string can be bowed: the heavier strings must be bowed further from the bridge. The least bow force giving a clean tone is found to rise as the bow approaches the bridge with exponents of −2.20 and −1.75, in agreement with the inverse-square law that C. V. Raman established experimentally in 1920. A skin belly is shown to have several hundred closely spaced, heavily damped resonances, and the thirty-five resonance strings of the sārangī to add a halo confined to the pitches of their tuning.

Results that did not agree with expectation, and conclusions that rest on estimated quantities, are reported as such.

**Keywords:** sārangī; bowed string; Helmholtz motion; C. V. Raman; inharmonicity; stretched membrane; sympathetic strings; śruti; finite-difference method.

## 1. Introduction

### 1.1 Motivation

The bowed stringed instruments of the Indian subcontinent — the sārangī, dilrubā, esrāj, sārindā, rāvanahatthā and chikārā — sound unmistakably different from the European violin, even on the same note. Listeners reach for the same few words to describe the difference: the sārangī is *vocal*, *nasal*, *breathy*; it is said to come closer to the human voice than any other instrument. This project asks what those words correspond to physically. It builds a mathematical model of each instrument from the laws of mechanics, solves the model on a computer, and measures what comes out.

The subject also has a place in the history of Indian science. The modern theory of the bowed string begins with C. V. Raman's monograph of 1918, written at the Indian Association for the Cultivation of Science in Calcutta, and Raman went on to study the tānpūrā, the vīṇā and the Indian drums with the same methods. Much older Indian sources supply the framework in which these instruments are classified and tuned: the fourfold classification of instruments in the *Nāṭyaśāstra*, and the system of twenty-two *śruti-s* set out there and in Śārṅgadeva's *Saṅgīta-Ratnākara*. The project draws on both layers — the classical textual tradition for *what* is being modelled and how it is tuned, and the modern Indian acoustics tradition for *how* it is modelled.

### 1.2 Objectives

1. To formulate a mathematical model of a bowed stringed instrument that includes the features specific to the Indian instruments: a stretched-skin belly in place of a wooden soundboard, a set of sympathetic (*tarab*) strings, and thick gut playing strings.
2. To solve the model numerically, and to verify the solver against results known in closed form before using it.
3. To base the instrument data on published descriptions and measurements wherever these exist, and to mark clearly every value that is an estimate.
4. To investigate, with the model, how the string vibrates under the bow, what limits the conditions under which it can be played, what the skin belly and the sympathetic strings contribute to the sound, and how a continuous slide in pitch (*mīṇḍ*) behaves.
5. To render the results as sound, and to report honestly which conclusions the work supports and which it does not.

### 1.3 What was done

| | |
|---|---|
| Model | A bowed, stiff, damped string described by a partial differential equation, with a nonlinear friction law at the bow; a stretched circular membrane and an air cavity for the body; a bank of sympathetic strings |
| Solver | An explicit finite-difference scheme in space and time, second-order accurate, with the bow force found at every time step by solving a nonlinear equation |
| Verification | Four independent checks against closed-form results |
| Instruments | Seven instruments and eighteen strings; the sārangī specified from the published organological literature |
| Experiments | Eleven numbered computational experiments, each reproducible by a single command |
| Output | Fourteen figures, a sound file for every string, and a data table behind every number quoted in this report |

All of the code, data and audio accompany the report. Appendix A explains how to reproduce every result.

### 1.4 Main findings

The findings are stated here briefly and supported in Sections 6 to 8.

- **The solver is correct.** Energy is conserved to better than one part in 10¹⁴, the error falls as the square of the grid spacing as theory requires, and the simulation reproduces the known vibration frequencies of a stiff string.
- **Bowing makes a stiff string harmonic.** The sārangī's gut strings are so thick that, plucked, their overtones are far out of tune with one another. Bowed, the same strings produce overtones that are exact whole-number multiples of the fundamental. The bow does not merely sustain the string; it locks its overtones into tune.
- **Stiffness limits where a string can be bowed.** The two heavier sārangī strings cannot be made to sound cleanly at the bowing point that suits the first string. Moving the bow away from the bridge restores a stable tone. The model therefore predicts that the heavier a sārangī string is, the further from the bridge it has to be bowed.
- **The playable range of bow force follows the classical law.** The least bow force that gives a clean tone rises steeply as the bow approaches the bridge, in close agreement with the inverse-square law proposed by Schelleng.
- **A skin belly responds differently from a wooden box.** A stretched membrane has many more, and much more heavily damped, resonances than a violin body, so it colours the string's sound more evenly.
- **Sympathetic strings add a halo.** The thirty-five resonance strings of the sārangī keep sounding after the bow has left the string, concentrated at the notes to which they are tuned.

Several expected results did *not* appear, and these are reported as plainly as the positive ones (Section 8.2).

### 1.5 The status of the numerical values

No laboratory measurements were made for this project. The values that describe the instruments are of three kinds, and the distinction is kept throughout:

- **Sourced** values are taken from a published description or measurement, cited where they are used. The sārangī is specified almost entirely in this way, from Joep Bor's monograph *The Voice of the Sarangi*; the material constants of gut and of goat skin come from published measurements.
- **Derived** values follow from sourced values by a stated formula.
- **Estimated** values were chosen for plausibility because no source could be found. They include the volume of each instrument's air cavity, all damping values, and the speed and position of the bow.

Section 3.4 lists which is which. Conclusions that rest only on string physics, or on the sārangī, rest on sourced values. Comparisons *between* instruments rest partly on estimates and are flagged where they occur.

## 2. Background in the Indian knowledge tradition

### 2.1 How the tradition classifies instruments

The *Nāṭyaśāstra* attributed to Bharata divides musical instruments into four classes according to what it is that vibrates: *tata* (stretched strings), *suṣira* (a column of air), *avanaddha* (a stretched membrane) and *ghana* (a solid body). This is a classification by the physics of sound production, and it is the same division on which the modern Hornbostel–Sachs system rests: chordophones, aerophones, membranophones and idiophones. It is widely held that the European scheme reached its fourfold form through Victor Mahillon's catalogue of the Brussels Conservatoire collection (1888), which drew on Indian treatises and instruments given to that collection by S. M. Tagore.

The instruments studied here are *tata vādya*, stringed instruments, of the bowed kind. They are an interesting test of the classification, because every one of them except the violin also contains an *avanaddha* element: the strings do not drive a wooden soundboard but a stretched skin. In the terms of the old scheme they are stringed instruments that speak through a drumhead. Much of this report is about the consequences of that combination.

### 2.2 The sārangī family

The fullest scholarly account of these instruments is Joep Bor's monograph *The Voice of the Sarangi* (1986–87), on which this report relies for the construction of the sārangī and its relatives. Bor regards the sārangī family as the most numerous group among Indian stringed instruments (ch. 1), and divides it into two main groups.

The **sārindā** group has a deep head, a short neck, and a belly made of two chambers, of which only the lower is covered with skin while the upper is left open at the front. The **sārangī** group has a belly completely covered with skin. Within it, the **chikārā** types have a pear-shaped waisted belly tapering into a hollow neck and usually three playing strings of metal or gut, and the **sārangīs** proper have a box-shaped, waisted belly and a separate hollow neck.

Two points made by Bor bear directly on how the instruments can be modelled.

The first is that the large classical sārangī is a recent instrument: according to Bor it took its present form only around the 1850s (ch. 2, p. 22). The folk forms are older and much more varied.

The second is that these instruments are not standardised. Bor stresses that no two of them are the same: the number of resonance strings alone runs from 24 or fewer on small instruments to 35 or 39 on large ones, and a sārangī made to accompany a male singer is larger than one made for a female singer (ch. 1). Any set of numbers describing the sārangī therefore describes a typical instrument and not a specification. This limits how precisely such an instrument can be modelled, quite apart from any limitation of the model itself.

The *rāvanahatthā* of Rajasthan and Gujarat, with a resonator made from half a coconut shell closed with hide and a neck of bamboo, stands somewhat apart. Tradition associates it with Rāvaṇa; that account is legendary rather than historical, and the instrument is treated here simply as a folk fiddle of that construction. The dilrubā and the esrāj are later instruments that combine a bowed skin belly with the long fretted neck and sympathetic strings of the sitār. The violin entered South Indian music in the nineteenth century and is included as the wooden-bodied comparison.

### 2.3 C. V. Raman and the physics of bowed strings

Between 1916 and 1921 C. V. Raman, working at the Indian Association for the Cultivation of Science in Calcutta, published the series of studies that founded the modern mechanics of the bowed string. Four of them are directly relevant here.

- In 1916 he gave the accepted explanation of the **wolf note**, the stuttering instability that appears when a strong resonance of the instrument's body reacts back on the string.
- In 1918 he published his **mechanical theory of bowed strings**, a monograph of some 158 pages. It treats the bowed string as a problem in the kinematics of velocity waves travelling on the string and classifies the possible periodic motions by the number of velocity discontinuities they contain. The simplest of these is the motion described earlier by Helmholtz, with one discontinuity; the others have several. Raman's classification is the origin of what are now called the *regimes* of a bowed string, and it is used in this report to label the simulated tones.
- In 1920 he described a **mechanical violin player**, a machine that bowed a violin at a measured speed, pressure and position, and reported four experimental results obtained with it. The first, which Section 7.5 of this report tests by simulation, is that over the ordinary musical range of bowing, and provided the bow is not moving too slowly, the bowing pressure required "varies inversely as the square of the distance of the bow from the bridge" (Raman 1920, synopsis). The second is that the necessary pressure tends to a finite minimum at very small bow speeds and rises with speed, slowly at first and then more rapidly. The third is that the necessary pressure, plotted against pitch, shows maxima at the resonances of the instrument's body.
- In 1921 he examined the **curved bridges of the tānpūrā and the vīṇā**, showing that the grazing contact of the string with a broad curved bridge produces overtones that the simple theory of strings forbids. The same kind of bridge, called *jivārī*, carries eleven of the sārangī's resonance strings.

Raman also showed, with S. Kumar in 1920 and at length in 1934, that the loaded heads of the Indian drums produce harmonic overtones, which an ordinary drumhead does not. That work is on drums rather than strings, but it is the classic demonstration that the acoustics of a stretched skin can be analysed exactly, and the membrane theory used in Section 4.3 is the same.

The inverse-square law for the bowing pressure is usually associated today with J. C. Schelleng, who derived it theoretically in 1973 and gave the diagram that bears his name. It is worth recording that the law was established experimentally by Raman, with apparatus of his own construction, more than fifty years earlier.

### 2.4 The tonal framework: twenty-two śruti-s

The sympathetic strings of a sārangī resonate only because they are tuned to the notes being played. To tune them in the model, a definite scale is needed, and the model takes it from the system of twenty-two *śruti-s*, the division of the octave into twenty-two steps that is set out in the *Nāṭyaśāstra* and elaborated in the *Saṅgīta-Ratnākara*. In the *ṣaḍja-grāma* of the *Nāṭyaśāstra* the twenty-two śruti-s are shared among the seven svaras as 4, 3, 2, 4, 4, 3, 2.

The texts give the *number* of śruti-s but not their sizes as frequency ratios, and how the ancient scheme should be expressed in ratios remains a matter of scholarly debate. This report uses the reconstruction in common use, in which each śruti is a ratio of small whole numbers built from the primes 2, 3 and 5. It is adopted because it is standard and makes the tuning reproducible, not as a historical claim.

Whatever its historical standing, this set of ratios has a striking internal regularity. The twenty-two steps between successive śruti-s are of only three sizes, and they are the three intervals named in the theoretical literature:

| Interval | Ratio | Size (cents) | Number in the octave |
|---|---|---|---|
| *pramāṇa* śruti | 81/80 | 21.51 | 10 |
| *nyūna* śruti | 25/24 | 70.67 | 5 |
| *pūrṇa* śruti | 256/243 | 90.22 | 7 |

Ten, five and seven make twenty-two steps, and together they span exactly one octave of 1200 cents. Figure 1 shows the twenty-two positions, the twelve of them that serve as the svara positions of present-day practice, and the twelve equal semitones of the keyboard for comparison.

![Figure 1. The tonal framework. (a) The twenty-two śruti positions within one octave; the taller lines are the twelve svara positions used in this study, and the lower row shows the twelve equal-tempered semitones. (b) The size of each of the twenty-two steps: only three sizes occur.](../outputs/figures/fig12_sruti.png)

The difference from keyboard tuning is audible. The fifth, Pa (3/2), lies only 1.96 cents above its equal-tempered counterpart, but the major third, Ga (5/4), lies 13.69 cents below. For the sympathetic strings this is not a detail: a resonance string responds only when the played note falls within its very narrow resonance, so the scale in which the instrument is tuned decides which strings ring.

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

## 4. Mathematical model

The model has four parts: the bowed string, the bow, the body, and the sympathetic strings. Figure 2 shows how they are connected.

![Figure 2. Structure of the model. The bow drives the string; the string drives the body through the bridge; the body radiates sound and also sets the sympathetic strings ringing.](../outputs/figures/fig00_model.png)

### 4.1 The bowed string

A string of length $L$ lies along the $x$ axis with its bridge end at $x = 0$. Its sideways displacement $u(x,t)$ obeys

$$\rho A\,\frac{\partial^2 u}{\partial t^2} = T\,\frac{\partial^2 u}{\partial x^2} - EI\,\frac{\partial^4 u}{\partial x^4} - 2\rho A\,\sigma_0\,\frac{\partial u}{\partial t} + 2\rho A\,\sigma_1\,\frac{\partial^3 u}{\partial t\,\partial x^2} + f(x,t)$$

The left-hand side is mass times acceleration for a short piece of string; $\rho$ is the density of the material and $A$ the cross-sectional area. On the right, the first term is the restoring force of the tension $T$, which by itself gives the ordinary wave equation. The second is the restoring force of bending stiffness, with $E$ Young's modulus and $I = \pi d^4/64$ the second moment of area of a round string of diameter $d$. The third and fourth terms are damping: $\sigma_0$ removes energy at all frequencies alike and $\sigma_1$ removes it faster at high frequencies, as real strings do. The last term $f$ is the force applied by the bow.

Dividing by $\rho A$ gives the form that is solved:

$$u_{tt} = \gamma^2 u_{xx} - \kappa^2 u_{xxxx} - 2\sigma_0 u_t + 2\sigma_1 u_{txx} + \frac{f}{\rho A}, \qquad \gamma^2 = \frac{T}{\rho A}, \quad \kappa^2 = \frac{EI}{\rho A}$$

Here $\gamma$ is the speed of waves on the string. Both ends are *simply supported* ($u = 0$ and $u_{xx} = 0$), the usual idealisation of a string resting on a bridge and a nut.

**Stiffness and inharmonicity.** An ideal flexible string vibrates at a fundamental frequency $f_0 = \gamma/2L$ and at exact whole-number multiples of it, the *harmonics*. A stiff string does not. Its overtones are raised, the higher ones more than the lower:

$$f_n = n f_0 \sqrt{1 + B n^2}, \qquad B = \frac{\pi^2 EI}{T L^2} = \frac{\pi^3 E d^4}{64\,T L^2}$$

The number $B$ is the *inharmonicity coefficient*. Because it grows as the fourth power of the diameter and falls as the square of the length, a thick short string is very inharmonic. For the sārangī's first string $B = 1.4 \times 10^{-3}$, which puts the twentieth overtone 376 cents, nearly four semitones, above where a harmonic would be.

**Damping.** The two damping constants are not free. The amplitude of a wave of wavenumber $k$ decays at the rate $\sigma_0 + \sigma_1 k^2$, and the time for a 60 dB fall is $T_{60} = \ln(1000)/(\sigma_0 + \sigma_1 k^2)$. Specifying $T_{60}$ at low frequency and at 2 kHz fixes both constants. The decay times themselves are estimates: gut is given a much shorter high-frequency decay than steel.

**Wave impedance.** The quantity $Z = \sqrt{T \rho A}$, the *wave impedance*, measures how hard the string is to move. It sets the scale of the bow force a string needs.

### 4.2 The bow

Rosined bow hair grips the string by dry friction. The friction force depends on the speed at which the string slides past the hair,

$$v_{rel} = u_t(x_B, t) - v_{bow}$$

where $x_B$ is the point of contact and $v_{bow}$ the speed of the bow. Rosin has the property that makes bowing possible: friction is high when the surfaces barely slide and falls as they slide faster. The string therefore *sticks* to the hair and is carried along, until the string's tension tears it loose and it *slips* back; it is then caught again. This stick-slip cycle is the whole mechanism of a bowed tone.

The classical treatments represent friction by a curve that jumps abruptly at zero sliding speed. The jump makes the equations ambiguous at the instant of capture or release, where up to three solutions can exist. For numerical work a smooth curve is used instead:

$$f_{bow} = -F_B\,\phi(v_{rel}), \qquad \phi(v) = \sqrt{2a}\,v\,e^{-a v^2 + 1/2}$$

The function $\phi$ rises steeply from zero, reaches a greatest value of 1 at $v = 1/\sqrt{2a}$, and then falls away. The single parameter $F_B$ is therefore the largest friction force the bow can exert, the product of the force pressing the bow on the string and the peak coefficient of friction; it is called the *bow force* in this report. The sharpness $a = 100$ s²/m² was chosen by comparing simulated motions with the ideal Helmholtz motion of Section 7.1, and places the friction peak at a sliding speed of 71 mm/s.

Two further details matter.

*The bow has width.* The hair touches the string along a ribbon about 8 mm wide, and the force is spread along that length. A contact at a single point leaves the travelling kink on the string perfectly sharp, and a perfectly sharp kink triggers false extra slips.

*The bowing point is described by a ratio.* The quantity $\beta = x_B/L$ is the distance of the bow from the bridge as a fraction of the string's length. It is the most important number in bowing, as Raman's experiments showed.

### 4.3 The skin belly

Six of the seven instruments radiate sound from a stretched skin. A circular membrane of radius $a$, under a tension $T_s$ per unit length and with mass $\sigma_s$ per unit area, has resonances at

$$f_{mn} = \frac{c_m}{2\pi} \cdot \frac{j_{mn}}{a}, \qquad c_m = \sqrt{\frac{T_s}{\sigma_s}}$$

where $j_{mn}$ is the $n$-th zero of the Bessel function $J_m$, and $c_m$ is the speed of waves in the skin. The index $m$ counts nodal diameters and $n$ counts nodal circles. With the measured skin values of Section 3.3, $c_m = 67.5$ m/s.

Two properties of these resonances matter for the sound, and both differ from those of a wooden plate.

*They are not harmonically related.* The resonances stand in the ratios 1 : 1.594 : 2.136 : 2.296 : 2.653 and so on, which are not simple fractions. A membrane does not favour the harmonics of any one note.

*They are numerous, and become more numerous with frequency.* A membrane is a two-dimensional vibrating system, and the number of its resonances below a frequency $f$ grows as the square of $f$:

$$N(f) \approx \left(\frac{\pi a f}{c_m}\right)^2$$

This is the membrane form of a general result known as Weyl's law. The belly of the sārangī has 577 resonances below 7 kHz. Every one of them is included in the model. An earlier version of the model kept only a few dozen, as one would for a string, and produced a dull tone for a reason that had nothing to do with the instrument: above the highest resonance kept, the modelled body simply stopped responding.

Each resonance is given a quality factor $Q$, the number that fixes how sharply it is tuned and how long it rings. These are estimates. Skin is heavily damped, and $Q$ is taken as about 20 for the lowest resonance, falling with frequency.

The belly of a real instrument is not circular, and it is loaded by the bridge that stands on it. The circular membrane is an idealisation that gets the number and spacing of the resonances right without claiming to place each one.

### 4.4 The air cavity

The air enclosed in the body, communicating with the outside through an opening, behaves like the air in a bottle blown across its mouth. Its resonance, the *Helmholtz resonance*, is at

$$f_H = \frac{c}{2\pi} \sqrt{\frac{S}{V L_{eff}}}, \qquad L_{eff} = t + 1.7\,r$$

where $c$ is the speed of sound in air, $V$ the volume of the cavity, $S$ the area of the opening, $r$ its radius and $t$ the thickness of the wall. For the sārangī, with the opening and wall thickness given by Bor and an estimated volume of 2.4 litres, $f_H = 184$ Hz.

### 4.5 The sympathetic strings

Each sympathetic string is represented by its first nine overtones, each a sharply tuned, slowly decaying resonance driven by the motion of the belly.

For the sārangī the thirty-five strings are tuned as Bor describes:

- the **main set of fifteen** is tuned in semitones, starting from komal Dha below the keynote;
- the **right-hand set of nine** is tuned to the scale of the rāga, starting from the keynote, with the upper Sa and Re added;
- the **upper set of eleven**, five on the left and six on the right, is tuned to notes of the rāga chosen by the player. The pattern used here follows the tuning that Bor records for the sārangī player Ram Narayan, transposed to the rāga in use.

The rāga used throughout is Yaman, whose scale has every svara in its natural form except a raised Ma (Jairazbhoy 1971). With the keynote at 311.1 Hz the thirty-five strings span 249 Hz to 700 Hz.

Two properties of the sympathetic strings had to be assumed. One is how long they ring; they are given a $Q$ of about 600, with which a string at 300 Hz takes about four and a half seconds to die away by 60 dB. The other is how strongly they are driven and how well they radiate. In a real instrument this is decided by how readily the bridge moves, which is not known. It is therefore set by a stated rule: while a note on the first string is being bowed, the sound from the sympathetic strings is about 10 dB weaker than the sound radiated directly. Section 7.7 shows which results depend on this choice and which do not.

The sympathetic strings are driven by the body but do not act back on the bowed string. This is reasonable, since thin wires present little resistance to the bridge compared with the heavy playing strings, but it is a simplification.

### 4.6 From the string to the sound

The string acts on the body through the sideways force it exerts on the bridge, $F = T\,\partial u/\partial x$ at $x = 0$. The body converts that force into radiated sound. Because the body and the sympathetic strings respond linearly, their combined effect is a fixed filter applied to the bridge force.

One assumption in this filter deserves a clear statement. The *frequencies* of the body's resonances come from the physics of Sections 4.3 and 4.4. Their *strengths* — how much sound each produces for a given force — do not, and are assigned by a rule. The rule is that all resonances are about equally effective, with a slight decline towards high frequencies, each multiplied by a fixed random factor between 0.35 and 1, of either sign, standing for the unknown position of the bridge relative to that resonance's pattern of motion. The reasoning is that a resonance driven above its own frequency moves less in proportion to the square of the frequency, while the sound radiated by a small moving surface is proportional to its acceleration, which grows as the square of the frequency; the two cancel.

The consequence is that the model says how many resonances a body has and how densely they lie, but not which individual notes a particular instrument favours. Measuring the response of a real bridge would remove this limitation and is the most valuable single measurement that could be added to this work.

## 5. Numerical method

### 5.1 The finite-difference scheme

The string equation cannot be solved by formula once the bow is included, because the friction force depends on the motion it produces. It is solved numerically by the finite-difference method. The string is represented by its displacement at $N+1$ equally spaced points a distance $h$ apart, and time advances in steps of $k = 1/f_s$, where $f_s$ is the number of steps per second. Writing $u_l^n$ for the displacement at point $l$ and time step $n$, the derivatives are replaced by differences:

$$u_{tt} \approx \frac{u_l^{n+1} - 2u_l^n + u_l^{n-1}}{k^2}, \qquad u_{xx} \approx \frac{u_{l+1}^n - 2u_l^n + u_{l-1}^n}{h^2} \equiv (Du^n)_l$$

and the fourth derivative by applying $D$ twice. Substituting into the string equation and solving for the newest value gives an explicit rule for stepping forward in time:

$$(1+\sigma_0 k)\,u^{n+1} = 2u^n - (1-\sigma_0 k)\,u^{n-1} + (\gamma^2 k^2 + 2\sigma_1 k)\,Du^n - \kappa^2 k^2 D^2 u^n - 2\sigma_1 k\,Du^{n-1} + \frac{k^2}{\rho A} f^n$$

Everything on the right is already known, so each step costs only a few arithmetic operations per grid point. The end conditions are imposed by keeping $u$ and $Du$ equal to zero at the two end points.

### 5.2 Stability

An explicit scheme of this kind is stable only if the grid is not too fine for the time step. The condition, found by the standard von Neumann analysis, is

$$h \geq h_{min} = \sqrt{ \tfrac{1}{2} \left[ \gamma^2 k^2 + 4\sigma_1 k + \sqrt{ (\gamma^2 k^2 + 4\sigma_1 k)^2 + 16 \kappa^2 k^2 } \right] }$$

For a flexible string this reduces to the familiar requirement that a wave must not cross more than one grid interval in one time step. Stiffness makes the condition stricter, and for the thick strings of the sārangī it is the stiffness term that decides the grid: at 88 200 steps per second the first string is represented by 71 intervals and the lowest by 59. The grid is always chosen as fine as the condition allows.

### 5.3 The bow

At the bowing point the friction force and the string's velocity must be found together. Let $A$ be the displacement that the bowing point would reach at the next step if the bow exerted no force, and $W$ the weights that spread the bow's force over its width. The sliding speed $v$ then satisfies a single equation in one unknown,

$$g(v) = v + C\,\phi(v) - b = 0, \qquad C = \frac{k\,F_B \sum W^2}{2(1+\sigma_0 k)\,\rho A\,h}, \qquad b = \frac{A - W u^{n-1}}{2k} - v_{bow}$$

Because $\phi$ never exceeds 1 in size, $g$ is negative at $v = b - C$ and positive at $v = b + C$, so a solution always lies between those two values. It is found by Newton's method, starting from the value at the previous time step, which converges in a few iterations at more than 99 per cent of the steps.

At the remaining steps, which occur at the moments of capture and release, the equation has three solutions. This is the ambiguity mentioned in Section 4.2, and it has a physical resolution: the string stays on the branch it is already on for as long as that branch exists. The solver therefore finds all the solutions and keeps the one nearest the previous value of $v$, following McIntyre and Woodhouse (1979).

### 5.4 The body and the sympathetic strings

Each resonance of the body, and each overtone of each sympathetic string, is a standard two-pole digital resonator, defined by its frequency and its $Q$. Because these respond linearly and are driven by the string without acting back on it, they can be applied to the complete bridge-force signal after the string has been simulated, rather than step by step. The arithmetic is identical and the computation is about ten times faster, which is what makes the surveys of Sections 7.3 to 7.5, involving more than a thousand simulations, practical.

The simulations run at 88 200 steps per second and the sound is then reduced to the standard audio rate of 44 100 samples per second.

### 5.5 Classifying the result

Each simulated tone must be assigned to a regime automatically. Three quantities are measured over the steady part of the tone:

- the **pitch**, from the autocorrelation of the bridge force;
- the **periodicity**, the value of the normalised autocorrelation at one period, which is 1 for a perfectly repeating signal;
- the number of **slips per period**, counted from the sliding speed at the bow.

A tone is called *Helmholtz* if it is periodic at the expected pitch with one slip per period, *multiple slipping* if it is periodic but slips more than once per period, and *raucous* if it is not periodic. These correspond to Raman's first type of motion, his higher types, and the irregular motion that results from too much bow pressure. The same classifier is used in every experiment.

## 6. Verification of the solver

A numerical model is of no use until it has been shown to solve its equations correctly. Four checks were made, each against a result that is known exactly. All were carried out on the first string of the sārangī as specified in Section 3.2, a thick and stiff gut string, which is a more demanding test than a thin generic string would be. Figure 3 shows the results.

![Figure 3. Verification of the solver. (a) Drift of the total energy of an undamped, unbowed string. (b) Error in the computed fundamental frequency as the grid is refined, with the slope expected of a second-order method. (c) Computed overtone frequencies of the plucked string against theory. (d) Departure of each overtone from an exact harmonic, for the same string plucked and bowed; this panel belongs to Section 7.2.](../outputs/figures/fig01_validation.png)

### 6.1 Conservation of energy

With the damping switched off and no bow, the string is a closed system and its energy must stay constant. For the numerical scheme there is a corresponding discrete energy,

$$H = \frac{\rho A}{2} h \sum \left( \frac{u^{n+1} - u^n}{k} \right)^2 + \frac{T}{2} h \sum (\delta u^{n+1})(\delta u^n) + \frac{EI}{2} h \sum (D u^{n+1})(D u^n)$$

in which $\delta u$ is the difference between neighbouring points divided by $h$. The three sums are the kinetic energy, the energy of stretching and the energy of bending. If the scheme has been programmed correctly this quantity is conserved exactly, apart from rounding in the computer's arithmetic.

Over 6000 time steps the energy of a plucked string varied by 8.3 parts in 10¹⁵. This is the limit of the arithmetic. The test involves the difference formulas, the end conditions and the time stepping all at once, and an error in any of them would show as a drift many orders of magnitude larger.

### 6.2 Order of accuracy

The scheme is designed so that its error falls as the square of the grid spacing: halving the spacing should reduce the error fourfold. This was tested on the fundamental frequency, comparing the exact frequency of the continuous string with the exact frequency of the discrete scheme, which can be written down:

$$\omega_p = \frac{2}{k} \arcsin \left( \frac{k}{2} \sqrt{ \gamma^2 s_p + \kappa^2 s_p^2 } \right), \qquad s_p = \frac{4}{h^2} \sin^2 \frac{p \pi h}{2L}$$

| Grid points *N* | 40 | 60 | 90 | 135 | 200 | 300 | 450 | 675 |
|---|---|---|---|---|---|---|---|---|
| Relative error in *f*₁ | 1.5×10⁻⁴ | 8.3×10⁻⁵ | 4.3×10⁻⁵ | 2.1×10⁻⁵ | 9.9×10⁻⁶ | 4.5×10⁻⁶ | 2.0×10⁻⁶ | 9.0×10⁻⁷ |
| Order between successive grids | | 1.39 | 1.62 | 1.79 | 1.90 | 1.95 | 1.98 | 1.99 |

The order rises steadily towards 2 as the grid is refined, as it should.

A first attempt at this test gave a meaningless order of 1.2. The cause was instructive. Refining the grid by raising the number of time steps per second makes the number of grid points jump from one whole number to the next, so that the ratio of grid spacing to time step is different, and essentially arbitrary, at each refinement. Since the error depends on that ratio, the points did not lie on a single curve. Holding the ratio fixed cured it.

### 6.3 The program carries out the scheme

A separate question is whether the program actually performs the scheme analysed in Section 6.2. The fundamental frequency was measured from a simulated plucked string and compared, not with the frequency of the real string, but with the frequency the scheme itself should give on that grid:

> simulated 311.328350 Hz; predicted for the scheme 311.328314 Hz; difference 1.2 parts in 10⁷.

### 6.4 The overtones of a stiff string

Finally the first twelve overtones of the plucked, undamped string were compared with the exact frequencies of a stiff string, $\omega_n^2 = \gamma^2 k_n^2 + \kappa^2 k_n^4$ with $k_n = n\pi/L$. This is specifically a test of the bending-stiffness term. The largest error among the twelve is 0.28 per cent.

Together these four checks establish that the solver does what the mathematics says it should. They say nothing about whether the mathematics describes a real sārangī; that question is taken up in Section 8.

## 7. Results

### 7.1 How the bowed string moves

The first question is whether the model, bowed, behaves as a bowed string should. The classical description is due to Helmholtz. At any instant the string is not a smooth curve but two nearly straight segments joined at a kink, and the kink travels round the string once in every period of vibration. While the kink is on the far side of the bow, the string at the bow sticks to the hair and travels with it. When the kink passes under the bow the string is pulled free and slips back rapidly, and it is caught again when the kink returns. If the bow is at a fraction $\beta$ of the string's length from the bridge, the string sticks for a fraction $1-\beta$ of each period and slips for a fraction $\beta$, and while slipping it moves backwards at $(1-\beta)/\beta$ times the speed of the bow.

Figure 4 shows the first string of the sārangī, bowed at $\beta = 0.11$ with the bow force found by the calibration of Section 7.3.

![Figure 4. Motion of the sārangī's first string under the bow. (a) Velocity of the string at the bow: it moves with the bow while sticking and darts backwards while slipping (shaded). (b) Sliding speed between string and bow. (c) Friction force. (d) The friction law, with the points visited during the motion. (e) Shape of the string at successive instants within one period, and the envelope within which it moves.](../outputs/figures/fig03_helmholtz.png)

The velocity at the bow (panel a) is the two-level wave that Helmholtz described. The measured quantities are compared with their ideal values below.

| Quantity | Simulated | Ideal | Difference |
|---|---|---|---|
| Slips in each period | 1.03 | 1 | 3 % |
| Fraction of the period spent sticking | 0.841 | 0.890 | 6 % |
| Velocity of the string while sticking | 0.138 m/s | 0.140 m/s | 2 % |
| Greatest backward velocity while slipping | −1.44 m/s | −1.13 m/s | 27 % |
| Regularity (autocorrelation after one period) | 0.984 | 1 | 2 % |
| Sounding pitch | 306.5 Hz | 311.1 Hz | 1.5 % low |

The string slips once in each period and travels with the bow, to within two per cent of the bow's speed, for the rest of it. That is Helmholtz motion.

Two differences from the ideal are worth stating rather than passing over.

The slip is not the flat-topped pulse of the ideal picture. The ideal figures assume a perfectly flexible string and a perfectly sharp kink. This string is very stiff, so its kink is rounded: the backward velocity overshoots its ideal value by about a quarter, and by the criterion used here the slip occupies 16 per cent of the period rather than 11.

The sounding pitch is 1.5 per cent, or 26 cents, below the pitch to which the string is tuned. That a string bowed with a heavy hand sounds flat is a known effect, discussed by McIntyre and Woodhouse (1979): the string is released slightly late in each cycle, and the delay grows with bow force. It is prominent here because these heavy strings need a large bow force. A player corrects it by ear, but it means that in the model the pitch of a sārangī string under the bow is not simply the pitch of the open string.

Panel (d) needs one remark. With the smooth friction law used here, the motion moves back and forth along a single curve. The older friction law, with its abrupt jump, would give a loop in this diagram. The energy fed to the string in each cycle comes from the asymmetry of the motion in time and does not require a loop.

### 7.2 The bow makes a stiff string harmonic

Section 3.2 showed that the sārangī's strings are extremely stiff, and Section 4.1 that a stiff string has overtones which are not harmonics but are progressively sharp. The first string should have its twentieth overtone 376 cents sharp, nearly four semitones. If that were what the instrument sounded like, it would be unusable.

The same string was simulated twice: plucked and left to vibrate freely, and bowed. Panel (d) of Figure 3 shows how far each overtone lies from an exact harmonic in the two cases.

| | Inharmonicity coefficient *B* | Twentieth overtone |
|---|---|---|
| Theory for this string, from $B = \pi^2 EI/TL^2$ | 1.36 × 10⁻³ | 376 cents sharp |
| Simulated, **plucked** | 1.27 × 10⁻³ | 368 cents sharp |
| Simulated, **bowed** | less than 10⁻⁶ | 0 cents |

Plucked, the string follows the theory of stiff strings closely: the coefficient fitted to its overtones is 7 per cent below the theoretical value, and the overtones themselves lie within 27 cents of their predicted positions all the way to the twentieth. Bowed, the stretching of the overtones disappears completely. The overtones of the bowed string are whole-number multiples of its fundamental to within a third of a cent, as far up as the twentieth.

The explanation is that a plucked string and a bowed string are doing quite different things. A plucked string is left to itself, and each of its natural modes of vibration rings at its own frequency; if those frequencies are not in whole-number ratios, neither are the overtones. A bowed string is not left to itself. The stick-slip action of the bow forces the motion to repeat exactly, once per circuit of the kink. Any motion that repeats exactly is made up of exact harmonics of its repetition rate; that is a mathematical fact, the content of Fourier's theorem. The stiffness of the string still has an effect, since it changes the time the kink takes to go round and so shifts the pitch slightly. What it cannot do is separate the overtones from one another.

This has a direct bearing on the sārangī. Its makers use gut strings of harp and double-bass thickness on a speaking length of 35 cm. As plucked strings these would sound dull and out of tune with themselves. They are musically usable because the instrument is bowed. The result also accounts for a familiar difference between families of instruments: inharmonicity matters a great deal in the piano, the sitār and the tānpūrā, where strings are struck or plucked, and is not heard in bowed instruments.

### 7.3 Finding the bow force at which each string can be played

A string cannot be bowed with just any force. With too little, the bow fails to hold the string through the sticking part of the cycle and the string slips more than once per period, giving a thin, whistling sound. With too much, the kink cannot dislodge the string at the right moment and the regular motion breaks down into a harsh, irregular one. Between the two lies the range in which Helmholtz motion occurs.

That range was measured for every string. The bow force was set to each of sixteen values, spaced by equal ratios over a range of seventy-five to one, the string was simulated at each, and each tone was classified as described in Section 5.5. The bow force used for all later work is the geometric middle of the unbroken run of forces that gave Helmholtz motion. Figure 5 shows the result.

![Figure 5. Calibration of the bowing conditions. (a) For each of the eighteen strings, the range of bow force giving Helmholtz motion (bar), the force adopted (dot) and the reference force 2Zv/β (tick); strings for which the bow had to be moved are marked. (b) The lower limit of the range, as a fraction of the reference force, plotted against Z/β, with the slope that the classical theory predicts.](../outputs/figures/fig02_bow_windows.png)

Every one of the eighteen strings has a range of bow force in which it gives a proper tone. The forces adopted run from 0.085 N for the thin steel string of the esrāj to 0.87 N for the first string of the sārangī. The sārangī's requirement, about ten times that of the lighter instruments, follows from the weight of its strings and is consistent with the heavy bow with which the instrument is played.

**A simpler approach that failed.** The first version of this work did not measure the range. It set every bow force to the same fraction of a reference force, $2Zv_{bow}/\beta$, taken from the classical theory. With the string data then in use, five of the eighteen strings failed to produce Helmholtz motion. The measurement shows why: the lower limit of the playable range lies anywhere from 0.22 to 0.40 of the reference force, depending on the string, so no one fraction suits them all.

**A prediction that was not confirmed.** The classical theory, in the form given by Schelleng, offers an explanation for that variation. It gives the upper and lower limits of bow force as

$$F_{max} \propto \frac{Z\,v_{bow}}{\beta}, \qquad F_{min} \propto \frac{Z^2\,v_{bow}}{\beta^2 R}$$

where $R$ is the resistance that the bridge offers to the string. Their ratio is proportional to $Z/\beta R$, so heavier strings should need a larger fraction of the reference force. Panel (b) of Figure 5 tests this on the eighteen strings. If the prediction held, the points would rise along the dashed line, with a slope of 1. The fitted slope is −0.10. There is no such trend in the model.

The likely reason lies in the model and not in the theory. Schelleng's lower limit is derived for a string that loses its energy *into the bridge*. In this model the bridge end of the string is fixed, and the string loses energy only through its own internal damping, which was assigned by material and has nothing to do with $Z$. The part of the theory that depends on the bridge therefore has nothing to act on. This yields a clear expectation, which Section 7.5 bears out: the dependence of the lower limit on the *bowing point* arises from the geometry of the travelling kink and should survive; its dependence on the *weight of the string* arises from the bridge and should not.

### 7.4 Stiffness decides where a string can be bowed

The calibration of Section 7.3 did one thing more than choose a bow force. For four of the eighteen strings it found that the range of force giving Helmholtz motion, at the bowing point normally used on that instrument, was too narrow to be of use: fewer than three of the sixteen force steps. A range so narrow is not a workable playing condition. In an earlier run the middle string of the sārangī was set to the centre of just such a range; the short test simulation gave Helmholtz motion, but the full-length tone, started slightly differently, fell out of it. For these strings the calibration therefore moved the bow away from the bridge, a little at a time, until the range was wide enough.

The four strings concerned are easily characterised.

| String | Stiffness coefficient *B* | Usual bowing point β | Bowing point needed |
|---|---|---|---|
| Sārangī, lowest (*kharaj*) | 1.5 × 10⁻² | 0.11 | 0.19 |
| Sārangī, middle (*pancham*) | 4.1 × 10⁻³ | 0.11 | 0.13 |
| Chikārā, third | 4.0 × 10⁻³ | 0.10 | 0.18 |
| Sārindā, lowest | 2.5 × 10⁻³ | 0.10 | 0.12 |
| *All fourteen other strings* | *1.4 × 10⁻³ or less* | | *unchanged* |

They are the four stiffest strings in the study. Every string with $B$ of $2.5 \times 10^{-3}$ or more needed the bow moved; no string with $B$ of $1.4 \times 10^{-3}$ or less did. The division is clean, and it is made by the stiffness coefficient and by nothing else: the four strings are of two different materials, on three different instruments.

To examine the effect directly, a separate experiment took the lowest string of the sārangī and varied its bending stiffness alone, from the published value for gut down to a twelfth of it, at four bowing points. At each combination the bow force was scanned as before. Figure 6 and the table below give the width of the Helmholtz range, in force steps.

![Figure 6. Effect of bending stiffness on the range of bow force giving Helmholtz motion, for a string of the dimensions of the sārangī's lowest string. (a) Width of the range against the stiffness coefficient B, for four bowing points; the vertical lines mark the three strings of the sārangī. (b) The individual force scans at one bowing point: each row is one stiffness, each symbol one bow force.](../outputs/figures/fig13_stiffness.png)

| Stiffness coefficient *B* | β = 0.11 | β = 0.15 | β = 0.19 | β = 0.23 | Nearest bowing point with a usable range |
|---|---|---|---|---|---|
| 1.5 × 10⁻² (published modulus of gut) | 1 | 2 | 4 | 6 | 0.19 |
| 1.0 × 10⁻² | 0 | 2 | 5 | 3 | 0.19 |
| 6.3 × 10⁻³ | 1 | 3 | 1 | 2 | 0.15 |
| 3.8 × 10⁻³ | 1 | 3 | 3 | 6 | 0.15 |
| 2.5 × 10⁻³ | 2 | 5 | 6 | 8 | 0.15 |
| 1.3 × 10⁻³ | 4 | 6 | 4 | 9 | 0.11 |

Two things can be read from the table.

At the usual bowing point, $\beta = 0.11$, a usable range exists only for the least stiff case. This agrees with the eighteen-string result: the limit lies near $B = 2 \times 10^{-3}$.

The stiffer the string, the further from the bridge is the nearest point at which it can be bowed: 0.11, then 0.15, then 0.19, as $B$ rises from $1.3 \times 10^{-3}$ to $1.5 \times 10^{-2}$.

The individual entries of the table are irregular; the range does not widen smoothly from left to right or from top to bottom, and one entry (the third row at $\beta = 0.19$) is plainly out of line with its neighbours. The boundary between regimes is itself ragged, and with only sixteen force steps a single stray tone can break a run in two. The two conclusions above are drawn from the pattern as a whole, and from the independent evidence of the eighteen strings, and not from any single entry.

The physical reason for the effect is straightforward. Helmholtz motion depends on a sharp kink travelling along the string, and it is the arrival of that kink at the bow that releases the string. Bending stiffness resists sharp bends and rounds the kink off. If the bow is close to the bridge, the kink must be sharp on the scale of the short length of string between bow and bridge, and a rounded kink can no longer trigger a clean release. Moving the bow away gives the rounded kink more room.

**What this means for the sārangī.** No property of the strings was altered to make them playable. All three are given the published modulus of gut, and the heavier two are simply bowed further from the bridge. The model thus makes a definite prediction about the instrument: *on a sārangī, the heavier the string, the further from the bridge it must be bowed.* That is in keeping with the general experience of string players on the cello and double bass, but no measurement of it on the sārangī was found, and it is offered as a prediction to be tested, not as an established fact. A caution is also needed. The lowest string is a heavily twisted gut string of double-bass gauge, which is certainly more flexible than the solid rod assumed here. Its true stiffness coefficient is probably smaller than $1.5 \times 10^{-2}$, and the distance it must be moved correspondingly less.

### 7.5 Raman's inverse-square law

Raman's first experimental result with his mechanical violin player was that the bowing pressure needed rises as the inverse square of the bow's distance from the bridge (Section 2.3). This is a statement about the lower limit of bow force. It can be tested directly with the model, by measuring the playable range of force at a series of bowing points.

The bowing point $\beta$ was set to nine values between 0.04 and 0.22 and the bow force to twelve values at each, for two very different strings: the first string of the sārangī (plain gut, $Z = 0.637$ kg/s, $B = 1.4 \times 10^{-3}$) and the lowest string of the violin (wound, $Z = 0.448$ kg/s, $B = 1.2 \times 10^{-4}$). Each of the 216 tones was classified. Figure 7 shows the outcome in the form introduced by Schelleng.

![Figure 7. Regimes of vibration as a function of bowing point and bow force, for the first string of the sārangī (left) and the lowest string of the violin (right). Squares: Helmholtz motion. Triangles: multiple slipping. Crosses: raucous motion. The lines are power laws fitted to the lower and upper edges of the Helmholtz region.](../outputs/figures/fig04_schelleng.png)

The pattern is the same for both strings and is the one known from real instruments. At any bowing point, raising the force takes the string from multiple slipping, through Helmholtz motion, to raucous motion. The Helmholtz region is a wedge, wide when the bow is far from the bridge and closing to nothing as the bow approaches it: at $\beta = 0.04$ neither string could be made to give Helmholtz motion at any force. A violinist knows this as the difficulty of playing very close to the bridge.

Fitting a power law $F \propto \beta^{p}$ to each edge of the wedge gives:

| String | Lower edge, $p$ | Raman (1920), Schelleng (1973) | Upper edge, $p$ | Schelleng (1973) |
|---|---|---|---|---|
| Sārangī, first string | −2.20 | −2 | −0.54 | −1 |
| Violin, lowest string | −1.75 | −2 | −0.76 | −1 |

**The lower edge follows Raman's law.** The fitted exponents, −2.20 and −1.75, lie on either side of the −2 that Raman measured and Schelleng later derived, for two strings whose stiffness coefficients differ more than tenfold. Given that the force was sampled in steps of a factor of 1.5, the agreement is as close as the experiment can show. This is also what Section 7.3 led one to expect: the dependence on bowing point comes from the geometry of the kink and does not rely on the bridge.

**The upper edge does not follow the predicted law.** The fitted exponents, −0.54 and −0.76, are well short of the −1 of Schelleng's formula. Two causes are likely. The coarse sampling of the force affects the upper edge more, since the wedge is only two or three steps wide near the bridge. More fundamentally, Schelleng's upper limit is derived for a friction law with a fixed difference between static and sliding friction, and the upper limit is reached when the string is sliding fast, which is exactly where the smooth friction law of this model differs most from his. The result is reported as it stands.

### 7.6 The skin belly and the wooden box

The string sets the body in motion, and the body is what is heard. Here the sārangī family and the violin part company.

**The resonances of a skin.** Figure 8 shows the resonances of the sārangī's belly as computed from the measured properties of goat skin. The lowest lies at 345 Hz.

![Figure 8. Resonances of the sārangī's skin belly. (a) Every resonance below 7 kHz, by its number of nodal diameters m and nodal circles n. (b) The first twelve resonances as multiples of the lowest, against the values given by the zeros of Bessel functions. (c) The number of resonances below a given frequency, against the estimate of Weyl's law.](../outputs/figures/fig06_membrane_modes.png)

Two checks on the membrane model are contained in the figure. The ratios of the resonance frequencies agree with those given by the zeros of the Bessel functions to the precision of the arithmetic (panel b). The number of resonances below 7 kHz is 577, against 596 from Weyl's law (panel c), a difference of 3 per cent. The curve in panel (c) is the important one: it bends upward. The resonances of a membrane crowd together as the frequency rises.

**Seven bodies compared.** Figure 9 shows, for each instrument, how strongly the body responds to a force at the bridge across the range of hearing.

![Figure 9. Response of each instrument's body to a force at the bridge. The dashed line marks the air resonance and the dotted line the lowest resonance of the skin. The six skin-bellied instruments are shown first; the violin is last.](../outputs/figures/fig05_body_resonances.png)

| Instrument | Resonances below 7 kHz | Unevenness of response, 200 Hz to 6 kHz | Average ringing time of a resonance |
|---|---|---|---|
| Sārangī | 578 | 5.7 dB | 4.8 ms |
| Dilrubā | 578 | 5.6 dB | 4.6 ms |
| Esrāj | 497 | 6.5 dB | 5.0 ms |
| Sārindā | 497 | 4.9 dB | 4.5 ms |
| Rāvanahatthā | 304 | 7.2 dB | 4.4 ms |
| Chikārā | 365 | 7.6 dB | 4.4 ms |
| Violin | 15 | 13.2 dB | 56.7 ms |

"Unevenness" is the standard deviation of the response in decibels: a small value means that the body treats all notes alike. The skin bellies vary by 5 to 8 dB; the violin by 13 dB. A violin has a few strong, separate resonances, which favour some overtones and neglect others, and this gives the violin its characteristic colour and its variation from note to note. A skin has so many overlapping resonances that it responds far more evenly.

This contrast has to be read with care, because the two kinds of body are not modelled in the same detail.

- The skin is modelled completely: every resonance up to 7 kHz is computed from the membrane equation. The count of several hundred is a prediction.
- The violin is represented by a short list of its fifteen best-known resonances. A real violin has many more. So the figures "578 against 15", and the unevenness of 13 dB, overstate the difference.
- The ringing times follow from the damping assigned to each family. That skin is far more heavily damped than spruce is well established; the particular ratio of 5 ms to 57 ms is an assumption, not a finding.

What survives these reservations is a statement about how the number of resonances grows. A membrane obeys the wave equation, and the number of its resonances below a frequency $f$ grows as $f^2$, as panel (c) of Figure 8 confirms. A wooden plate resists bending, obeys an equation of higher order, and the number of its resonances grows only as $f$. Above a few hundred hertz, therefore, a skin of a given size must have more resonances, more closely spaced, than a wooden plate of the same size. The direction of the contrast in the table is physics. Its size is not to be relied on.

One further remark concerns the old classification of Section 2.1. In a drum, a membrane's resonances are heard directly, and because they are not harmonically related the Indian drum makers load the skin to bring them into tune, as Raman showed. In a sārangī the same kind of membrane is used for the opposite purpose. It is driven by a string that already supplies exact harmonics (Section 7.2), and what is wanted from the skin is not a pitch of its own but an even response to whatever the string gives it. Heavy damping and crowded resonances, which would make a poor drum, are what make a good belly.

### 7.7 The sympathetic strings

The thirty-five resonance strings of the sārangī are never touched by the bow. They are set ringing by the bridge and go on ringing when the bowed note has stopped. To see what they contribute, the same note on the first string was rendered twice, once with the resonance strings free and once with them silenced, as a player silences them by threading a cloth through them. Figure 10 compares the two.

![Figure 10. Effect of the sārangī's thirty-five resonance strings. (a) Spectrum of the sound while the note is bowed, with the resonance strings damped and free. (b) Level of the sound against time; the bow leaves the string at 2 s. (c) Gain in each octave band when the resonance strings are free.](../outputs/figures/fig09_tarab.png)

| | Resonance strings free | Resonance strings damped |
|---|---|---|
| Level one second after the bow is lifted, relative to the bowed note | −7.0 dB | −27.6 dB |
| Time for the sound to die away by 60 dB | 6.5 s | 2.5 s |

With the resonance strings free, the sound one second after the bow has left the string is 21 dB stronger than it would otherwise be, and the note takes two and a half times as long to die away. This is the *halo* of the sārangī: each note is left hanging in the air after it has been played.

It is necessary to be exact about how much of this is a result. Section 4.5 explained that two properties of the resonance strings were assumed: how long they ring, and how strongly they are coupled to the bridge. The first assumption fixes the length of the halo and the second its loudness. The table above is therefore a demonstration of the mechanism under stated assumptions and not a prediction of what a particular instrument does. To show how far the figures depend on the second assumption, the coupling was varied by a factor of four either way:

| Coupling, relative to that adopted | ¼ | ½ | 1 | 2 | 4 |
|---|---|---|---|---|---|
| Resonance strings relative to the bowed string, while bowing (dB) | −22.4 | −16.4 | −10.4 | −4.4 | +1.7 |
| Level one second after the bow is lifted (dB) | −17.8 | −12.2 | −7.0 | −2.7 | +0.6 |
| Time to die away by 60 dB (s) | 4.8 | 6.8 | 6.5 | 6.2 | 6.2 |

The loudness of the halo follows the coupling closely, as it must. Its duration scarcely depends on the coupling once the resonance strings are loud enough to be heard above the dying note of the bowed string; it is fixed by how long the resonance strings themselves ring.

What does not depend on either assumption is *where* the halo lies. Panel (c) of Figure 10 shows that the added sound is greatest between 200 and 400 Hz, falls away on either side, and is negligible above 1600 Hz. That follows from the tuning of the thirty-five strings, which is taken from Bor: their fundamentals lie between 249 and 700 Hz. Since each is tuned to a note of the rāga or of the chromatic scale, the halo is not a general reverberation. It sounds only at those pitches. A note of the rāga leaves a trail; a pitch between the notes leaves none.

Demoucron and Weisser (2012) recorded several sārangīs played with and without their sympathetic strings and describe the effect of those strings as a highly reverberant sound. The present model reproduces that qualitative finding. Their measurements could not be consulted in detail, so no quantitative comparison is offered.

### 7.8 Continuous change of pitch

The sārangī has no fingerboard. The player stops a string by pressing the side of a fingernail against it, and the left hand both slides from one note to the next and articulates notes separately (Bor, ch. 2, p. 30). The continuous glide between notes, *mīṇḍ*, is not an ornament on this instrument but its ordinary way of moving, and is a large part of why its sound is compared to singing.

A phrase in rāga Yaman, Sa Re Ga Ma Pa Ga Re Sa, was rendered on the first string as a single stroke of the bow, with the pitch held on each note and then slid to the next. Figure 11 shows the result.

![Figure 11. A phrase with continuous glides on the sārangī's first string. (a) Spectrogram: every overtone of the bowed string moves together, while the horizontal lines beneath are the resonance strings sounding at their own fixed pitches. (b) The pitch asked for (line) and the pitch produced (points).](../outputs/figures/fig10_gamaka.png)

The bowed string holds its Helmholtz motion through the whole phrase, and the pitch produced follows the pitch asked for: over 159 measurements the median difference is 2.7 cents, and nine in ten are within 23 cents.

The larger differences are confined to the first two notes, which sound 23 to 29 cents flat. This is the flattening under heavy bowing already seen in Section 7.1. It does not persist: from the third note onward the pitch is within a few cents, and when the phrase returns to its opening note at the end that note is 11 cents sharp, not 29 cents flat. The same string at the same pitch and bow force thus sounds at slightly different pitches depending on how it arrived there. A bowed string has memory of this kind, because its motion depends on its own recent past, and the model shows it.

The spectrogram shows something that the numbers do not. As the bowed note glides, its overtones sweep smoothly upward and downward together. Underneath them run steady horizontal lines, which do not move. These are the resonance strings, each sounding at the fixed pitch to which it is tuned, picked out one after another as the gliding note passes through them. It is a direct picture of the selective halo described in Section 7.7.

One limitation of method must be stated. On the instrument the pitch is changed by shortening the string. In the model it is changed by raising the tension, because moving the end of the string smoothly through a fixed grid of points is difficult to do without introducing noise. The two give the same pitch at every instant. They differ in how the stiffness coefficient changes during the glide, and since Section 7.2 shows that a bowed string's overtones are harmonic whatever its stiffness, the difference should be slight; but it was not tested.

### 7.9 The rendered tones compared

One stroke of the bow was rendered on every string of every instrument, at the bowing conditions found in Section 7.3, and the same set of measurements was made on each tone. All eighteen strings gave Helmholtz motion. Seventeen slipped between 0.98 and 1.04 times per period; the second string of the chikārā averaged 1.35, an occasional extra slip in an otherwise regular motion.

Figures 12 and 13 show the first string of each instrument, and Figure 14 compares the measurements.

![Figure 12. Spectrum of the sound of the first string of each instrument while it is bowed. The dots mark the overtones and the dashed line the average rate at which they fall with frequency.](../outputs/figures/fig07_spectra.png)

![Figure 13. Spectrograms of the same seven tones: the attack, the sustained note, and the decay after the bow is lifted at 1.3 s. Darker means louder.](../outputs/figures/fig08_spectrograms.png)

![Figure 14. Measurements on the first string of each instrument, each panel sorted by value.](../outputs/figures/fig11_comparison.png)

| Instrument (first string) | Sounding pitch (Hz) | Spectral centroid (Hz) | Centroid ÷ pitch | Fall of overtones (dB per octave) | Harmonic-to-noise ratio (dB) |
|---|---|---|---|---|---|
| Sārangī | 305.7 | 491 | 1.6 | −14.2 | 22.5 |
| Dilrubā | 195.3 | 731 | 3.8 | −8.4 | 19.7 |
| Esrāj | 147.1 | 630 | 4.3 | −2.9 | 19.4 |
| Sārindā | 440.3 | 1244 | 2.8 | −13.4 | 22.1 |
| Rāvanahatthā | 217.6 | 234 | 1.1 | −10.8 | 20.9 |
| Chikārā | 292.6 | 492 | 1.7 | −10.7 | 21.7 |
| Violin | 146.8 | 299 | 2.0 | −13.9 | 15.0 |

The *spectral centroid* is the average frequency of the sound weighted by its energy, a measure of brightness. The *harmonic-to-noise ratio* compares the part of the sound that repeats exactly from one period to the next with the part that does not.

It would be easy to draw conclusions from this table that it does not support. With seven instruments and one string from each, almost any column produces a ranking that looks like a finding. Each column was therefore examined again over all eighteen strings (Appendix B.4) before anything was concluded from it.

**The harmonic-to-noise ratio does not distinguish the families.** In the table the violin stands out as the least pure, at 15.0 dB against 19 to 23 dB. That is an accident of which string was tabulated. Over all strings the skin-bellied instruments average 20.9 dB and the violin 20.8 dB. What the ratio does follow is pitch: across the eighteen strings its correlation with the logarithm of the pitch is 0.83, and the lowest values belong to the lowest notes of both families.

**The fall of the overtones is steeper for the violin, but by construction.** Over all strings the violin averages −15.7 dB per octave and the skin-bellied instruments −11.0. This reflects the way the violin's body was specified, with resonances that weaken towards high frequencies, and is not an independent finding about violins.

**Brightness shows no pattern that can be trusted.** The ratio of centroid to pitch ranges from 1.0 to 4.3 over the eighteen strings and is not related to pitch (correlation −0.26). It depends on the strengths assigned to the body's resonances, which were set by rule and not measured (Section 4.6). The ranking of the instruments in brightness is therefore not a result.

**The times of decay are assumptions.** They range from 2.2 s to 8.1 s. They are fixed by the damping assigned to each string and to the sympathetic strings, none of which comes from a source.

The conclusion of this section is mostly negative, and is stated as such. The rendered tones are correct in the sense that each is a properly bowed note at the right pitch. The differences *between* them in loudness, brightness and length of decay are consequences of the estimated quantities listed in Section 3.4, and say little about the real instruments. The two contrasts between instruments that the model does support are the structural one of Section 7.6, and the stiffness of the strings in Section 7.4.

### 7.10 Checks on the audio

Whether a synthesised tone *sounds* like a sārangī can be judged only by listening, preferably against recordings of real instruments. That was not within the means of this study, and nothing in this section substitutes for it. What can be established by computation is that each sound file faithfully carries what the model produced. Each of the twenty-one files was therefore tested (Appendix A lists them).

- None is silent, none is clipped, and none has a constant offset.
- The pitch of each of the eighteen single notes is within 28 cents of its target: seventeen are within 14 cents, and the first string of the sārangī is 28 cents flat, the effect discussed in Section 7.1.
- In each, between 96.5 and 100 per cent of the energy lies on the harmonics of the measured pitch.
- Each has the shape of a note: a rise to full level in between 9 and 665 ms, a sustained level while bowed, and a decay after the bow is lifted.

A single file, `demo_all_instruments.wav`, plays the first string of each instrument in turn.

## 8. Discussion

### 8.1 What the model says about these instruments

The question with which this report began was what, physically, lies behind the characteristic sound of the Indian bowed instruments. The results suggest an answer in four parts.

**The bow does the same thing on a sārangī as on a violin.** The string sticks to the hair and slips once in each period, its shape is a travelling kink, and the range of bow force in which this happens narrows towards the bridge by the same law in both instruments. Nothing in the bowing itself distinguishes the two. The difference must lie in what is bowed, and in what the string is attached to.

**What is bowed is a far heavier and stiffer string.** This is the feature of the sārangī that the published descriptions make plain and that a model built on violin habits would miss. Gut of harp and double-bass gauge on a speaking length of 35 cm gives strings ten to more than a hundred times stiffer, in the sense of the coefficient $B$, than those of a violin. Two consequences follow. The first is that such strings are musically usable only because they are bowed: left to vibrate freely their overtones are badly out of tune, and it is the bow that pulls them into an exact harmonic series (Section 7.2). The second is that their stiffness restricts where they can be bowed, the more so the heavier the string (Section 7.4). The heavy bow, the strong pressure and the particular placing of the bow that the instrument demands are, in the model, consequences of its stringing.

**What the string is attached to is a skin and not a board.** A stretched skin has several hundred resonances where a wooden plate of the same size has far fewer, they are not harmonically related, and they are heavily damped. Such a body does not impose a strongly marked character of its own on the sound; it passes on what the string gives it comparatively evenly, with a dense background of its own. Since the string, being bowed, already supplies exact harmonics, the combination is a pure harmonic tone delivered through an even, lossy radiator. That is a plausible mechanical counterpart to the description of the sound as vocal and breathy, though the model cannot prove the connection.

**Around the note there is a halo, tuned to the rāga.** The resonance strings prolong each note, and they do so selectively, at the pitches to which they are tuned and at no others. The spectrogram of Figure 11 shows them picked out one by one as a gliding note passes.

To these may be added the absence of a fingerboard, which makes the continuous glide the instrument's natural way of moving between notes; the model reproduces the glide but adds nothing to the explanation of it.

### 8.2 How far each conclusion is supported

The conclusions of this report are not all equally secure, and it would misrepresent the work to present them as if they were.

| Conclusion | Standing |
|---|---|
| The solver solves its equations correctly | Verified against four exact results (Section 6) |
| A bowed string in the model performs Helmholtz motion | Verified against the ideal motion (7.1) |
| Bowing makes a stiff string's overtones exactly harmonic | Demonstrated by a controlled comparison of the same string plucked and bowed (7.2) |
| A stiff string must be bowed further from the bridge | Demonstrated in the model, consistently across eighteen strings and in a separate experiment; as a statement about real sārangīs it is a prediction, not yet tested (7.4) |
| The least bow force varies as the inverse square of the bow's distance from the bridge (Raman 1920) | Supported: fitted exponents −2.20 and −1.75 (7.5) |
| The greatest bow force varies inversely as that distance (Schelleng 1973) | Only weakly supported: fitted exponents −0.54 and −0.76 (7.5) |
| The least bow force depends on the weight of the string (Schelleng 1973) | Not confirmed: fitted slope −0.10 against a predicted 1; attributed to the fixed bridge of the model (7.3) |
| A skin belly has more, and more closely spaced, resonances than a wooden plate | The direction follows from theory and is confirmed for the membrane; the size of the difference in this report depends on assumptions (7.6) |
| The sympathetic strings give a selective halo | The mechanism and the frequencies involved rest on sourced tuning; the loudness and duration of the halo are assumed (7.7) |
| The model can follow a continuous change of pitch | Demonstrated, with a median error of 2.7 cents (7.8) |
| The instruments differ in brightness, purity and length of decay in the ways the tables show | Not supported: these differences come from estimated quantities (7.9) |
| The rendered sounds resemble the real instruments | Not tested (7.10) |

Two of Raman's four experimental results of 1920 were not examined. His second, on the way the necessary pressure varies with the speed of the bow, could be studied with this model but was not. His third, that the necessary pressure rises at the resonances of the body, cannot be reproduced by a model in which the bridge does not move.

### 8.3 A remark on method

Three things in this work were learned by being wrong first, and are recorded because they would be easy to repeat.

The first version of the sārangī was given strings of about violin thickness, because nothing else came to mind. It bowed easily and produced the expected results. It was also a model of an instrument that does not exist. Only when the strings were taken from Bor's description did the stiffness become large enough to matter, and the two most interesting results of the report, in Sections 7.2 and 7.4, appeared. A model built on plausible guesses will confirm what its maker expected; one built on sources can show something else.

A comparison among seven instruments, one string each, seemed to show that the violin gave the least pure tone. Over all eighteen strings there was no such difference. Small comparisons should be checked against the whole of the data before they are believed.

The loudness of the sympathetic strings was first set by a number that looked reasonable. It made them louder than the string being bowed. Any quantity that cannot be taken from a source should be fixed by a stated rule whose consequence can be checked, not by a number.

## 9. Limitations and further work

**No measurements were made.** The strings and the skin are specified from published sources, but cavity volumes, damping, the strengths of the body's resonances, the coupling of the sympathetic strings and the bowing conditions are estimates (Section 3.4). The single measurement that would remove most of these at once is the response of the bridge of a real sārangī to a known force, which would replace the whole of the assumed body response.

**These instruments are not standardised.** As Bor emphasises, no two sārangīs are alike. Even a model built entirely on measurements would describe one instrument.

**The bridge does not move.** The string is fixed at the bridge and drives the body, but the body does not act back on the string. This is why the dependence of the least bow force on the weight of the string does not appear (Section 7.3), and it means the model cannot produce a wolf note or reproduce Raman's finding that the necessary bow pressure rises at the body's resonances. Replacing the fixed end by one that yields as a real bridge does is the most direct improvement to the model.

**The friction law is simplified.** Friction is taken to depend only on the speed of sliding. In reality it depends also on the temperature of the rosin at the contact, as Woodhouse (2003) showed, and laws of the simple kind are known to produce multiple slipping too readily. This is probably part of the reason why the upper limit of bow force does not follow Schelleng's law (Section 7.5).

**The string moves in one plane and does not twist.** A real string also rotates under the bow, and can vibrate in two directions at once.

**The belly is idealised.** It is treated as a uniform circular membrane. A real belly is irregular in outline, loaded by the bridge, and coupled to the air in the cavity. The response of a skin also changes considerably with humidity (Section 3.3).

**The sympathetic strings are simplified.** They do not act back on the bridge, and the curved *jivārī* bridges over which eleven of them pass on the sārangī, which Raman's work of 1921 shows to enrich their overtones, are not modelled.

**The lowest string of the sārangī is treated as a solid rod of gut.** A twisted string of that gauge is more flexible, so its stiffness is overestimated (Section 7.4).

**The violin body is represented by fifteen resonances only** (Section 7.6).

**Glides are produced by changing tension, not length** (Section 7.8).

**The sounds were not judged by ear or compared with recordings** (Section 7.10).

The work suggests three definite experiments on a real instrument. The first is to record a sārangī string plucked and bowed and compare the overtones; the model predicts a shift of several semitones in the higher overtones when plucked and none when bowed. The second is to observe where on each of the three strings a player places the bow; the model predicts that the heavier strings are bowed further from the bridge. The third is to repeat Raman's measurement of bowing pressure against bow position on a sārangī, which so far as could be found has been done only for the violin family.

## 10. Conclusion

A mathematical model of the Indian bowed stringed instruments has been formulated, solved numerically and verified. It consists of a stiff string driven by friction at the bow, a body made of a stretched skin and an air cavity, and a set of sympathetic strings. The solver conserves energy to the limit of the computer's arithmetic, converges at the theoretical rate, and reproduces the known frequencies of a stiff string. The principal instrument, the sārangī, is specified from the published literature, not from assumption, and every value that had to be estimated is identified as such.

The principal findings are these. The bowed string of the model performs the motion described by Helmholtz and analysed by Raman, with one slip in each period. The bow makes a stiff string harmonic: a sārangī string whose twentieth overtone is nearly four semitones sharp when plucked has all its overtones exactly in tune when bowed, which is what allows such heavy gut strings to be used at all. Stiffness limits where a string can be bowed: the two heavier strings of the sārangī cannot be bowed cleanly where the first string is, and must be bowed further from the bridge. The least bow force giving a clean tone rises as the bow approaches the bridge by the inverse-square law that Raman established by experiment in 1920. A skin belly has several hundred closely spaced, heavily damped resonances, against the few strong resonances of a wooden box. The thirty-five resonance strings of the sārangī give each note a halo confined to the pitches to which they are tuned.

Some expected results did not appear and are reported as such: the predicted dependence of the least bow force on the weight of the string, the predicted law for the greatest bow force, and any trustworthy difference between the instruments in brightness or purity of tone.

The work brings together two strands of Indian knowledge. The instruments, their classification and their tuning come from a tradition of practice and of theory reaching back to the *Nāṭyaśāstra*. The method of analysis was founded in Calcutta in the years around 1918 by C. V. Raman. A numerical model of the present kind is a means of putting to the old instruments the questions that the newer science asks. The answers given here are partial, and their limits have been stated; but they are definite enough to be tested on a real sārangī, and that is the natural next step.

## References

**Indian textual sources**

1. Bharata. *Nāṭyaśāstra*. Chapter 28 on the classification of instruments, the svaras and the śrutis.
2. Śārṅgadeva. *Saṅgīta-Ratnākara* (thirteenth century). *Svarādhyāya*, on the twenty-two śrutis; *Vādyādhyāya*, on instruments.

**C. V. Raman and the Indian tradition of acoustics**

3. Raman, C. V. (1916). On the "wolf-note" in bowed stringed instruments. *Philosophical Magazine*, 32 (190), 391–395.
4. Raman, C. V. (1918). On the mechanical theory of the vibrations of bowed strings and of musical instruments of the violin family, with experimental verification of the results: Part I. *Bulletin of the Indian Association for the Cultivation of Science*, 15, 1–158.
5. Raman, C. V. (1920). Experiments with mechanically-played violins. *Proceedings of the Indian Association for the Cultivation of Science*, 6, 19–36.
6. Raman, C. V., and Kumar, S. (1920). Musical drums with harmonic overtones. *Nature*, 104 (2620), 500.
7. Raman, C. V. (1921). On some Indian stringed instruments. *Proceedings of the Indian Association for the Cultivation of Science*, 7, 29–33.
8. Raman, C. V. (1934). The Indian musical drums. *Proceedings of the Indian Academy of Sciences, Section A*, 1 (3), 179–188.
9. Ramakrishna, B. S., and Sondhi, M. M. (1954). Vibrations of Indian musical drums regarded as composite membranes. *Journal of the Acoustical Society of America*, 26 (4), 523–529.

**The instruments**

10. Bor, J. (1986–87). The Voice of the Sarangi: An illustrated history of bowing in India. *Quarterly Journal of the National Centre for the Performing Arts* (Bombay), 15 (3–4) and 16 (1). Chapter 1, "The sarangi family"; chapter 2, "The classical sarangi".
11. Demoucron, M., and Weisser, S. (2012). Bowed strings and sympathy, from violins to Indian sarangis. *Proceedings of Acoustics 2012*, Nantes, France, April 2012.
12. Jairazbhoy, N. A. (1971). *The Rāgs of North Indian Music: Their Structure and Evolution*. Faber and Faber, London.

**Mechanics of the bowed string**

13. Helmholtz, H. von (1863; fourth edition 1877). *Die Lehre von den Tonempfindungen*. English translation by A. J. Ellis, *On the Sensations of Tone* (1885).
14. Friedlander, F. G. (1953). On the oscillations of a bowed string. *Proceedings of the Cambridge Philosophical Society*, 49 (3), 516–530.
15. Schelleng, J. C. (1973). The bowed string and the player. *Journal of the Acoustical Society of America*, 53 (1), 26–41.
16. McIntyre, M. E., and Woodhouse, J. (1979). On the fundamentals of bowed-string dynamics. *Acustica*, 43 (2), 93–108.
17. Cremer, L. (1984). *The Physics of the Violin*. MIT Press, Cambridge, Massachusetts.
18. Woodhouse, J. (2003). Bowed string simulation using a thermal friction model. *Acta Acustica united with Acustica*, 89, 355–368.
19. Woodhouse, J., and Galluzzo, P. M. (2004). The bowed string as we know it today. *Acta Acustica united with Acustica*, 90 (4), 579–589.

**Numerical methods and general acoustics**

20. Chaigne, A., and Askenfelt, A. (1994). Numerical simulations of piano strings. I. A physical model for a struck string using finite difference methods. *Journal of the Acoustical Society of America*, 95 (2), 1112–1118.
21. Bilbao, S. (2009). *Numerical Sound Synthesis: Finite Difference Schemes and Simulation in Musical Acoustics*. Wiley, Chichester.
22. Fletcher, N. H., and Rossing, T. D. (1998). *The Physics of Musical Instruments*, second edition. Springer, New York.
23. Morse, P. M., and Ingard, K. U. (1968). *Theoretical Acoustics*. McGraw-Hill, New York.

**Material and catalogue data**

24. Lynch-Aird, N., and Woodhouse, J. (2018). Comparison of mechanical properties of natural gut and synthetic polymer harp strings. *Materials*, 11 (11), 2160.
25. Li, G.-Y., Gower, A. L., Destrade, M., and Yun, S.-H. (2022). Non-destructive mapping of stress, strain and stiffness of thin elastically deformed materials. arXiv:2201.01847.
26. IRCAM. Material properties for strings, plates and membranes. *Modalys* documentation, version 3.6. (Density and Young's modulus of catgut and steel.)
27. Camac Harps (2022). String chart for pedal harps: gauges 2022. (Standard gut gauges of the fourth-octave G and fifth-octave B.)
28. String makers' listings for plain-gut double-bass D strings: Aquila, natural gut G and D set (2.80 mm); Conrad Götz, Pfitzner gut D (2.8–2.9 mm).
29. National Music Museum, University of South Dakota. Online catalogue records for an esrāj and a sārindā; Penn Museum, online catalogue record for a dilrubā. Consulted October 2026 through the search index of the museums' online catalogues.

All sources were consulted between 12 and 13 October 2026. References 3 to 9, 14 to 16, 18 to 20 and 24 were checked against repository or publisher records for volume and page numbers. Statements attributed to references 5 and 10 were checked against scans of the original publications.

## Appendix A. Reproducing the work

Everything in this report can be regenerated from the accompanying files. The programs are written in Python and need only the packages NumPy, SciPy and Matplotlib.

```
pip install -r requirements.txt
python scripts/run_all.py
```

The complete run takes about fifteen minutes on a laptop computer working at full performance, and much longer if the computer is in a power-saving mode. The results are fully repeatable: the same commands give the same numbers.

### A.1 The experiments

| Program | Purpose | Section |
|---|---|---|
| `00_parameters.py` | Tables of the śrutis and of every string and body; checks that every string is physically plausible | 2.4, 3 |
| `01_validation.py` | Verification of the solver; the plucked and bowed string compared | 6, 7.2 |
| `02_bow_calibration.py` | Bowing point and bow force for every string | 7.3 |
| `03_helmholtz.py` | Motion of the bowed string | 7.1 |
| `04_schelleng.py` | Regimes against bowing point and bow force | 7.5 |
| `05_body.py` | Resonances of the skin and of the seven bodies | 7.6 |
| `06_synthesis.py` | One note on every string; the measurements compared | 7.9 |
| `07_tarab.py` | Effect of the sympathetic strings | 7.7 |
| `08_gamaka.py` | A phrase with continuous glides | 7.8 |
| `09_stiffness.py` | Effect of bending stiffness on where a string can be bowed | 7.4 |
| `10_audio_check.py` | Checks on the sound files | 7.10 |

### A.2 The model

| File | Contents |
|---|---|
| `src/iks_bowed/shruti.py` | The twenty-two śrutis, the svara positions and the scales of the rāgas |
| `src/iks_bowed/strings.py` | Properties of a string; theory of the stiff string |
| `src/iks_bowed/bow.py` | The friction law and the bow stroke |
| `src/iks_bowed/fdstring.py` | The finite-difference solver for the bowed string |
| `src/iks_bowed/resonators.py` | The skin membrane, the air cavity, the wooden body, the sympathetic strings |
| `src/iks_bowed/instruments.py` | The seven instruments, each value marked as sourced, derived or estimated |
| `src/iks_bowed/calibration.py` | Finding the bowing conditions of each string |
| `src/iks_bowed/synthesis.py` | The complete instrument; production of sound |
| `src/iks_bowed/analysis.py` | Measurement of pitch, regime, spectrum and decay |
| `src/iks_bowed/plots.py` | The figures |

### A.3 The results

| Folder | Contents |
|---|---|
| `outputs/figures/` | The thirteen computed figures of this report |
| `outputs/data/` | The data behind every number quoted, as tables |
| `outputs/audio/` | One sound file for each of the eighteen strings; the sārangī with its resonance strings free and damped; the phrase with glides; and `demo_all_instruments.wav`, which plays the first string of each instrument in turn |

The report itself is produced from the files in `report/sections/` by `python report/make_tables.py` followed by `python report/build_report.py`. The accompanying presentation is produced by `python report/make_slides.py`, which reads every number it shows from `outputs/data/`.

## Appendix B. Data tables

These tables are generated directly from the data files in `outputs/data/`.

### B.1 The strings

| Instrument | String | Material | Pitch (Hz) | Length (mm) | Diameter (mm) | Tension (N) | Stress (MPa) | *Z* (kg/s) | *B* |
|---|---|---|---|---|---|---|---|---|---|
| Sārangī | sur | gut | 311.1 | 350 | 1.68 | 138.8 | 63 | 0.637 | 1.4 × 10⁻³ |
| Sārangī | pancham | gut | 233.3 | 350 | 2.18 | 131.5 | 35 | 0.805 | 4.1 × 10⁻³ |
| Sārangī | kharaj | gut | 155.6 | 350 | 2.80 | 96.4 | 16 | 0.885 | 1.5 × 10⁻² |
| Dilrubā | melody | steel | 196.0 | 700 | 0.30 | 41.8 | 591 | 0.152 | 3.8 × 10⁻⁵ |
| Dilrubā | drone Pa | steel | 294.0 | 448 | 0.30 | 38.5 | 545 | 0.146 | 1.0 × 10⁻⁴ |
| Esrāj | melody | steel | 146.8 | 640 | 0.30 | 19.6 | 277 | 0.104 | 9.8 × 10⁻⁵ |
| Sārindā | first | steel | 440.0 | 330 | 0.30 | 46.8 | 662 | 0.161 | 1.5 × 10⁻⁴ |
| Sārindā | middle | gut | 220.0 | 330 | 1.00 | 21.9 | 28 | 0.151 | 1.2 × 10⁻³ |
| Sārindā | lowest | steel | 165.0 | 330 | 0.45 | 14.8 | 93 | 0.136 | 2.5 × 10⁻³ |
| Rāvanahatthā | melody | steel | 220.0 | 550 | 0.35 | 44.2 | 460 | 0.183 | 1.1 × 10⁻⁴ |
| Rāvanahatthā | drone | gut | 293.7 | 440 | 0.70 | 33.9 | 88 | 0.131 | 1.1 × 10⁻⁴ |
| Chikārā | melody | steel | 293.7 | 300 | 0.28 | 15.0 | 244 | 0.085 | 4.4 × 10⁻⁴ |
| Chikārā | second | steel | 220.2 | 300 | 0.34 | 12.4 | 137 | 0.094 | 1.2 × 10⁻³ |
| Chikārā | third | steel | 146.8 | 300 | 0.42 | 8.4 | 61 | 0.096 | 4.0 × 10⁻³ |
| Violin | Sa (mandra) | wound synthetic | 146.8 | 325 | 0.80 | 42.7 | 85 | 0.448 | 1.2 × 10⁻⁴ |
| Violin | Pa (mandra) | wound synthetic | 220.0 | 325 | 0.70 | 36.6 | 95 | 0.256 | 1.1 × 10⁻⁴ |
| Violin | Sa (madhya) | wound synthetic | 293.7 | 325 | 0.60 | 31.1 | 110 | 0.163 | 1.0 × 10⁻⁴ |
| Violin | Pa (madhya) | steel | 440.0 | 325 | 0.35 | 61.8 | 642 | 0.216 | 2.2 × 10⁻⁴ |

### B.2 The bodies

| Instrument | Body | Belly radius (mm) | Lowest skin resonance (Hz) | Cavity (litres) | Opening (cm²) | Air resonance (Hz) | Resonances below 7 kHz | Sympathetic strings |
|---|---|---|---|---|---|---|---|---|
| Sārangī | membrane | 75.0 | 344.6 | 2.40 | 11.04 | 184.3 | 578 | 35 |
| Dilrubā | membrane | 75.0 | 344.6 | 2.40 | 4.50 | 153.1 | 578 | 18 |
| Esrāj | membrane | 70.0 | 369.3 | 1.80 | 5.00 | 184.0 | 497 | 15 |
| Sārindā | membrane | 70.0 | 369.3 | 1.60 | 7.00 | 207.2 | 497 | 5 |
| Rāvanahatthā | membrane | 55.0 | 470.0 | 0.55 | 2.00 | 235.4 | 304 | 3 |
| Chikārā | membrane | 60.0 | 430.8 | 0.90 | 3.00 | 219.5 | 365 | 0 |
| Violin | wooden corpus | - | - | - | - | - | 15 | 0 |

### B.3 Bowing conditions found by calibration

| Instrument | String | Bowing point β | Helmholtz band (N) | Bow force used (N) | Band width (steps) |
|---|---|---|---|---|---|
| Sārangī | sur | 0.11 | 0.649 – 1.154 | 0.865 | 3 |
| Sārangī | pancham | 0.13 | 0.390 – 0.925 | 0.601 | 4 |
| Sārangī | kharaj | 0.19 | 0.293 – 0.696 | 0.452 | 4 |
| Dilrubā | melody | 0.13 | 0.112 – 0.267 | 0.173 | 4 |
| Dilrubā | drone Pa | 0.13 | 0.061 – 0.192 | 0.108 | 5 |
| Esrāj | melody | 0.13 | 0.055 – 0.131 | 0.085 | 4 |
| Sārindā | first | 0.10 | 0.109 – 0.459 | 0.223 | 6 |
| Sārindā | middle | 0.10 | 0.181 – 0.321 | 0.241 | 3 |
| Sārindā | lowest | 0.12 | 0.102 – 0.181 | 0.136 | 3 |
| Rāvanahatthā | melody | 0.12 | 0.195 – 0.462 | 0.300 | 4 |
| Rāvanahatthā | drone | 0.12 | 0.105 – 0.249 | 0.162 | 4 |
| Chikārā | melody | 0.10 | 0.102 – 0.182 | 0.136 | 3 |
| Chikārā | second | 0.10 | 0.113 – 0.201 | 0.151 | 3 |
| Chikārā | third | 0.18 | 0.064 – 0.151 | 0.098 | 4 |
| Violin | Sa (mandra) | 0.13 | 0.496 – 0.882 | 0.661 | 3 |
| Violin | Pa (mandra) | 0.13 | 0.212 – 0.504 | 0.327 | 4 |
| Violin | Sa (madhya) | 0.13 | 0.135 – 0.321 | 0.208 | 4 |
| Violin | Pa (madhya) | 0.13 | 0.135 – 0.425 | 0.239 | 5 |

### B.4 The rendered tones

| Instrument | String | Target (Hz) | Sounding (Hz) | Regime | Slips per period | Centroid (Hz) | Slope (dB/oct) | HNR (dB) | T₆₀ (s) |
|---|---|---|---|---|---|---|---|---|---|
| Sārangī | sur | 311.1 | 305.7 | helmholtz | 0.98 | 491 | -14.2 | 22.5 | 7.41 |
| Sārangī | pancham | 233.3 | 235.1 | helmholtz | 1.01 | 543 | -12.9 | 21.3 | 2.21 |
| Sārangī | kharaj | 155.6 | 155.5 | helmholtz | 1.01 | 226 | -13.6 | 19.9 | 3.60 |
| Dilrubā | melody | 196.0 | 195.3 | helmholtz | 1.00 | 731 | -8.4 | 19.7 | 5.24 |
| Dilrubā | drone Pa | 294.0 | 294.3 | helmholtz | 1.00 | 389 | -13.7 | 22.7 | 7.29 |
| Esrāj | melody | 146.8 | 147.1 | helmholtz | 0.99 | 630 | -2.9 | 19.4 | 4.69 |
| Sārindā | first | 440.0 | 440.3 | helmholtz | 1.00 | 1244 | -13.4 | 22.1 | 4.01 |
| Sārindā | middle | 220.0 | 219.0 | helmholtz | 1.00 | 259 | -10.0 | 21.1 | 3.65 |
| Sārindā | lowest | 165.0 | 163.7 | helmholtz | 0.99 | 202 | -8.0 | 18.8 | 4.31 |
| Rāvanahatthā | melody | 220.0 | 217.6 | helmholtz | 0.99 | 234 | -10.8 | 20.9 | 8.07 |
| Rāvanahatthā | drone | 293.7 | 293.8 | helmholtz | 1.00 | 456 | -13.3 | 22.4 | 2.64 |
| Chikārā | melody | 293.7 | 292.6 | helmholtz | 0.99 | 492 | -10.7 | 21.7 | 3.51 |
| Chikārā | second | 220.2 | 219.8 | helmholtz | 1.35 | 235 | -10.8 | 20.5 | 3.75 |
| Chikārā | third | 146.8 | 146.0 | helmholtz | 0.99 | 290 | -10.9 | 19.6 | 3.65 |
| Violin | Sa (mandra) | 146.8 | 146.8 | helmholtz | 1.04 | 299 | -13.9 | 15.0 | 5.76 |
| Violin | Pa (mandra) | 220.0 | 219.7 | helmholtz | 1.00 | 269 | -14.1 | 21.3 | 5.69 |
| Violin | Sa (madhya) | 293.7 | 293.9 | helmholtz | 1.00 | 320 | -16.5 | 22.6 | 5.55 |
| Violin | Pa (madhya) | 440.0 | 440.2 | helmholtz | 1.00 | 452 | -18.2 | 24.2 | 5.51 |
