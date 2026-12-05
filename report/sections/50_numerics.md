## 5. Numerical method

### 5.1 The finite-difference scheme

The string equation cannot be solved by formula once the bow is included, because the friction force depends on the motion it produces. It is solved numerically by the finite-difference method. The string is represented by its displacement at $N+1$ equally spaced points a distance $h$ apart, and time advances in steps of $k = 1/f_s$, where $f_s$ is the number of steps per second. Writing $u_l^n$ for the displacement at point $l$ and time step $n$, the derivatives are replaced by differences:

$$u_{tt} \approx \frac{u_l^{n+1} - 2u_l^n + u_l^{n-1}}{k^2}, \qquad u_{xx} \approx \frac{u_{l+1}^n - 2u_l^n + u_{l-1}^n}{h^2} \equiv (Du^n)_l$$

and the fourth derivative by applying $D$ twice. Substituting into the string equation and solving for the newest value gives an explicit rule for stepping forward in time:

$$(1+\sigma_0 k)\,u^{n+1} = 2u^n - (1-\sigma_0 k)\,u^{n-1} + (\gamma^2 k^2 + 2\sigma_1 k)\,Du^n - \kappa^2 k^2 D^2 u^n - 2\sigma_1 k\,Du^{n-1} + \frac{k^2}{\rho A} f^n$$

Everything on the right is already known, so each step costs only a few arithmetic operations per grid point. The end conditions are imposed by keeping $u$ and $Du$ equal to zero at the two end points.

### 5.2 Stability

An explicit scheme of this kind is stable only if the grid is not too fine for the time step. The condition, found by the standard von Neumann analysis, is

$$h \geq h_{min} = \sqrt{ \tfrac{1}{2} \left[ \gamma^2 k^2 + 4\sigma_1 k + \sqrt{ (\gamma^2 k^2 + 4\sigma_1 k)^2 + 16 \kappa^2 k^2 } \right] }$$

For a flexible string this reduces to the familiar requirement that a wave must not cross more than one grid interval in one time step. Stiffness makes the condition stricter, and for the thick strings of the sārangī it is the stiffness term that decides the grid: at 88 200 steps per second the first string is represented by 71 intervals and the lowest by 59. The grid is always chosen as fine as the condition allows.

### 5.3 The bow

At the bowing point the friction force and the string's velocity must be found together. Let $A$ be the displacement that the bowing point would reach at the next step if the bow exerted no force, and $W$ the weights that spread the bow's force over its width. The sliding speed $v$ then satisfies a single equation in one unknown,

$$g(v) = v + C\,\phi(v) - b = 0, \qquad C = \frac{k\,F_B \sum W^2}{2(1+\sigma_0 k)\,\rho A\,h}, \qquad b = \frac{A - W u^{n-1}}{2k} - v_{bow}$$

Because $\phi$ never exceeds 1 in size, $g$ is negative at $v = b - C$ and positive at $v = b + C$, so a solution always lies between those two values. It is found by Newton's method, starting from the value at the previous time step, which converges in a few iterations at more than 99 per cent of the steps.

At the remaining steps, which occur at the moments of capture and release, the equation has three solutions. This is the ambiguity mentioned in Section 4.2, and it has a physical resolution: the string stays on the branch it is already on for as long as that branch exists. The solver therefore finds all the solutions and keeps the one nearest the previous value of $v$, following McIntyre and Woodhouse (1979).

### 5.4 The body and the sympathetic strings

Each resonance of the body, and each overtone of each sympathetic string, is a standard two-pole digital resonator, defined by its frequency and its $Q$. Because these respond linearly and are driven by the string without acting back on it, they can be applied to the complete bridge-force signal after the string has been simulated, rather than step by step. The arithmetic is identical and the computation is about ten times faster, which is what makes the surveys of Sections 7.3 to 7.5, involving more than a thousand simulations, practical.

The simulations run at 88 200 steps per second and the sound is then reduced to the standard audio rate of 44 100 samples per second.

### 5.5 Classifying the result

Each simulated tone must be assigned to a regime automatically. Three quantities are measured over the steady part of the tone:

- the **pitch**, from the autocorrelation of the bridge force;
- the **periodicity**, the value of the normalised autocorrelation at one period, which is 1 for a perfectly repeating signal;
- the number of **slips per period**, counted from the sliding speed at the bow.

A tone is called *Helmholtz* if it is periodic at the expected pitch with one slip per period, *multiple slipping* if it is periodic but slips more than once per period, and *raucous* if it is not periodic. These correspond to Raman's first type of motion, his higher types, and the irregular motion that results from too much bow pressure. The same classifier is used in every experiment.
