import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s08_square_vs_rectangle")


class S08SquareVsRectangle(StudioScene):
    def construct(self):
        sq = tag(K.flat("square", 1.45, K.CYAN), "square").move_to(K.pt(-4.4, 0.5))
        rect = tag(K.flat("rectangle", 1.55, K.GRN), "rectangle").move_to(K.pt(3.6, 0.5))
        ls = tag(K.txt("SQUARE", 56, K.CYAN, bold=True), "label_square").next_to(sq, UP, buff=0.35)
        lr = tag(K.txt("RECTANGLE", 56, K.GRN, bold=True), "label_rectangle").next_to(rect, UP, buff=0.35)
        man = tag(K.Stickman("stand", scale=0.85), "stickman")
        man.shift(K.pt(-0.6, -2.35) - man.feet())
        both = VGroup(K.txt("4 sides, 4 corners", 34).next_to(sq, DOWN, buff=0.35),
                      K.txt("4 sides, 4 corners", 34).next_to(rect, DOWN, buff=0.35))
        same = K.txt("all sides the same!", 34, K.YEL, bold=True).next_to(both[0], DOWN, buff=0.2)

        self.play(FadeIn(sq), FadeIn(rect), FadeIn(man), run_time=0.8)
        with self.narrate(L[0], caption=True):
            self.play(Write(ls), Write(lr), man.pose("puzzled"), run_time=0.9)
            q = K.question_mark(man)
            self.play(FadeIn(q, scale=1.5), run_time=0.4)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(FadeOut(q), man.pose("stand"), FadeIn(both[0], shift=UP * 0.2), FadeIn(both[1], shift=UP * 0.2),
                      run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            vs = sq.get_vertices()
            glow = VGroup(*[Line(vs[i], vs[(i + 1) % 4]) for i in range(4)]).set_stroke(K.YEL, 16)
            self.play(man.pose("point_left"), Create(glow), run_time=1.0)
            self.play(FadeIn(same, shift=UP * 0.2), run_time=0.6)
        self.wait(1.2)
