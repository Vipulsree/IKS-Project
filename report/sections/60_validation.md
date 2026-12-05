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
