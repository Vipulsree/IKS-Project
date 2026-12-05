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
