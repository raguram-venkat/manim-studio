import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s06_spin_varies")


class S06SpinVaries(StudioScene):
    def construct(self):
        field, curve, region, lc, ld = G.picture()
        for m in (region, field, curve, lc, ld):
            G.to_small(m)
        wheel_a, expr, word = G.paddle("wheel_a"), G.curl_expr(), G.curl_word()
        self.add(region, field, curve, lc, ld, wheel_a, expr, word)  # seamless: identical to the last frame of s05

        wheel_b, wheel_c = G.paddle("wheel_b"), G.paddle("wheel_c")
        spin = lambda w, turns, t: Rotate(w, TAU * turns, about_point=w.get_center(), rate_func=linear, run_time=t)
        with self.narrate(L[0]) as n:
            self.play(GrowFromCenter(wheel_b), GrowFromCenter(wheel_c), run_time=0.8)
            t = max(n.duration - 0.8, 2.5)
            self.play(spin(wheel_a, 1, t), spin(wheel_b, 3, t), spin(wheel_c, 0.5, t))
        double = G.tag(MathTex(r"\iint_D \left( \frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y} \right) dA",
                               font_size=44, color=G.ORANGE), "double_integral")
        fit(double, max_width=6.4).move_to(expr)
        with self.narrate(L[1]) as n:
            self.play(region.animate.set_fill(G.ORANGE, 0.32), ReplacementTransform(expr, double),
                      spin(wheel_a, 1, n.duration), spin(wheel_b, 2, n.duration), spin(wheel_c, 1, n.duration))
        self.play(region.animate.set_fill(G.ORANGE, 0.14), run_time=1)
        self.wait(1)
