import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s13_two_squares")


class S13TwoSquares(StudioScene):
    def construct(self):
        sq = G.make_sq()
        sq.fill.set_fill(G.ORANGE, 0.25)
        self.add(sq)  # seamless: identical to the last frame of s12
        _, right, hd, shared, up, down = G.two_squares()
        with self.narrate(L[0]):
            self.play(sq.animate.shift(G.LEFT_C - G.SQ_C), run_time=1.5)
            self.play(FadeIn(right), run_time=1.2)
            self.play(LaggedStart(*[FadeIn(h) for part in hd for h in part], lag_ratio=0.3), run_time=2)
        with self.narrate(L[1]):
            self.play(FadeIn(shared), run_time=0.8)
            self.play(GrowArrow(up), run_time=1.2)
            self.play(GrowArrow(down), run_time=1.2)
        self.wait(1)
