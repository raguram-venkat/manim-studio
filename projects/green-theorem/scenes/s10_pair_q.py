import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s10_pair_q")


class S10PairQ(StudioScene):
    def construct(self):
        sq, hd, names = G.make_sq(), G.sq_heads(), G.edge_names()
        corner, dx, dy = G.sq_labels()
        tb, tr, tt, tl = (G.term(k) for k in ("bottom", "right", "top", "left"))
        self.add(sq, hd, corner, dx, dy, names, tb, tr, tt, tl)  # seamless: identical to the last frame of s09
        pq = G.pair_q()
        with self.narrate(L[0]):
            self.play(ShowPassingFlash(sq.edges[1].copy().set_stroke(G.FG, 11), time_width=1.0),
                      ShowPassingFlash(sq.edges[3].copy().set_stroke(G.FG, 11), time_width=1.0),
                      Indicate(tr, color=G.ORANGE), Indicate(tl, color=G.ORANGE), run_time=2.5)
        with self.narrate(L[1]):
            self.play(ReplacementTransform(VGroup(tr, tl), pq), run_time=2.5)
        self.wait(1)
