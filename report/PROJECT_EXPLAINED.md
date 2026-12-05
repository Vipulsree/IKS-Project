---
title: Understanding the Project
subtitle: A plain-language guide to "Mathematical Modelling and Investigation of the Vibration and Sound Characteristics of Indian Bowed Stringed Musical Instruments"
fields:
footer: Read this before the report. It assumes no background in acoustics.
---

## 1. The project in one minute

Indian bowed instruments such as the sārangī sound different from a violin. This project asks **why**, and answers with a computer model instead of a laboratory.

We wrote down the physics of a bowed string as equations, wrote a program that solves those equations step by step, checked that the program is correct, and then used it as a virtual instrument on which we could run experiments: bow it harder, bow it nearer the bridge, pluck it instead of bowing it, switch its extra strings on and off.

The three sentences to remember:

1. **A sārangī is bowed the same way as a violin, but what is bowed is very different**: thick gut strings, a goat-skin belly instead of a wooden top, and thirty-five extra strings that ring in sympathy.
2. **The bow tunes the string.** The sārangī's thick strings would be badly out of tune with themselves if plucked. Bowing forces their overtones into perfect tune.
3. **A law found by C. V. Raman in 1920 comes out of our model.** The nearer the bridge you bow, the harder you must press, and the pressure needed rises as the inverse square of the distance.

## 2. The ideas you need, one at a time

### 2.1 Sound, pitch and frequency

Sound is a rapid to-and-fro motion of the air. How many times per second it repeats is the **frequency**, measured in hertz (Hz). We hear frequency as **pitch**: 311 Hz, the note D-sharp, is the pitch of the sārangī's first string in this project.

Two notes an **octave** apart have frequencies in the ratio 2 to 1. Small differences in pitch are measured in **cents**: 100 cents is one semitone (one step on a keyboard), 1200 cents is an octave. A trained ear notices about 5 cents.

### 2.2 Overtones, harmonics and tone colour

A string never vibrates at one frequency only. Along with its main frequency (the **fundamental**) it produces a series of higher ones called **overtones**. The mix of overtones is what makes a sārangī sound different from a flute playing the same note. That quality is called **timbre** or tone colour.

If the overtones are exactly 2, 3, 4, 5… times the fundamental, they are called **harmonics** and the note sounds clear and in tune with itself. If they are slightly off those values, the string is **inharmonic** and sounds dull or bell-like.

### 2.3 How a bow makes a string sound

Bow hair is coated with rosin, which is sticky. As the bow moves, the string **sticks** to the hair and is dragged sideways. The string's tension pulls back harder and harder until the string breaks free and **slips** back. Then it is caught again. This catch-and-release happens hundreds of times a second, once for every vibration of the string. It is called **stick-slip** motion.

Why it works: rosin grips strongly when the string is barely sliding and weakly when it slides fast. The same thing makes a wet finger sing on the rim of a glass, and makes a door hinge squeak.

### 2.4 Helmholtz motion

When a string is bowed properly it does not look like a smooth wave. It forms **two straight lines joined at a sharp corner**, and that corner races round and round the string, once per vibration. Each time the corner passes the bow, it knocks the string loose (slip); the rest of the time the string rides along with the bow (stick). This is called **Helmholtz motion**, after the scientist who first saw it, and it is the "correct" way for a bowed string to vibrate. C. V. Raman worked out its mathematics in 1918.

### 2.5 Three things a player controls

- **Bow force**: how hard the bow presses.
- **Bow speed**: how fast it is drawn.
- **Bowing point**: how far the bow is from the bridge. We write this as **β** (beta), the distance from the bridge divided by the length of the string. β = 0.11 means the bow is 11 per cent of the way along the string.

A string gives a proper note only inside a limited range of bow force. Too little force and it whistles or squeaks (the string slips several times per vibration — "multiple slipping"). Too much and it crunches ("raucous" motion). The range in between gets narrower as you bow closer to the bridge.

### 2.6 Stiffness

A real string is not perfectly floppy; it resists bending, like a thin rod. A thick, short string is stiffer than a thin, long one. Stiffness is what makes overtones go out of tune. We measure it by a number called **B**, the **inharmonicity coefficient**. Bigger B means more out of tune.

