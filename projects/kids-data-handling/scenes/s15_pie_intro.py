import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s15_pie_intro"
L = G.lines(SID)
MODES = [("walk", G.GREEN), ("walk", G.GREEN), ("bus", G.YEL), ("car", G.PINK)]


def empty_pie():
    c = G.PIE_A
    circle = Circle(radius=G.PIE_R, stroke_color=G.FG, stroke_width=6, fill_color=G.MUTED, fill_opacity=1).move_to(c)
    cuts = VGroup(DashedLine(c + LEFT * G.PIE_R, c + RIGHT * G.PIE_R + UP * 0.01),
                  DashedLine(c + DOWN * G.PIE_R, c + UP * G.PIE_R + RIGHT * 0.01)).set_stroke(G.BG, 6)
    return VGroup(circle, cuts)


class S15PieIntro(StudioScene):
    def construct(self):
        title = tag(G.pie_title(), "pie_title")
        pie = tag(empty_pie(), "empty_pie")
        question = fit(G.txt("How do 4 friends get to school?", 34, G.CYAN, bold=True), max_width=6.4).move_to(G.pt(3.3, 2.0))
        friends = VGroup(*[G.stickman("stand", feet=G.pt(0.9 + 1.6 * i, -0.9), height=2.3, color=col)
                           for i, (_, col) in enumerate(MODES)])
        tag(friends, "friends")
        labels = VGroup(*[G.txt(m, 40, col, bold=True).move_to(G.pt(0.9 + 1.6 * i, -1.55))
                          for i, (m, col) in enumerate(MODES)])
        tag(labels, "friend_labels")

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(title), DrawBorderThenFill(pie[0]), run_time=1.4)
            self.play(Create(pie[1]), run_time=1.0)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(question, shift=DOWN * 0.2), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.3) for f in friends], lag_ratio=0.3), run_time=min(2.0, n.duration - 1.0))
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            step = max(0.5, (n.duration - 0.4) / 3)
            self.play(FadeIn(labels[0], scale=0.5), FadeIn(labels[1], scale=0.5), run_time=step)
            self.play(FadeIn(labels[2], scale=0.5), run_time=step)
            self.play(FadeIn(labels[3], scale=0.5), run_time=step)
        G.finish(self, SID)
