import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s14_bar_compare"
L = G.lines(SID)


class S14BarCompare(StudioScene):
    def construct(self):
        axes, bars, nums = G.full_bar_graph()
        tag(axes, "axes"); tag(bars, "bars"); tag(nums, "bar_numbers")
        self.add(axes, bars, nums)
        mango_top, apple_top = G.bar_top_y("mango"), G.bar_top_y("apple")
        ax = G.BAR_X["apple"] + G.BAR_W / 2 + 0.22   # in the gap right of the apple bar
        dash = DashedLine(G.pt(G.BAR_X["mango"] + G.BAR_W / 2, mango_top), G.pt(ax + 0.15, mango_top + 0.02),
                          stroke_color=G.YEL, stroke_width=5, dash_length=0.12)
        arrow = DoubleArrow(G.pt(ax, apple_top), G.pt(ax, mango_top), buff=0, stroke_color=G.YEL, stroke_width=7,
                            tip_length=0.22, max_tip_length_to_length_ratio=0.3)
        gap = tag(VGroup(dash, arrow), "gap_marker")
        sum_label = tag(G.txt("8 − 5 = 3", 56, G.YEL, bold=True).move_to(G.pt(G.RIGHT_COL_X, 1.6)), "sum_label")
        more = tag(G.txt("3 more!", 64, G.ORANGE, bold=True).move_to(G.pt(G.RIGHT_COL_X, -0.2)), "more_label")
        others = VGroup(bars[2], bars[3], nums[2], nums[3])

        with self.narrate(L[0], caption=True) as n:
            self.play(others.animate.set_opacity(0.3), run_time=0.6)
            self.play(Create(dash), run_time=0.8)
            self.play(GrowFromCenter(arrow), run_time=0.8)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(Write(sum_label), run_time=1.2)
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(FadeIn(more, scale=1.4), Indicate(arrow, color=G.ORANGE), run_time=1.0)
        G.finish(self, SID)
