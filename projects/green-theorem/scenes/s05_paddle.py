import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s05_paddle")


class S05Paddle(StudioScene):
    def construct(self):
        field, curve, region, lc, ld = G.picture()
        self.add(region, field, curve, lc, ld)  # seamless: identical to the last frame of s04
        pic = VGroup(region, field, curve, lc, ld)

        wheel = G.paddle("wheel_a")
        center = G.small_pt(G.WHEEL_POS["wheel_a"])
        ring = Circle(radius=0.55, color=G.ORANGE, stroke_width=3).move_to(center)
        expr, word = G.curl_expr(), G.curl_word()

        with self.narrate(L[0]):
            self.play(pic.animate.scale(G.SMALL_K, about_point=ORIGIN).shift(G.SMALL_SHIFT), run_time=1.6)
            self.play(Create(ring), run_time=0.6)
            self.play(GrowFromCenter(wheel), run_time=0.8)
            self.play(FadeOut(ring), run_time=0.5)
        with self.narrate(L[1]) as n:
            turns = max(1, round(n.duration / 2.5))
            self.play(Rotate(wheel, TAU * turns, about_point=center, rate_func=linear), Write(expr),
                      run_time=max(n.duration, 3))
        with self.narrate(L[2]) as n:
            self.play(Rotate(wheel, TAU, about_point=center, rate_func=linear), FadeIn(word, shift=UP * 0.2),
                      run_time=max(n.duration, 1.5))
        self.wait(1)
