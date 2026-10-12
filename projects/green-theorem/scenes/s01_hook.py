import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s01_hook")


class S01Hook(StudioScene):
    def construct(self):
        title = G.title()
        formula = G.theorem()
        self.play(Write(title), run_time=1.5)
        with self.narrate(L[0]) as n:
            self.play(Write(formula), run_time=max(2.5, n.duration))
        with self.narrate(L[1]):
            self.wait(0.5)
        self.wait(0.5)
