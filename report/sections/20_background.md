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
