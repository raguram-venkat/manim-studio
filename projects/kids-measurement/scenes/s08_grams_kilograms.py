import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s08_grams_kilograms")


class S08GramsKilograms(StudioScene):
    def construct(self):
        pen = tag(G.pencil(4.2, h=0.5).move_to(G.pt(-3.6, 1.2)), "pencil")
        lg = tag(G.keyword("GRAM (g)", G.PINK_, 56).move_to(G.pt(-3.6, -0.4)), "label_g")
        few = G.txt("light: a few g", 34, G.FG).move_to(G.pt(-3.6, -1.4))
        rice = tag(G.rice_bag(2.1, 2.5).move_to(G.pt(3.6, 1.2)), "rice_bag")
        lkg = tag(G.keyword("KILOGRAM (kg)", G.PINK_, 56).move_to(G.pt(3.6, -0.6)), "label_kg")
        many = G.txt("heavy: kg", 34, G.FG).move_to(G.pt(3.6, -1.6))

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(pen, shift=DOWN * 0.3), run_time=0.8)
            self.play(FadeIn(lg, scale=1.3), run_time=0.8)
            self.play(FadeIn(few), run_time=0.6)
        G.pause(self, 0.8)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(rice, shift=DOWN * 0.3), run_time=0.8)
            self.play(FadeIn(lkg, scale=1.3), run_time=0.8)
            self.play(FadeIn(many), run_time=0.6)
        G.pad_to(self, 11)
