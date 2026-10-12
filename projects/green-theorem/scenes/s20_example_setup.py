import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s20_example_setup")


class S20ExampleSetup(StudioScene):
    def construct(self):
        prob, pc, uc, c1 = G.problem(), G.problem_c(), G.unit_circle(), G.check1()
        with self.narrate(L[0]):
            self.play(Write(prob), run_time=3)
            self.play(FadeIn(pc), run_time=1)
            self.play(Create(uc.circle), FadeIn(uc.heads), run_time=3)
        with self.narrate(L[1]):
            self.play(FadeIn(c1, shift=RIGHT * 0.3), run_time=1.2)
        self.wait(1)
