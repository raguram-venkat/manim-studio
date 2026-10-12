import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s19_room")

XS = [-5.2, -2.6, 0.0, 2.6, 5.2]
TABLE_Y = -0.75
LABEL_Y = 1.25


class S19Room(StudioScene):
    def construct(self):
        top = Rectangle(width=13.0, height=0.28, stroke_width=0, fill_color=K.BROWN, fill_opacity=1)
        top.move_to(K.pt(0, TABLE_Y - 0.14))
        legs = VGroup(*[Rectangle(width=0.25, height=1.45, stroke_width=0, fill_color=K.BROWN, fill_opacity=1)
                        .move_to(K.pt(x, TABLE_Y - 1.0)) for x in (-6.0, 6.0)])
        floor = K.floor_line(-7.1, 7.1, -1.75 - 0.03)
        room = tag(VGroup(floor, legs, top), "room")

        dice = K.cube(1.05, WHITE, dots=False)
        c = dice.front.get_center()
        s = 0.25
        dice.add(VGroup(*[Dot(c + K.pt(x, y), radius=0.08, color=BLACK) for x, y in [(-s, s), (0, 0), (s, -s)]]))
        book = K.box(1.7, 0.45, 1.2, RED_D)
        ball = K.sphere(0.6, K.PINK)
        can = K.cylinder(0.5, 1.15, K.GRN)
        band = Rectangle(width=1.0, height=0.35, stroke_width=0, fill_color=WHITE, fill_opacity=0.85).move_to(can.body)
        can.add(band)
        cream = K.ice_cream(0.65)
        objs = VGroup(dice, book, ball, can, cream)
        for m, x in zip(objs, XS):
            m.move_to(K.pt(x, TABLE_Y), aligned_edge=DOWN)
        tag(objs, "objects")
        cols = [K.CYAN, RED_C, K.PINK, K.GRN, K.ORG]
        labels = VGroup(*[K.txt(t, 34, col, bold=True).move_to(K.pt(x, LABEL_Y))
                          for t, x, col in zip(["CUBE", "CUBOID", "SPHERE", "CYLINDER", "CONE"], XS, cols)])
        tag(labels, "name_labels")
        rings = VGroup(*[SurroundingRectangle(o, color=col, buff=0.12, stroke_width=5, corner_radius=0.12)
                         for o, col in zip(objs, cols)])

        self.play(FadeIn(room), LaggedStart(*[FadeIn(o, shift=DOWN * 0.3) for o in objs], lag_ratio=0.15),
                  run_time=1.2)
        with self.narrate(L[0], caption=True):
            self.play(Indicate(objs, scale_factor=1.05, color=None), run_time=0.8)
        self.wait(0.5)

        def show(i):
            self.play(Create(rings[i]), FadeIn(labels[i], shift=DOWN * 0.2), run_time=0.6)
            self.play(FadeOut(rings[i]), run_time=0.3)

        with self.narrate(L[1], caption=True):
            show(0)
            self.wait(0.4)
            show(1)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            show(2)
            self.wait(0.4)
            show(3)
        self.wait(0.5)
        with self.narrate(L[3], caption=True):
            show(4)
        self.wait(1.2)
