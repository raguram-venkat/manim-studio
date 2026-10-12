import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s13_bar_read"
L = G.lines(SID)


class S13BarRead(StudioScene):
    def construct(self):
        axes, bars, nums = G.full_bar_graph()
        tag(axes, "axes"); tag(bars, "bars"); tag(nums, "bar_numbers")
        self.add(axes, bars, nums)
        tallest = tag(G.big_label("TALLEST:", "mango", G.ORANGE, size=52, sub_size=44).move_to(G.pt(G.RIGHT_COL_X, 1.9)), "tallest_label")
        shortest = tag(G.big_label("SHORTEST:", "grapes", G.PURP, size=52, sub_size=44).move_to(G.pt(G.RIGHT_COL_X, -0.6)), "shortest_label")
        mango, grapes = bars[0], bars[3]

        with self.narrate(L[0], caption=True) as n:
            self.play(*[Indicate(b, scale_factor=1.05, color=G.YEL) for b in bars], run_time=1.0)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(mango.animate.set_stroke(G.YEL, 10), FadeIn(tallest, shift=LEFT * 0.3), run_time=1.0)
            self.play(Indicate(nums[0], scale_factor=1.5, color=G.YEL), run_time=0.8)
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(grapes.animate.set_stroke(G.YEL, 10), FadeIn(shortest, shift=LEFT * 0.3), run_time=1.0)
            self.play(Indicate(nums[3], scale_factor=1.5, color=G.YEL), run_time=0.8)
        G.finish(self, SID)
