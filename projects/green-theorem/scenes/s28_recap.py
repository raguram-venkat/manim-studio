import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s28_recap")


class S28Recap(StudioScene):
    def construct(self):
        formula = G.theorem(colored=True, at=(0, 0.8))
        tagline = tag(G.txt("Spin inside adds up to circulation around the edge.", 36).move_to(G.pt(0, -1.2)), "tagline")
        fit(tagline)
        with self.narrate(L[0]):
            self.play(FadeIn(formula), run_time=1.5)
        with self.narrate(L[1]):
            self.play(Indicate(formula[2], color=G.ORANGE), Indicate(formula[0], color=G.BLUE), run_time=2.5)
        with self.narrate(L[2]):
            self.play(Write(tagline), run_time=3)
        self.wait(1.5)
