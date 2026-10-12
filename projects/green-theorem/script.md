# Script

## Audience and goal
A first-year college student who has already seen Green's theorem written down, and can compute line integrals
and double integrals, but does not see WHY the two sides are equal. By the end she should:
1. Picture the left side as "circulation": how much a vector field pushes you along a closed curve.
2. Picture the integrand on the right side, dQ/dx - dP/dy, as "spin per unit area" at each point.
3. Understand the tiny-squares argument: the spin in each tiny square is the circulation around it, the shared
   inner edges cancel, and only the outer boundary survives.
4. Be able to apply it to an exam problem with a short checklist, and avoid the common sign and setup mistakes.

Tone: friendly and calm, like an older sibling explaining it at the kitchen table. Speak symbols in words
("partial Q partial x", "the double integral over D"), never read raw notation.

## Length
About 4 minutes (3-5 is fine; clarity matters more than speed).

## Story

### Part 1: the hook (about 15 s)
- Title: "Green's Theorem: why it works". Show the full formula centered on screen (see Must include).
- Narration: "You've probably seen this formula. Today we'll see why it's true, and then use it on a real problem."
- Highlight the left side in one color (say blue) and the right side in another (say orange). Keep these two
  colors for "boundary / circulation" and "inside / spin" for the whole video.

### Part 2: what the left side means (about 30 s)
- Show a 2D vector field as a grid of small arrows that swirl gently counterclockwise around the middle, so it is
  visibly rotating (the field (x - y, x + y) from the example works well).
- Draw a closed curve C (a smooth blob) in blue, with arrowheads showing it is traversed counterclockwise.
  Shade the region D inside it lightly.
- Move a small dot around C. Wherever the field arrow points along the direction of travel, flash the arrow
  green (helping); where it points against, flash it red (hurting).
- Narration: the line integral of P dx + Q dy adds up, all the way around, how much the field pushes you along
  the curve. This total is called the circulation around C.

### Part 3: what the right side means (about 30 s)
- Zoom into one point inside D. Drop a tiny paddle wheel there and let the field spin it.
- Show the expression dQ/dx - dP/dy in orange next to it. Narration: this measures how strongly the field
  spins things at that point, per unit area. It is called the (scalar) curl.
- Show two more paddle wheels at other points spinning at different speeds, to make the point that the spin
  changes from place to place.
- So the right side adds up the spin at every point inside D.
- Narration for the question: "Why should the total spin inside equal the push around the edge?"

### Part 4: one tiny square (about 40 s)
- Zoom into a single tiny square with sides delta x and delta y, its lower-left corner at (x, y), traversed
  counterclockwise. Label the four edges bottom, right, top, left.
- Show the circulation around it as the sum of four edge contributions:
  - bottom: P(x, y) delta x
  - right:  Q(x + delta x, y) delta y
  - top:    minus P(x, y + delta y) delta x   (we travel leftward, so a minus sign)
  - left:   minus Q(x, y) delta y             (we travel downward, so a minus sign)
- Pair right with left: the difference in Q across the square is about dQ/dx times delta x, so that pair gives
  dQ/dx delta x delta y.
- Pair bottom with top: the difference in P going up is about dP/dy times delta y, with a minus sign, so that
  pair gives minus dP/dy delta x delta y.
- Result on screen: circulation around the tiny square ≈ (dQ/dx - dP/dy) times delta A.
- Narration: "For a tiny square, the circulation around the edge is exactly the spin inside times its area.
  That's Green's theorem for one tiny square."

### Part 5: two squares, shared edge cancels (about 25 s)
- Put two tiny squares side by side, both traversed counterclockwise. Highlight their shared middle edge.
- Show that the left square goes UP along the shared edge and the right square goes DOWN along it, so the two
  contributions are equal and opposite and cancel (flash the shared edge, then fade it out).
- What is left is the circulation around the outer boundary of the combined rectangle.

