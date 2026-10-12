import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s17_recap_a")


class S17RecapA(StudioScene):
    def construct(self):
        head = G.recap_heading()
        r0, r1 = G.recap_row(0), G.recap_row(1)

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(head), run_time=1.0)
        G.pause(self, 0.5)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(r0, shift=RIGHT * 0.6), run_time=1.0)
        G.pause(self, 0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(FadeIn(r1, shift=RIGHT * 0.6), run_time=1.0)
        G.pad_to(self, 13.6)
        self.clear_caption()  # s18 continues this exact picture
