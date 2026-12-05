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
