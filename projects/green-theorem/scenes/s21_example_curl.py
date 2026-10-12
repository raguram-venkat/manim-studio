import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s21_example_curl")


class S21ExampleCurl(StudioScene):
    def construct(self):
        prob, pc, uc, c1 = G.problem(), G.problem_c(), G.unit_circle(), G.check1()
        self.add(prob, pc, uc, c1)  # seamless: identical to the last frame of s20
        pq, curl = G.step2_pq(), G.step3_curl()
        self.wait(0.5)
        with self.narrate(L[0]):
            self.play(Indicate(prob, color=G.FG, scale_factor=1.05), Write(pq), run_time=2.5)
        with self.narrate(L[1]) as n:
            self.play(Write(curl), run_time=max(4, n.duration - 1))
        self.wait(1)
