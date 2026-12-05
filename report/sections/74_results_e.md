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
