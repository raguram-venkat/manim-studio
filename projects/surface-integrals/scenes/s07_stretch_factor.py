import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s07_stretch_factor")


class S07StretchFactor(StudioScene):
    def construct(self):
        problem = G.problem()
        text = G.problem_text(problem)
        dome, param, ranges = G.small_dome(), G.param(), G.ranges()
        self.add(problem, text, dome, param, ranges)  # seamless: identical to the last frame of s06
        stretch = G.stretch()
        with self.narrate(L[0]) as n:
            self.play(Write(stretch), run_time=2.2)
            self.play(Indicate(stretch[2], color=G.ORANGE, scale_factor=1.3), run_time=1.1)
        self.wait(1)
