import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s04_tally_lines"
L = G.lines(SID)

LINE_X = [-3.6, -2.8, -2.0, -1.2]


def four_lines():
    return VGroup(*[Line(G.pt(x - 0.03, -1.0), G.pt(x + 0.03, 1.2), stroke_color=G.FG, stroke_width=14) for x in LINE_X])


def counts():
    return VGroup(*[G.txt(str(i + 1), 44, G.CYAN, bold=True).move_to(G.pt(x, -1.6)) for i, x in enumerate(LINE_X)])


def header():
    title = G.txt("TALLY MARKS", 64, G.YEL, bold=True).move_to(G.pt(-3.0, 3.1))
    rule = G.txt("1 line = 1 vote", 40, G.FG).next_to(title, DOWN, buff=0.3)
    return title, rule


class S04TallyLines(StudioScene):
    def construct(self):
        title, rule = header()
        tag(title, "tally_title"); tag(rule, "tally_rule")
        lines_ = tag(four_lines(), "four_lines")
        nums = tag(counts(), "counts")
        kw = dict(feet=G.pt(5.6, -2.3), height=3.2)
        man = tag(G.stickman("stand", **kw), "stickman")

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(title), FadeIn(man), run_time=1.0)
            self.play(Transform(man, G.stickman("point_left", **kw)), run_time=0.5)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(rule, shift=UP * 0.2), run_time=0.8)
        self.wait(0.4)
        with self.narrate(L[2], caption=True) as n:
            step = max(0.5, (n.duration - 0.4) / 4)
            for ln, num in zip(lines_, nums):
                self.play(Create(ln), FadeIn(num, scale=0.6), run_time=step)
        G.finish(self, SID)
