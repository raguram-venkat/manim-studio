import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s09_four_edges")


def glow(scene, sq, *idx, **kw):
    """Flash the given edges of the square (0 bottom, 1 right, 2 top, 3 left)."""
    return [ShowPassingFlash(sq.edges[i].copy().set_stroke(G.FG, 11), time_width=1.0) for i in idx]


class S09FourEdges(StudioScene):
    def construct(self):
        sq, hd, names = G.make_sq(), G.sq_heads(), G.edge_names()
        corner, dx, dy = G.sq_labels()
        self.add(sq, hd, corner, dx, dy, names)  # seamless: identical to the last frame of s08
        tb, tr, tt, tl = (G.term(k) for k in ("bottom", "right", "top", "left"))
        with self.narrate(L[0]):
            self.play(*glow(self, sq, 0), Write(tb), run_time=2)
            self.play(*glow(self, sq, 1), Write(tr), run_time=2)
        with self.narrate(L[1]):
            self.play(*glow(self, sq, 2), Write(tt), run_time=2.5)
            self.play(Indicate(tt[0][0], color=G.BAD), run_time=0.8)
            self.play(*glow(self, sq, 3), Write(tl), run_time=2.5)
            self.play(Indicate(tl[0][0], color=G.BAD), run_time=0.8)
        self.wait(0.5)
