# Script

## Audience and goal
A first-year college student who knows double integrals and has just met parametrized surfaces. By the end she
should:
1. Picture a surface integral as "add up f over the surface, weighting each tiny patch by its area".
2. Understand why the area weight is |r_u × r_v| du dv: a tiny rectangle in the (u, v) plane maps to a tiny
   parallelogram on the surface, and the cross product's length is that parallelogram's area.
3. Work one standard example end to end.

Tone: friendly and calm, like an older sibling at the kitchen table (same as the Green's theorem video). Say symbols
in words ("r sub u cross r sub v", "the double integral over D"), never read raw notation.

## Length
About 2 minutes. Fewer ideas, done well, beats squeezing in flux.

## Story

### 1. Hook (about 10 s)
- Title "Surface integrals: adding things up on a curved surface". Narration: "A double integral adds things up over
  a flat region. Today we add things up over a curved surface."

### 2. From flat to curved (about 15 s)
- Left: a flat grid of small squares (a region D in the u, v plane). Right: a dome (upper hemisphere) drawn as a 2D
  projection, covered by the matching curved grid of patches.
- Narration: on the dome the patches aren't all the same size, so we can't just add up f times du dv.

### 3. One tiny patch (about 20 s)
- Zoom on one du × dv rectangle on the left. Arrows show it mapping to a small parallelogram on the dome.
- The two edges of the parallelogram are r_u du and r_v dv (draw them as arrows).
- The parallelogram's area is the length of their cross product: dS = |r_u × r_v| du dv.
- Keep the zoomed patch on screen for the next scene (it should continue seamlessly).

### 4. The formula (about 15 s)
- Continue from the same patch picture. Show the formula: the surface integral of f dS equals the double integral
  over D of f(r(u, v)) times |r_u × r_v| du dv.
- Narration: "Value of f, times the patch's area, added up over every patch."

### 5. Worked example: set-up (about 20 s)
- Problem: the integral of z over the upper unit hemisphere.
- Parametrize with angles: r(φ, θ) = (sin φ cos θ, sin φ sin θ, cos φ), with φ from 0 to π/2 and θ from 0 to 2π.
- State the result of the cross product without the full algebra: |r_φ × r_θ| = sin φ.

### 6. Worked example: compute (about 20 s)
- Substitute: f = z = cos φ, so the integral is the double integral of cos φ sin φ dφ dθ.
- The θ integral gives 2π; the φ integral of sin φ cos φ from 0 to π/2 gives 1/2.
- Answer: 2π × 1/2 = π. Highlight π.

### 7. Sanity check (about 10 s)
- With f = 1 the same recipe gives the hemisphere's area: the integral of sin φ dφ dθ = 2π. Show 2π next to the
  formula for half a sphere's area, 2πr² with r = 1.

### 8. Recap (about 10 s)
- Three lines appear: parametrize; find |r_u × r_v|; integrate f times that over D.
- Narration: "Parametrize, stretch factor, integrate."

## Must include
- dS = |r_u × r_v| du dv, as LaTeX: dS = \left| \mathbf{r}_u \times \mathbf{r}_v \right| \, du \, dv
- The formula: \iint_S f \, dS = \iint_D f(\mathbf{r}(u,v)) \, \left| \mathbf{r}_u \times \mathbf{r}_v \right| \, du \, dv
- The example exactly: \iint_S z \, dS over the upper unit hemisphere = \pi, and the area check 2\pi.
- Scenes 3 → 4 must continue seamlessly (same patch picture).

## Avoid
- 3D camera rotations or ThreeDScene; draw the dome as a flat 2D projection with curved grid lines.
- Flux and vector surface integrals (another video).
- More than one equation being worked on at a time.