### Part 6: tile the whole region (about 35 s)
- Back to the blob region D. Fill it with a grid of tiny squares, each with its own small counterclockwise arrow.
- Animate all the inner edges cancelling and fading away, leaving only the outer edge, which hugs the curve C.
- Left of screen: "sum of (spin times area) over all squares". Right of screen: "circulation around the outside".
- Make the grid finer once or twice. Narration: as the squares shrink, the sum becomes the double integral over D,
  and the outer edge becomes the curve C. That is the whole theorem.
- Bring back the full formula, with the blue and orange colors from Part 1.

### Part 7: the recipe for problems (about 25 s)
- A checklist appears one line at a time:
  1. Is C closed, and does it go counterclockwise (region on your left)?
  2. Read off P (the thing next to dx) and Q (the thing next to dy).
  3. Compute dQ/dx - dP/dy.
  4. Integrate that over the region D.

### Part 8: worked example, Green's way (about 35 s)
- Problem on screen: evaluate the line integral of (x - y) dx + (x + y) dy, where C is the unit circle,
  counterclockwise.
- Go through the checklist:
  1. The unit circle is closed and counterclockwise: OK.
  2. P = x - y, Q = x + y.
  3. dQ/dx = 1, dP/dy = -1, so dQ/dx - dP/dy = 1 - (-1) = 2.
  4. Double integral over the unit disk of 2 dA = 2 times the area of the disk = 2 times pi = 2 pi.
- Show the disk being filled in uniformly (constant spin 2 everywhere) as the area is computed.

### Part 9: check it directly (about 35 s)
- Narration: "Let's make sure, by doing the line integral the long way."
- Parametrize: x = cos t, y = sin t, t from 0 to 2 pi. Then dx = -sin t dt, dy = cos t dt.
- Substitute step by step:
  - (cos t - sin t)(-sin t) + (cos t + sin t)(cos t)
  - = -sin t cos t + sin^2 t + cos^2 t + sin t cos t
  - the two sin t cos t terms cancel (strike them out), and sin^2 t + cos^2 t = 1
  - so the integral is the integral from 0 to 2 pi of 1 dt = 2 pi.
- Put both answers side by side, 2 pi = 2 pi, with a check mark.
- Narration: the double integral was one line; the direct way took a page. That is why Green's theorem is useful.

### Part 10: common traps (about 20 s)
- Three short cards:
  1. Clockwise curve: the answer flips sign. (Show the circle arrow reversing and the answer becoming -2 pi.)
  2. Curve not closed: Green's theorem does not apply directly. Close the curve first, then subtract the piece
     you added.
  3. Don't swap P and Q: it is dQ/dx minus dP/dy, in that order.

### Part 11: recap (about 15 s)
- Return to the formula with its two colors.
- One line on screen: "Spin inside adds up to circulation around the edge."
- Narration: tiny squares, inner edges cancel, only the boundary survives.

## Must include
- The theorem (LaTeX):
  \oint_C P\,dx + Q\,dy = \iint_D \left( \frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y} \right) dA
- Tiny square result (LaTeX):
  \text{circulation} \approx \left( \frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y} \right) \Delta A
- The worked example exactly: \oint_C (x - y)\,dx + (x + y)\,dy, C = unit circle counterclockwise, answer 2\pi,
  computed both with Green's theorem and directly with x = cos t, y = sin t.
- The 4-step checklist from Part 7.
- The three traps from Part 10.
- Consistent colors: blue for the boundary / circulation side, orange for the inside / spin side.

## Avoid
- Formal epsilon-delta rigor, Stokes'
 theorem, or surface integrals (those get their own video).
- Long walls of text; at most one equation being worked on at a time.
- Reading LaTeX aloud literally ("backslash frac"). Speak it naturally.
- Hard cuts in the middle of the tiny-squares argument (Parts 4-6 should feel like one continuous picture).