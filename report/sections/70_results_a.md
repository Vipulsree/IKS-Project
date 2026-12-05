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
