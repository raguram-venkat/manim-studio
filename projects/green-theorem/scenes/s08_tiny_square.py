import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s08_tiny_square")


class S08TinySquare(StudioScene):
    def construct(self):
        sq, hd, names = G.make_sq(), G.sq_heads(), G.edge_names()
        corner, dx, dy = G.sq_labels()
        with self.narrate(L[0]):
            self.play(Create(sq), run_time=2)
            self.play(FadeIn(corner), FadeIn(dx), FadeIn(dy), run_time=1.5)
        with self.narrate(L[1]):
            self.play(LaggedStart(*[FadeIn(h) for h in hd], lag_ratio=0.5), run_time=2)
            for name in names:
                self.play(FadeIn(name), run_time=0.4)
                self.play(Indicate(name, color=G.FG), run_time=0.6)
        self.wait(1)
