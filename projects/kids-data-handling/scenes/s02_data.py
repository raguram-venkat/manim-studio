import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s02_data"
L = G.lines(SID)


def clipboard():
    board = RoundedRectangle(corner_radius=0.2, width=2.6, height=3.4, fill_color=G.PANEL, fill_opacity=1,
                             stroke_color=G.ORANGE, stroke_width=6)
    clip = RoundedRectangle(corner_radius=0.1, width=1.0, height=0.35, fill_color=G.MUTED, fill_opacity=1,
                            stroke_width=0).move_to(board.get_top())
    rows = VGroup()
    for i, f in enumerate(G.FRUITS):
        y = 1.05 - i * 0.75
        icon = G.fruit(f, 0.45).shift(G.pt(-0.8, y))
        line = Line(G.pt(-0.35, y - 0.15), G.pt(0.9, y - 0.15), stroke_color=G.MUTED, stroke_width=4)
        rows.add(VGroup(icon, line))
    return VGroup(board, clip, rows)


class S02Data(StudioScene):
    def construct(self):
        kw = dict(feet=G.pt(-5.0, -2.3), height=3.4)
        man = tag(G.stickman("stand", **kw), "stickman")
        board = tag(clipboard().move_to(G.pt(-1.2, 0.3)), "clipboard")
        data = tag(G.txt("DATA", 96, G.YEL, bold=True).move_to(G.pt(3.6, 1.0)), "data_label")
        meaning = tag(G.txt("information we count", 38, G.FG).next_to(data, DOWN, buff=0.35), "data_meaning")
        self.add(man)

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(board, shift=LEFT * 0.6), run_time=1.0)
            self.play(Transform(man, G.stickman("point", **kw)), run_time=0.6)
        self.wait(0.7)
        with self.narrate(L[1], caption=True) as n:
            self.play(Write(data), run_time=1.0)
            self.play(FadeIn(meaning, shift=UP * 0.2), run_time=0.8)
        self.wait(0.7)
        with self.narrate(L[2], caption=True) as n:
            self.play(Indicate(data, color=G.ORANGE, scale_factor=1.15), run_time=1.0)
            self.play(Indicate(meaning, color=G.CYAN, scale_factor=1.08), run_time=0.8)
        G.finish(self, SID)
