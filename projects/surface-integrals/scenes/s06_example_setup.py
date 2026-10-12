import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s06_example_setup")


class S06ExampleSetup(StudioScene):
    def construct(self):
        problem = G.problem()
        text = G.problem_text(problem)
        dome = G.small_dome()
        param = G.param()
        ranges = G.ranges()
        with self.narrate(L[0]) as n:
            self.play(Write(problem), run_time=1.2)
            self.play(Write(text), FadeIn(dome), run_time=min(2.5, n.duration - 1.2))
        with self.narrate(L[1]) as n:
            self.play(Write(param), run_time=min(5, n.duration))
        with self.narrate(L[2]) as n:
            self.play(Write(ranges), run_time=min(3, n.duration))
        self.wait(1)
