import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s19_recap"
L = G.lines(SID)
PANEL_X = [-5.15, -1.72, 1.72, 5.15]
PANEL_Y = 0.55


def mini_tally():
    return VGroup(G.tally(8, h=0.7, gap=0.2, color=G.ORANGE, width=6), G.tally(5, h=0.7, gap=0.2, color=G.RED, width=6),
                  G.tally(3, h=0.7, gap=0.2, color=G.PURP, width=6)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)


def mini_picto():
    rows = VGroup()
    for f, k in (("mango", 4), ("apple", 3), ("banana", 3)):
        rows.add(VGroup(*[G.fruit(f, 0.45) for _ in range(k)]).arrange(RIGHT, buff=0.12))
    return rows.arrange(DOWN, aligned_edge=LEFT, buff=0.3)


def mini_bars():
    bars = VGroup(*[Rectangle(width=0.45, height=0.26 * G.VOTES[f], fill_color=G.FRUIT_COLOR[f], fill_opacity=0.9,
                              stroke_width=0) for f in G.FRUITS]).arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
    base = Line(bars.get_corner(DL) + LEFT * 0.15, bars.get_corner(DR) + RIGHT * 0.15 + UP * 0.01, stroke_color=G.FG, stroke_width=4)
    return VGroup(bars, base)


def mini_pie():
    parts = G.pie_parts(True, center=ORIGIN)
    return VGroup(*parts.values()).scale(0.55)


class S19Recap(StudioScene):
    def construct(self):
        title = tag(G.txt("4 ways to show data", 56, G.YEL, bold=True).move_to(G.pt(0, 3.2)), "recap_title")
        minis = [tag(mini_tally(), "mini_tally"), tag(mini_picto(), "mini_picto"), tag(mini_bars(), "mini_bars"), tag(mini_pie(), "mini_pie")]
        frames, names = VGroup(), VGroup()
        for x, m, name, col in zip(PANEL_X, minis, ["Tally marks", "Pictograph", "Bar graph", "Pie chart"],
                                   [G.ORANGE, G.CYAN, G.GREEN, G.PINK]):
            fr = RoundedRectangle(corner_radius=0.25, width=3.1, height=2.9, stroke_color=col, stroke_width=5).move_to(G.pt(x, PANEL_Y))
            fit(m, max_width=2.5, max_height=2.3).move_to(fr)
            frames.add(fr)
            names.add(G.txt(name, 34, col, bold=True).move_to(G.pt(x, PANEL_Y - 1.85)))
        tag(names, "recap_labels")

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(title), run_time=1.2)
            self.play(LaggedStart(*[Create(f) for f in frames], lag_ratio=0.2), run_time=1.0)
        self.wait(0.5)
        with self.narrate(L[1], caption=True) as n:
            step = max(0.5, (n.duration - 0.4) / 4)
            for m, nm in zip(minis, names):
                self.play(FadeIn(m, scale=0.6), FadeIn(nm, shift=UP * 0.2), run_time=step)
        self.wait(0.5)
        with self.narrate(L[2], caption=True) as n:
            self.play(LaggedStart(*[Indicate(f, scale_factor=1.06, color=G.YEL) for f in frames], lag_ratio=0.15), run_time=1.4)
        G.finish(self, SID)
