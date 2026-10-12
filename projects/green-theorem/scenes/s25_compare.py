import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s25_compare")


class S25Compare(StudioScene):
    def construct(self):
        left = tag(MathTex(r"2\pi", font_size=110, color=G.ORANGE).move_to(G.pt(-3.3, 0.9)), "green_answer")
        right = tag(MathTex(r"2\pi", font_size=110, color=G.BLUE).move_to(G.pt(3.3, 0.9)), "direct_answer")
        eq = tag(G.txt("= ✓", 80, G.GOOD).move_to(G.pt(0, 0.9)), "equals_check")
        cap_l = G.txt("Green: 1 line", 30, G.MUTED).next_to(left, DOWN, buff=0.5)
        cap_r = G.txt("direct: a page", 30, G.MUTED).next_to(right, DOWN, buff=0.5)
        with self.narrate(L[0]):
            self.play(FadeIn(left, shift=RIGHT * 1.5), FadeIn(right, shift=LEFT * 1.5), run_time=1.2)
            self.play(FadeIn(eq, scale=0.5), run_time=0.8)
        with self.narrate(L[1]):
            self.play(FadeIn(cap_l, shift=UP * 0.2), run_time=1)
            self.play(FadeIn(cap_r, shift=UP * 0.2), run_time=1)
        self.wait(1)
