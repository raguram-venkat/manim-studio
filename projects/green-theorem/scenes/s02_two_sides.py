import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s02_two_sides")


class S02TwoSides(StudioScene):
    def construct(self):
        title, formula = G.title(), G.theorem()
        self.add(title, formula)  # seamless: identical to the last frame of s01
        lhs = tag(txt_label("boundary", G.BLUE).next_to(formula[0], DOWN, buff=0.5), "lhs_label")
        rhs = tag(txt_label("inside", G.ORANGE).next_to(formula[2], DOWN, buff=0.5), "rhs_label")
        with self.narrate(L[0]) as n:
            self.play(formula[0].animate.set_color(G.BLUE), FadeIn(lhs, shift=UP * 0.2), run_time=min(1.5, n.duration))
        with self.narrate(L[1]) as n:
            self.play(formula[2].animate.set_color(G.ORANGE), FadeIn(rhs, shift=UP * 0.2), run_time=min(1.5, n.duration))
        self.wait(1.5)


def txt_label(s, color):
    return G.txt(s, 34, color)
