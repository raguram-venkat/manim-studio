import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, GREEN, ORANGE, PINK, YEL, bar, frac, pt


class S14Order(StudioScene):
    def construct(self):
        L, x0 = 7.0, -4.6
        cols = (PINK, ORANGE, CYAN)
        ys = (2.25, 0.8, -0.65)
        bars = [tag(bar(n, L, 0.85).move_to(pt(x0 + L / 2, y)), bid)
                for n, y, bid in zip((2, 3, 4), ys, ("bar_halves", "bar_thirds", "bar_quarters"))]
        labels = tag(VGroup(*[frac(1, n, c, size=58).move_to(pt(x0 + L + 1.0, y)) for n, c, y in zip((2, 3, 4), cols, ys)]),
                     "bar_labels")
        order = tag(MathTex(r"\frac{1}{2}", ">", r"\frac{1}{3}", ">", r"\frac{1}{4}", font_size=70).move_to(pt(0, -2.0)),
                    "order_label")
        for part, c in zip(order, (PINK, YEL, ORANGE, YEL, CYAN)):
            part.set_color(c).set_stroke(c, width=2)

        with self.narrate("Here are three bars of the same length, cut into equal parts.", caption=True) as n:
            self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.3) for b in bars], lag_ratio=0.3), run_time=1.5)
            self.play(*[b[0].animate.set_fill(c) for b, c in zip(bars, cols)], run_time=0.8)
            self.play(Write(labels), run_time=1.0)
        self.wait(0.6)
        with self.narrate("One half is bigger than one third.", caption=True) as n:
            self.play(Indicate(bars[0][0], scale_factor=1.05, color=PINK), Indicate(bars[1][0], scale_factor=1.05, color=ORANGE),
                      run_time=1.0)
            self.play(Write(order[0:3]), run_time=1.0)
        self.wait(0.6)
        with self.narrate("One third is bigger than one quarter.", caption=True) as n:
            self.play(Indicate(bars[1][0], scale_factor=1.05, color=ORANGE), Indicate(bars[2][0], scale_factor=1.05, color=CYAN),
                      run_time=1.0)
            self.play(Write(order[3:]), run_time=1.0)
        self.wait(2.4)
