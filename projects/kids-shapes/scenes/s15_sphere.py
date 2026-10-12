import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s15_sphere")


class S15Sphere(StudioScene):
    def construct(self):
        r = 1.3
        floor_y = -1.9
        floor = K.floor_line(-6.6, -0.4, floor_y - 0.04)
        ball = tag(K.sphere(r, K.PINK), "sphere").move_to(K.pt(-4.6, floor_y + r))
        name = tag(K.txt("SPHERE", 80, K.PINK, bold=True), "label_sphere").move_to(K.pt(2.6, 2.5))
        counts = VGroup(K.txt("0 faces", 52, K.FG, bold=True), K.txt("0 edges", 52, K.FG, bold=True),
                        K.txt("0 corners", 52, K.FG, bold=True))
        counts.arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(K.pt(1.0, 0.2), aligned_edge=LEFT)
        tag(counts, "sphere_counts")
        rolls = K.txt("It rolls!", 52, K.YEL, bold=True).next_to(counts, DOWN, buff=0.45, aligned_edge=LEFT)

        self.play(FadeIn(ball, scale=0.6), Create(floor), run_time=0.8)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.3) for c in counts], lag_ratio=0.6), run_time=1.8)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            d = 2.6
            start = ball.copy()

            def roll(m, a):  # rigid rotation + shift, so the ball never squashes
                x = d * (1 - abs(1 - 2 * a))
                m.become(start.copy().rotate(-x / r).shift(RIGHT * x))

            self.play(UpdateFromAlphaFunc(ball, roll), FadeIn(rolls), run_time=2.0, rate_func=linear)
        self.wait(1.0)
