# Script

## Audience and goal
ML beginners. They should see gradient descent as "roll downhill in small steps" and understand why the learning rate matters.

## Length
About 30 seconds.

## Story
- Show the update rule w <- w - eta * dL/dw as a real equation.
- Plot a loss curve L(w) = (w - 2)^2 + 0.5. Start at w = -1.5 and take steps with eta = 0.3; show each step as a dot moving along the curve until it settles near the minimum at w = 2.
- Same curve, eta = 1.05: the steps overshoot and bounce outward. Caption: too large a step diverges.

## Must include
- The equation in LaTeX.
- Axes with numbers.

## Avoid
- More than one equation on screen at a time.
