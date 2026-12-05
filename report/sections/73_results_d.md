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
