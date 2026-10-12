import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s11_bar_axes"
L = G.lines(SID)


class S11BarAxes(StudioScene):
    def construct(self):
        title = tag(G.big_label("BAR GRAPH", "votes for each fruit", G.YEL, size=46, sub_size=30).move_to(G.pt(G.RIGHT_COL_X, 2.6)), "bar_title")
        axes = tag(G.bar_axes(), "axes")
        man = G.stickman("point_left", feet=G.pt(G.RIGHT_COL_X + 0.3, -2.3), height=3.0)
        lines_, nums, names, ticks = axes

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(title), FadeIn(man), run_time=1.0)
            self.play(Create(lines_), Create(ticks), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(nm, shift=UP * 0.2) for nm in names], lag_ratio=0.3), run_time=1.0)
        self.wait(0.5)
        with self.narrate(L[1], caption=True) as n:
            step = max(0.25, (n.duration - 0.6) / 9)
            for num in nums:
                self.play(FadeIn(num, scale=1.8), run_time=step)
        G.finish(self, SID)
