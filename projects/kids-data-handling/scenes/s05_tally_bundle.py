import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

from s04_tally_lines import four_lines, counts, header, LINE_X

SID = "s05_tally_bundle"
L = G.lines(SID)


class S05TallyBundle(StudioScene):
    def construct(self):
        title, rule = header()
        lines_ = tag(four_lines(), "four_lines")
        nums = counts()
        kw = dict(feet=G.pt(5.6, -2.3), height=3.2)
        man = tag(G.stickman("point_left", **kw), "stickman")
        self.add(title, rule, lines_, nums, man)  # same picture s04 ended with

        slash = tag(Line(G.pt(LINE_X[0] - 0.5, -0.65), G.pt(LINE_X[-1] + 0.5, 0.85), stroke_color=G.YEL, stroke_width=14), "slash")
        five = tag(G.txt("5", 56, G.YEL, bold=True).move_to(G.pt(-2.4, -1.85)), "count_five")
        label = tag(G.big_label("BUNDLE = 5", "four lines + one across", G.ORANGE, size=52, sub_size=30).move_to(G.pt(3.4, 2.5)), "bundle_label")
        glow = SurroundingRectangle(VGroup(lines_, slash), buff=0.25, corner_radius=0.25, stroke_color=G.ORANGE, stroke_width=6)

        with self.narrate(L[0], caption=True) as n:
            self.play(Create(slash), run_time=min(2.5, n.duration - 0.4))
            self.play(ReplacementTransform(nums, five), run_time=0.6)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(Create(glow), run_time=0.8)
            self.play(FadeIn(label, shift=LEFT * 0.3), run_time=0.8)
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(Indicate(five, scale_factor=1.4, color=G.ORANGE), run_time=1.0)
        G.finish(self, SID)
