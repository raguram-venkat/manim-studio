import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s08_substitute")


class S08Substitute(StudioScene):
    def construct(self):
        problem = G.problem()
        text = G.problem_text(problem)
        dome, param, ranges, stretch = G.small_dome(), G.param(), G.ranges(), G.stretch()
        self.add(problem, text, dome, param, ranges, stretch)  # seamless: identical to the last frame of s07
        integral = G.integral()
        with self.narrate(L[0]) as n:
            self.play(TransformFromCopy(param[5], integral[3]), TransformFromCopy(stretch[2], integral[4]),
                      TransformFromCopy(ranges, integral[2]), run_time=2)
            self.play(FadeOut(dome), run_time=0.6)
        with self.narrate(L[1]) as n:
            self.play(Write(integral[0]), Write(integral[1]), Write(integral[5]), run_time=min(3, n.duration))
        self.wait(1)