- Violin strings: B is about 0.0001.
- Sārangī strings: B is 0.0014, 0.0041 and 0.015 — ten to more than a hundred times bigger.

This single fact drives two of our main results.

### 2.7 Resonance, and the job of the body

A string by itself is almost silent, because it is too thin to push much air. It needs a **body** to turn its vibration into sound. A body has **resonances**: particular frequencies at which it vibrates easily, like a swing that goes high only if you push at the right rhythm.

- A **violin** has a wooden box with a small number of strong resonances.
- A **sārangī** has a **goat skin** stretched over a hollowed block of wood. A stretched skin (a **membrane**) has hundreds of resonances, close together and quickly damped.

**Damping** means how quickly a vibration dies away. Skin is heavily damped: tap it and the sound stops almost at once. Wood rings longer.

### 2.8 Sympathetic strings

The sārangī has thirty-five thin metal strings that are never bowed. They run underneath the three playing strings. When a played note matches the pitch of one of them, that string starts to vibrate by itself, picking up the motion through the bridge, and keeps ringing after the note stops. This is called **sympathetic vibration**, and the strings are called **tarab**. The effect is a shimmering after-sound, which we call the **halo**.

### 2.9 Śruti, svara and rāga

Indian music theory divides the octave into twenty-two small steps called **śrutis**. The seven notes Sa Re Ga Ma Pa Dha Ni are **svaras**. A **rāga** is a set of notes with rules for using them; this project uses rāga **Yaman**.

Why it matters here: the sympathetic strings are tuned to the notes of the rāga, so we need exact frequencies for those notes. We take them from the standard table of twenty-two śrutis, in which every note is a simple fraction of Sa (Pa is 3/2, Ga is 5/4, and so on). This is called **just intonation**, and it differs slightly from the tuning of a keyboard.

### 2.10 What "mathematical model" and "simulation" mean

A **mathematical model** is a set of equations that describe how something behaves. Ours says, for each tiny piece of the string: mass times acceleration equals the forces on it (tension, stiffness, friction of the bow, air resistance). This is an equation involving rates of change in both space and time, called a **partial differential equation**.

Such an equation cannot be solved with pencil and paper once the bow is included. So we solve it **numerically**:

- Imagine the string as about 70 beads in a row.
- Imagine time as a film, with 88 200 frames per second.
- For each frame, the program works out where every bead goes next from where it is now and where it was a moment ago.

This is the **finite-difference method**. Running it is called a **simulation**.

### 2.11 Why we had to check the program

A program can run without errors and still give wrong answers. So before trusting it we tested it on problems whose answers are known exactly. This is called **verification**. It is the reason an examiner should believe our results.

## 3. What we did, step by step

The project is a chain of eleven computer experiments. For each one: the question, what we did, and what we found.

| No. | Question | What we did | What we found |
|---|---|---|---|
| 0 | What are the instruments made of? | Collected published data on the sārangī and the others; tabulated every string | The sārangī's three gut strings are 1.68, 2.18 and 2.80 mm thick on a 35 cm length, and pull with 367 N in total |
| 1 | Is the program correct? | Four tests against exact answers | Yes. Energy is conserved to 8 parts in 10¹⁵; accuracy improves at the predicted rate |
| 2 | How hard must each string be bowed? | Tried sixteen bow forces on each of the eighteen strings | Every string has a workable range; the sārangī needs about ten times the force of the lighter instruments |
| 3 | Does the bowed string move as it should? | Looked at the motion at the bow | Yes: one slip per vibration (1.03 measured), string travels with the bow in between |
| 4 | Does Raman's 1920 law hold? | Mapped good and bad tones over many bowing points and forces | Yes for the lower limit: exponents −2.20 and −1.75, against Raman's −2 |
| 5 | How does a skin belly differ from a wooden box? | Computed the resonances of each body | The skin has 577 resonances below 7 kHz and responds far more evenly |
| 6 | How do the instruments' notes compare? | Rendered one note on every string | All eighteen gave a proper bowed note; differences in brightness cannot be trusted |
| 7 | What do the sympathetic strings do? | Rendered the same note with them free and damped | They prolong the note, at the pitches they are tuned to |
| 8 | Can the model slide between notes? | Rendered a phrase in rāga Yaman as one bow stroke | Yes; pitch follows to within 2.7 cents (median) |
| 9 | What does string stiffness do to bowing? | Varied stiffness and bowing point | Stiff strings cannot be bowed near the bridge; they must be bowed further out |
| 10 | Are the sound files sound? | Tested every file | None clipped or silent; all at the right pitch |

