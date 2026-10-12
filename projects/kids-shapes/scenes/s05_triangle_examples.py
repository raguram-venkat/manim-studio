import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s05_triangle_examples")


class S05TriangleExamples(StudioScene):
    def construct(self):
        label = tag(VGroup(K.txt("TRIANGLE:", 60, K.PINK, bold=True), K.txt("3 sides, 3 corners", 50))
                    .arrange(RIGHT, buff=0.35), "label_triangle").move_to(K.pt(0, 2.7))

        # watermelon slice: point down, green rind on top
        rind = Polygon(K.pt(-1.5, 0.75), K.pt(1.5, 0.75), K.pt(0, -1.5), color=GREEN, fill_color=GREEN,
                       fill_opacity=1, stroke_width=0)
        flesh = Polygon(K.pt(-1.2, 0.5), K.pt(1.2, 0.5), K.pt(0, -1.3), color=RED, fill_color=RED,
                        fill_opacity=1, stroke_width=0)
        seeds = VGroup(*[Ellipse(width=0.1, height=0.18, color=BLACK, fill_color=BLACK, fill_opacity=1, stroke_width=0)
                         .move_to(K.pt(x, y)) for x, y in [(-0.5, 0.15), (0, 0.2), (0.5, 0.15), (-0.25, -0.3),
                                                           (0.25, -0.3), (0, -0.75)]])
        outline = Polygon(K.pt(-1.5, 0.75), K.pt(1.5, 0.75), K.pt(0, -1.5), color=K.FG, stroke_width=6)
        melon = tag(VGroup(rind, flesh, seeds, outline), "watermelon").scale(1.35).move_to(K.pt(-3.2, -0.1))

        pole = Rectangle(width=0.22, height=1.6, color=K.MUTED, fill_color=K.MUTED, fill_opacity=1, stroke_width=0)
        sign = Triangle(color=RED, stroke_width=16, fill_color=WHITE, fill_opacity=1).scale(1.15)
        sign.joint_type = LineJointType.ROUND
        mark = VGroup(Rectangle(width=0.16, height=0.6, fill_color=BLACK, fill_opacity=1, stroke_width=0),
                      Dot(radius=0.1, color=BLACK).shift(DOWN * 0.48))
        mark.move_to(sign.get_center() + UP * 0.05)
        pole.next_to(sign, DOWN, buff=-0.05)
        road = tag(VGroup(pole, sign, mark), "road_sign").scale(1.15).move_to(K.pt(3.2, -0.3))

        self.add(label)
        with self.narrate(L[0], caption=True):
            self.play(Indicate(label[1], color=K.GRN, scale_factor=1.1), run_time=1.0)
        self.wait(0.6)
        with self.narrate(L[1], caption=True):
            self.play(FadeIn(melon, shift=RIGHT * 0.6), run_time=0.9)
            self.play(ShowPassingFlash(outline.copy().set_stroke(K.YEL, 12), time_width=0.5), run_time=1.0)
        self.wait(0.6)
        with self.narrate(L[2], caption=True):
            self.play(FadeIn(road, shift=LEFT * 0.6), run_time=0.9)
        self.wait(1.2)
