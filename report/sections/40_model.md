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
