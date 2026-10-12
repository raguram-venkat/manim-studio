import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s18_recap_b")


class S18RecapB(StudioScene):
    def construct(self):
        self.add(G.recap_heading(), G.recap_row(0), G.recap_row(1))
        r2, r3 = G.recap_row(2), G.recap_row(3)

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(r2, shift=RIGHT * 0.6), run_time=1.0)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(r3, shift=RIGHT * 0.6), run_time=1.0)
        G.pad_to(self, 12)
