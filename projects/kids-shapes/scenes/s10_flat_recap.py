import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s10_flat_recap")

ROWS = [("circle", "Circle", 0, 0, K.YEL), ("triangle", "Triangle", 3, 3, K.PINK), ("square", "Square", 4, 4, K.CYAN),
        ("rectangle", "Rectangle", 4, 4, K.GRN), ("pentagon", "Pentagon", 5, 5, K.ORG),
        ("hexagon", "Hexagon", 6, 6, PURPLE_A)]
XS = (-5.0, -3.9, 1.3, 4.2)  # picture centre, name left edge, sides centre, corners centre
ROW_H = 0.78


class S10FlatRecap(StudioScene):
    def construct(self):
        top = 2.9
        header = VGroup(K.txt("Shape", 40, K.YEL, bold=True).move_to(K.pt(XS[1], top), aligned_edge=LEFT),
                        K.txt("Sides", 40, K.YEL, bold=True).move_to(K.pt(XS[2], top)),
                        K.txt("Corners", 40, K.YEL, bold=True).move_to(K.pt(XS[3], top)))
        tag(header, "table_header")
        rows = VGroup()
        for i, (kind, name, s, c, col) in enumerate(ROWS):
            y = top - ROW_H * (i + 1) - 0.1
            band = Rectangle(width=12.4, height=ROW_H - 0.06, stroke_width=0, fill_color=K.THEME_PANEL,
                             fill_opacity=1 if i % 2 == 0 else 0.4).move_to(K.pt(0, y))
            pic = K.flat(kind, 0.3, col, fill=0.5).set_stroke(width=5)
            fit(pic, max_width=0.85, max_height=0.55).move_to(K.pt(XS[0], y))
            row = VGroup(band, pic, K.txt(name, 38, col, bold=True).move_to(K.pt(XS[1], y), aligned_edge=LEFT),
                         K.txt(str(s), 42, K.FG, bold=True).move_to(K.pt(XS[2], y)),
                         K.txt(str(c), 42, K.FG, bold=True).move_to(K.pt(XS[3], y)))
            rows.add(row)
        tag(rows, "recap_table")

        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.8)
        with self.narrate(L[0], caption=True):
            self.wait(0.1)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(FadeIn(rows[0], shift=RIGHT * 0.3), run_time=0.6)
            self.wait(0.9)
            self.play(FadeIn(rows[1], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            self.play(FadeIn(rows[2], shift=RIGHT * 0.3), FadeIn(rows[3], shift=RIGHT * 0.3), run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[3], caption=True):
            self.play(FadeIn(rows[4], shift=RIGHT * 0.3), run_time=0.6)
            self.wait(0.9)
            self.play(FadeIn(rows[5], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(1.2)
