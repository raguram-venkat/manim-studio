import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s09_pentagon_hexagon")


class S09PentagonHexagon(StudioScene):
    def construct(self):
        pent = tag(K.flat("pentagon", 1.35, K.ORG), "pentagon").move_to(K.pt(-4.4, 1.35))
        hexa = tag(K.flat("hexagon", 1.35, K.PUR), "hexagon").move_to(K.pt(1.0, 1.35))
        lp = VGroup(K.txt("PENTAGON", 52, K.ORG, bold=True), K.txt("5 sides, 5 corners", 34))
        lp.arrange(DOWN, buff=0.18).move_to(K.pt(-4.4, -1.3))
        lh = VGroup(K.txt("HEXAGON", 52, PURPLE_A, bold=True), K.txt("6 sides, 6 corners", 34))
        lh.arrange(DOWN, buff=0.18).move_to(K.pt(1.0, -1.3))
        tag(lp, "label_pentagon")
        tag(lh, "label_hexagon")

        cell = RegularPolygon(6, color=K.FG, stroke_width=5, fill_color=GOLD, fill_opacity=0.9).scale(0.5)
        cell.rotate(PI / 6)
        w, h = cell.width, cell.height
        spots = [(0, 0), (w, 0), (-w, 0), (w / 2, 0.75 * h), (-w / 2, 0.75 * h), (w / 2, -0.75 * h), (-w / 2, -0.75 * h)]
        comb = VGroup(*[cell.copy().move_to(K.pt(x, y)) for x, y in spots])
        honey_t = K.txt("honeycomb", 34, K.YEL).next_to(comb, DOWN, buff=0.3)
        honey = tag(VGroup(comb, honey_t), "honeycomb").move_to(K.pt(5.3, 0.3))

        self.play(Create(pent), run_time=0.8)
        with self.narrate(L[0], caption=True):
            sides = K.count_sides(self, pent, glow=K.YEL, run=0.35, d=0.42, radius=0.22, size=26)
            self.play(FadeIn(lp, shift=UP * 0.2), run_time=0.6)
            self.play(FadeOut(sides), run_time=0.4)
        self.wait(0.6)
        self.play(Create(hexa), run_time=0.8)
        with self.narrate(L[1], caption=True):
            sides = K.count_sides(self, hexa, glow=K.YEL, run=0.35, d=0.42, radius=0.22, size=26)
            self.play(FadeIn(lh, shift=UP * 0.2), run_time=0.6)
            self.play(FadeOut(sides), run_time=0.4)
        self.wait(0.6)
        with self.narrate(L[2], caption=True):
            self.play(LaggedStart(*[GrowFromCenter(c) for c in comb], lag_ratio=0.15), FadeIn(honey_t), run_time=1.2)
            self.play(Indicate(comb[0], color=K.PUR), run_time=0.8)
        self.wait(1.2)
