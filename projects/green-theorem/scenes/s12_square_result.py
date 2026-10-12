import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s12_square_result")


class S12SquareResult(StudioScene):
    def construct(self):
        sq, hd, names = G.make_sq(), G.sq_heads(), G.edge_names()
        corner, dx, dy = G.sq_labels()
        pq, pp = G.pair_q(), G.pair_p()
        self.add(sq, hd, corner, dx, dy, names, pq, pp)  # seamless: identical to the last frame of s11
        res = G.square_result()
        self.wait(0.5)  # the two pair terms are visible for a beat before they merge
        with self.narrate(L[0]):
            self.play(ReplacementTransform(VGroup(pq, pp), res), run_time=2.5)
            self.play(sq.fill.animate.set_fill(G.ORANGE, 0.25), run_time=1.5)
        with self.narrate(L[1]):
            self.wait(1)
        # leave only the square so s13 can continue from it
        self.play(FadeOut(res), FadeOut(corner), FadeOut(dx), FadeOut(dy), FadeOut(names), FadeOut(hd), run_time=1)
