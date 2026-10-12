import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s02_flat_to_curved")


class S02FlatToCurved(StudioScene):
    def construct(self):
        m = G.top_mobs()
        with self.narrate(L[0]) as n:
            self.play(Create(m["flat_grid"], lag_ratio=0.02), run_time=min(3, n.duration - 0.5))
            self.play(FadeIn(m["label_d"]), run_time=0.5)
        with self.narrate(L[1]) as n:
            self.play(FadeIn(m["map_arrow"], shift=RIGHT * 0.3), run_time=1)
            self.play(Create(m["dome"]), Create(m["dome_grid"], lag_ratio=0.02), run_time=min(3, n.duration - 2))
            self.play(FadeIn(m["label_s"]), run_time=0.5)
        with self.narrate(L[2]) as n:
            for iv in (0, 4):  # a big patch near the rim, then a small one near the top
                cell, patch = G.cell_sq(8, iv, fill=0.6, stroke=2.5), G.patch_poly(8, iv)
                self.play(FadeIn(cell), FadeIn(patch), run_time=0.5)
                self.wait(1.2)
                self.play(FadeOut(cell), FadeOut(patch), run_time=0.5)
        self.wait(0.5)