## 4. The results to remember

### Result 1 — The program is correct

With friction and the bow switched off, a vibrating string should keep its energy for ever. In our program the energy changed by 8 parts in 1 000 000 000 000 000 over 6000 steps. That is as exact as a computer can be.

*Figure in the report: Figure 3.*

### Result 2 — The bow tunes the string (the most important result)

We took the sārangī's first string and did two things to it in the computer.

- **Plucked** it and let it ring. Its 20th overtone was **368 cents sharp** — nearly four semitones out of tune. Theory says 376. So the thick string really is badly inharmonic.
- **Bowed** it. Its 20th overtone was **0 cents** out. Every overtone was a perfect harmonic.

**Why?** A plucked string is left alone, so each overtone rings at its own natural (out-of-tune) frequency. A bowed string is not left alone: the bow forces the whole motion to repeat exactly, once per trip of the corner. Anything that repeats exactly is made of perfect harmonics. That is a mathematical fact (Fourier's theorem).

**Why it matters for the sārangī:** its makers use gut strings as thick as harp and double-bass strings. Plucked, they would be useless. They work *because* the instrument is bowed.

*Figure 3, panel (d).*

### Result 3 — Heavy strings must be bowed further from the bridge

When we used the real string thicknesses, the two heavier sārangī strings refused to give a clean note at the usual bowing point. Moving the bow away from the bridge fixed it.

Across all eighteen strings the pattern was exact: the four stiffest strings (B of 0.0025 or more) all needed the bow moved, and the other fourteen (B of 0.0014 or less) did not.

On the sārangī the bowing points came out as β = 0.11 for the first string, 0.13 for the middle string and 0.19 for the lowest.

**Why?** Bowing depends on that sharp corner. A stiff string cannot make a sharp corner; the corner is rounded. Near the bridge there is not enough room for a rounded corner to do its job. Further out there is.

**How to say it honestly:** this is a *prediction* of the model. We have not checked it on a real sārangī.

*Figures 5 and 6.*

### Result 4 — Raman's inverse-square law

In 1920 C. V. Raman built a machine that bowed a violin and measured the pressure needed. He found that the pressure rises as the inverse square of the bow's distance from the bridge: bow at half the distance and you need four times the pressure.

We tested this in the model. If force is proportional to β raised to a power *p*, Raman's law says *p* = −2. We got **−2.20** for the sārangī string and **−1.75** for the violin string. That is agreement.

The diagram that shows this (good notes in the middle, squeaks below, crunches above) is called a **Schelleng diagram**, after the American who derived the law mathematically in 1973. Raman found it by experiment 53 years earlier.

*Figure 7.*

### Result 5 — A skin is not a wooden box

The sārangī's goat-skin belly has **577 resonances** below 7 kHz, packed close together and dying away in about 5 thousandths of a second. They overlap so much that the skin responds to all notes fairly equally (it varies by 5 to 8 dB). A violin body, with a few strong separate resonances, favours some notes over others (13 dB).

So a skin belly passes on what the string gives it without adding much character of its own.

**How to say it honestly:** the *direction* of this difference is physics. The exact numbers depend on assumptions we made, and our violin model is deliberately simple (only fifteen resonances).

*Figures 8 and 9.*

### Result 6 — The halo

With the thirty-five sympathetic strings free, one second after the bow leaves the string the sound is **21 dB stronger** than with them damped, and the note takes **6.5 s instead of 2.5 s** to die away.

**How to say it honestly:** how loud and how long the halo is depends on two values we had to assume. What does not depend on any assumption is *which pitches* ring: only the notes the strings are tuned to.

*Figure 10; and look at Figure 11, where the sympathetic strings appear as steady horizontal lines under a sliding note.*

## 5. What did not work, and how to talk about it

An examiner will respect these more than a report that claims everything worked.

- **The upper limit of bow force.** Theory says it should fall as 1/β (power −1). We got −0.54 and −0.76. Probable cause: our friction formula is a simplified one.
- **Heavier strings needing proportionally more force.** Theory predicts it; our model shows no such trend (slope −0.10 instead of 1). Cause: in our model the bridge cannot move, and that part of the theory depends on the bridge moving.
- **Which instrument is brightest.** The model gives a ranking, but it depends on values we estimated, so we do not claim it.
- **Does it sound like a real sārangī?** Not tested. That needs listening and comparison with recordings.

A good sentence to use: *"We separated what the model shows from what we assumed, and we report both."*

## 6. Where the numbers came from

This is the question most likely to be asked. The honest answer has three parts.

**Taken from published sources:**

- The sārangī's size, wall thickness, sound hole, skin, the number and material of its strings, their thickness and their tuning — from Joep Bor, *The Voice of the Sarangi* (1986–87), the standard scholarly work on the instrument.
- The density of gut — measured by Lynch-Aird and Woodhouse (2018).
- The thickness, density and tension of goat skin — measured by Li and others (2022), on a drum.

**Calculated from those:** string tension, stiffness, the skin's resonances.

**Estimated by us (no source found):** the volume of air inside each body, how quickly vibrations die away, how loud each resonance is, how strongly the sympathetic strings respond, and the speed of the bow.

No measurements were made by us. We say so in the report.

## 7. Likely questions, with answers

**Q1. What is your project in one sentence?**
We built and verified a computer model of Indian bowed instruments and used it to find out which physical features are responsible for their sound.

**Q2. Why is this an Indian Knowledge Systems project?**
For three reasons. The instruments are Indian and are classified by the *Nāṭyaśāstra* as *tata vādya*. The tuning uses the twenty-two śrutis of the Indian tradition. And the physics of bowed strings was founded by C. V. Raman in Calcutta between 1916 and 1921; one of our main results confirms a law he discovered.

**Q3. What is Helmholtz motion?**
The motion of a properly bowed string: two straight segments joined at a corner that travels round the string once per vibration. The string sticks to the bow most of the time and slips once per cycle.

**Q4. What equation did you solve?**
The equation of a stiff, damped string: mass times acceleration equals the tension force, minus the bending-stiffness force, minus damping, plus the friction force from the bow. It is a partial differential equation, fourth order in space.

**Q5. How did you solve it?**
By the finite-difference method. The string is divided into about 70 points and time into steps of 1/88 200 second. At each step the new position of each point is calculated from the previous two steps.

**Q6. How do you know your program is right?**
Four checks against exact results: energy is conserved to 8 parts in 10¹⁵; the error falls as the square of the grid spacing, as the theory of the method predicts; the program's frequencies match the method's own formula to 1 part in 10⁷; and the overtones of a plucked stiff string match the textbook formula.

**Q7. What is the most important result?**
That bowing makes a stiff string harmonic. The same sārangī string has its 20th overtone 368 cents sharp when plucked and exactly in tune when bowed.

**Q8. Why does bowing make the overtones harmonic?**
Because the bow forces the motion to repeat exactly every cycle, and any exactly repeating motion consists only of whole-number multiples of its basic frequency.

**Q9. What did Raman contribute?**
He explained the wolf note (1916), published the mechanical theory of bowed strings (1918), built a mechanical violin player and measured how bowing pressure depends on bow position and speed (1920), studied the curved bridges of the tānpūrā and vīṇā (1921), and showed that Indian drums produce harmonic overtones.

**Q10. What is Raman's law that you tested?**
That the bowing pressure needed varies inversely as the square of the distance of the bow from the bridge. We found exponents of −2.20 and −1.75; the law says −2.

**Q11. What is a Schelleng diagram?**
A map with bowing position on one axis and bow force on the other, showing where a string gives a good note. The good region is a wedge that narrows towards the bridge.

**Q12. What is inharmonicity?**
The amount by which a string's overtones are sharper than exact harmonics, caused by bending stiffness. It is measured by the coefficient B, which grows with the fourth power of the string's thickness.

**Q13. Why are the sārangī's strings so stiff?**
They are plain gut, as thick as harp and double-bass strings (1.7 to 2.8 mm), on a speaking length of only 35 cm. Thick and short means stiff.

**Q14. What did you find about stiff strings?**
They cannot be bowed cleanly close to the bridge. In our model every string with B above about 0.002 needed the bow moved further from the bridge.

**Q15. How is a sārangī's body different from a violin's?**
The sārangī has a stretched goat skin instead of a wooden plate. A skin has many more resonances, closely spaced and heavily damped, so it responds more evenly across notes.

**Q16. What are the sympathetic strings for?**
They ring by themselves when a played note matches their tuning and continue after the note ends, giving the halo. There are thirty-five on the sārangī, in groups of fifteen, nine and eleven.

**Q17. How are the sympathetic strings tuned?**
According to Bor: fifteen in semitones, nine to the scale of the rāga, and eleven to chosen notes of the rāga.

**Q18. What are śrutis?**
The twenty-two small steps into which the Indian tradition divides the octave. In the standard reconstruction they come in only three sizes: about 22, 71 and 90 cents.

**Q19. Did you take any measurements?**
No. The instrument data come from published sources where available and are otherwise estimated, and the report marks which is which.

**Q20. What are the limitations?**
The bridge is fixed, so the body cannot react on the string; the friction formula is simplified; the skin is treated as a perfect circle; some values are estimates; and the sounds were not compared with real recordings.

**Q21. Which results are you least sure of?**
The differences between instruments in brightness and decay, because they depend on estimated values. We say so in the report.

**Q22. Which results are you most sure of?**
The correctness of the solver, the Helmholtz motion, the effect of bowing on the overtones, and the inverse-square law for the minimum bow force.

**Q23. What would you do next?**
Measure a real sārangī: record a string plucked and bowed to check Result 2, observe where players bow each string to check Result 3, and measure how the bridge responds to a force so that the body need no longer be estimated.

**Q24. What software did you use?**
Python, with the NumPy, SciPy and Matplotlib libraries. All the code was written for this project.

**Q25. Can the results be reproduced?**
Yes. One command, `python scripts/run_all.py`, regenerates every figure, table and sound file, and gives the same numbers every time. It takes about fifteen minutes with the laptop in performance mode (much longer in silent or battery-saving mode).

## 8. Words used in the report

| Word | Meaning |
|---|---|
| Amplitude | The size of a vibration |
| Autocorrelation | A way of measuring how exactly a signal repeats itself |
| Bessel function | The mathematical function that gives the resonances of a circular drum skin |
| β (beta) | Bow's distance from the bridge, as a fraction of string length |
| Bow force | How hard the bow presses on the string |
| Bridge | The piece that carries the strings and passes their vibration to the body |
| Cent | One hundredth of a semitone |
| Damping | How quickly a vibration dies away |
| Decibel (dB) | A unit for comparing loudness; 20 dB is ten times the amplitude |
| Finite-difference method | Solving an equation by dividing space and time into small steps |
| Frequency | Number of vibrations per second, in hertz (Hz) |
| Fundamental | The lowest and main frequency of a note |
| Harmonic | An overtone at exactly 2, 3, 4… times the fundamental |
| Helmholtz motion | The corner-travelling motion of a properly bowed string |
| Helmholtz resonance | The resonance of air in a container with an opening, like a bottle |
| Inharmonicity | Overtones being out of tune with exact harmonics; measured by B |
| Jivārī | A broad curved bridge that makes a string buzz richly |
| Membrane | A stretched skin |
| Mīṇḍ | A continuous slide from one note to another |
| Overtone | Any frequency a string produces above its fundamental |
| Q (quality factor) | How sharply tuned a resonance is, and how long it rings |
| Rāga | A melodic framework of Indian music |
| Raucous | The harsh, irregular sound of too much bow force |
| Regime | A type of string motion: Helmholtz, multiple slipping, or raucous |
| Resonance | A frequency at which something vibrates especially easily |
| Simulation | Running a mathematical model on a computer |
| Spectrogram | A picture of how the frequencies in a sound change with time |
| Spectrum | The strengths of the different frequencies in a sound |
| Stick-slip | The catch-and-release action of the bow on the string |
| Sympathetic string | A string that vibrates without being played, in response to another |
| Śruti | One of the twenty-two small divisions of the octave |
| Svara | A note: Sa, Re, Ga, Ma, Pa, Dha, Ni |
| T₆₀ | The time a sound takes to fall by 60 dB (to one thousandth) |
| Tarab | The sympathetic strings of the sārangī |
| Tata vādya | Stringed instruments, in the classification of the *Nāṭyaśāstra* |
| Timbre | Tone colour; what makes instruments sound different on the same note |
| Verification | Testing that a program solves its equations correctly |
| Wave impedance (Z) | How hard a string is to move; heavier, tighter strings have more |
| Wolf note | An unstable, stuttering note caused by a strong body resonance |

## 9. The presentation

The slide deck is `report/IKS_Project_Presentation.pptx`. It has nineteen slides and takes fifteen to twenty minutes to present. Every slide has **speaker notes** saying what to say: in PowerPoint they appear under the slide in the normal view, and in Presenter View during the show.

- **Slide 1** names both of you, with your USNs, department and college, exactly as the report's title page does. Only the guide's name is still a placeholder, [Guide's name]: type it in before presenting.
- **Slides 14, 15 and 16** have a small speaker icon. Click it during the slide show to play that sound file; clicking anywhere else moves on as usual.
- Every number on the slides is read from the program's output files, so the slides agree with the report.

If you are given only five minutes, show these six slides:

**Slide 2 — The question.** *"Both the sārangī and the violin are bowed. Why do they sound so different? We answered with a computer model."*

**Slide 6 — The model.** *"A bow drives a string. The string drives a body, which for the sārangī is a goat skin. The body also sets thirty-five extra strings ringing. We wrote the physics of each as equations and solved them on a computer."*

**Slide 8 — The program is correct.** *"Before using it we tested it. Energy is conserved to 8 parts in 10¹⁵. The error falls at exactly the rate the theory predicts."*

**Slide 10 — The bow tunes the string.** *"The sārangī's strings are as thick as double-bass strings. Plucked, the 20th overtone is 368 cents sharp. Bowed, it is perfectly in tune. The bow forces the overtones into tune. That is why such thick strings can be used."*

**Slide 12 — Raman's law.** *"In 1920 C. V. Raman found that the bowing pressure rises as the inverse square of the distance from the bridge. Our model gives exponents of −2.20 and −1.75. Raman measured −2."*

**Slide 19 — What we learned.** *"The sound of the sārangī comes from three things: very stiff strings made usable by the bow, a skin belly that responds evenly, and sympathetic strings that leave a halo. Our instrument data come from published sources; we made no measurements, and we have marked every estimate. The next step is to test these predictions on a real instrument."*

Then go back to slide 16 and play the sound of all seven instruments.

## 10. Before you submit

Only four things need you.

1. **Add your guide's name to the title page.** Your names, USNs, department and college are already on it; the line *Guided by* is left blank. Either give the name so that the documents can be rebuilt with it, or open `IKS_Project_Report.docx` and type it in. When Word opens the file it will ask whether to update the fields in the document; answer **Yes**, and the table of contents fills itself in. Add any certificate or declaration page your college requires, then use *Save As → PDF*. (Or print `IKS_Project_Report.pdf` as it is and write the guide's name in by hand.)
2. **Listen to the sound files** in `outputs/audio/` once, so that you can describe them if asked.
3. **Read Sections 1, 7 and 8 of the report**, and this guide. Those are the parts you will be asked about.
4. **Put your guide's name on the first slide** of `IKS_Project_Presentation.pptx` (your names are already there), and read the speaker notes once.
