import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s23_direct_param")


class S23DirectParam(StudioScene):
    def construct(self):
        title, param, diff = G.direct_title(), G.param(), G.differentials()
        with self.narrate(L[0]):
            self.play(Write(title), run_time=1.5)
        with self.narrate(L[1]):
            self.play(Write(param), run_time=2.5)
        with self.narrate(L[2]):
            self.play(Write(diff), run_time=2.5)
        self.wait(1)
