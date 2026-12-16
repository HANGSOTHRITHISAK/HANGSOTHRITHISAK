# The figure-eight orbit

The three dots in [my profile](../README.md) have equal mass. Each one feels the gravitational pull of the other two. With just the right starting positions and velocities, they chase one another around the same figure eight, a third of a period apart.

![The three-body figure eight](../assets/orbit-dark.svg)

## From gravity to animation

In units where the gravitational constant and each mass equal one, the acceleration of body $i$ is

$$
\ddot{\mathbf r}_i = \sum_{j \ne i} \frac{\mathbf r_j - \mathbf r_i}{\lVert \mathbf r_j - \mathbf r_i \rVert^3}.
$$

I use the fourth-order Runge–Kutta method to advance all three bodies together. The [generator](generate.py) takes 4,800 steps over one period, saves 240 positions, and checks both the return to the initial state and the one-third-period symmetry.

The SVG uses those positions as keyframes. The dots speed up and slow down with the simulation. The short trails mark recent positions. The stars and dial are decorative. A full orbit lasts 15 seconds on screen, and a reduced-motion setting freezes the scene.

## Reproduce it

Run `python scripts/generate.py` from the repository root with Python 3.9 or later. The script uses only the standard library. Adjust `DURATION`, `ANGLE`, or `THEMES` near the top to change the rendering. The name is stored as two vector outlines in `lettering.json`, drawn from Cormorant Garamond Regular and Italic.

## Further reading

Alain Chenciner and Richard Montgomery (2000). [A remarkable periodic solution of the three-body problem in the case of equal masses](https://annals.math.princeton.edu/articles/12364). *Annals of Mathematics*, 152, 881–901.
