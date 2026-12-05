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
