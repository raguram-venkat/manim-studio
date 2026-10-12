import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s11_pair_p")


class S11PairP(StudioScene):
    def construct(self):
        sq, hd, names = G.make_sq(), G.sq_heads(), G.edge_names()
        corner, dx, dy = G.sq_labels()
        tb, tt, pq = G.term("bottom"), G.term("top"), G.pair_q()
        self.add(sq, hd, corner, dx, dy, names, tb, pq, tt)  # seamless: identical to the last frame of s10
        pp = G.pair_p()
        with self.narrate(L[0]):
            self.play(ShowPassingFlash(sq.edges[0].copy().set_stroke(G.FG, 11), time_width=1.0),
                      ShowPassingFlash(sq.edges[2].copy().set_stroke(G.FG, 11), time_width=1.0),
                      Indicate(tb, color=G.ORANGE), Indicate(tt, color=G.ORANGE), run_time=3)
        with self.narrate(L[1]):
            self.play(ReplacementTransform(VGroup(tb, tt), pp), run_time=2.5)
        self.wait(1)
