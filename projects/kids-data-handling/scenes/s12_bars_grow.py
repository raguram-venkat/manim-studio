import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s12_bars_grow"
L = G.lines(SID)


class S12BarsGrow(StudioScene):
    def construct(self):
        title = tag(G.big_label("BAR GRAPH", "votes for each fruit", G.YEL, size=46, sub_size=30).move_to(G.pt(G.RIGHT_COL_X, 2.6)), "bar_title")
        axes = tag(G.bar_axes(), "axes")
        man = G.stickman("point_left", feet=G.pt(G.RIGHT_COL_X + 0.3, -2.3), height=3.0)
        self.add(title, axes, man)  # same picture s11 ended with
        bars = tag(VGroup(*[G.bar(f) for f in G.FRUITS]), "bars")
        nums = tag(VGroup(*[G.bar_number(f) for f in G.FRUITS]), "bar_numbers")
        for line, b, num in zip(L, bars, nums):
            with self.narrate(line, caption=True) as n:
                self.play(GrowFromEdge(b, DOWN), run_time=min(1.6, n.duration - 0.8))
                self.play(FadeIn(num, shift=DOWN * 0.2), run_time=0.4)
            self.wait(0.6)
        G.finish(self, SID)
