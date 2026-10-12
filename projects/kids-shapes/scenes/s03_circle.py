import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s03_circle")


class S03Circle(StudioScene):
    def construct(self):
        circ = tag(K.flat("circle", 1.6, K.YEL), "circle").move_to(K.pt(-4.0, 0.4))
        name = K.txt("CIRCLE", 72, K.YEL, bold=True)
        facts = VGroup(K.txt("0 sides", 44), K.txt("0 corners", 44)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        label = tag(VGroup(name, facts).arrange(DOWN, aligned_edge=LEFT, buff=0.3), "label_circle")
        label.move_to(K.pt(0, 1.75), aligned_edge=LEFT).shift(LEFT * 1.2)

        coin_c = Circle(radius=0.85, color=WHITE, stroke_width=6, fill_color=GOLD, fill_opacity=1)
        coin_in = Circle(radius=0.68, color=GOLD_E, stroke_width=4)
        coin_t = K.txt("₹1", 46, BLACK, bold=True).move_to(coin_c)
        coin = tag(VGroup(coin_c, coin_in, coin_t), "coin").move_to(K.pt(1.0, -1.05))
        face = Circle(radius=0.85, color=K.FG, stroke_width=7, fill_color=K.BG, fill_opacity=1)
        ticks = VGroup(*[Line(UP * 0.85, UP * (0.68 if i % 3 == 0 else 0.75), color=K.CYAN, stroke_width=5)
                         .rotate(i * TAU / 12, about_point=ORIGIN) for i in range(12)])
        clock = tag(VGroup(face, ticks), "clock_face").move_to(K.pt(4.2, -1.05))
        names = VGroup(K.txt("coin", 32, K.MUTED).next_to(coin, DOWN, buff=0.15),
                       K.txt("clock", 32, K.MUTED).next_to(clock, DOWN, buff=0.15))

        self.play(Create(circ), run_time=0.9)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
        self.wait(0.6)
        with self.narrate(L[1], caption=True):
            dot = Dot(circ.point_from_proportion(0), radius=0.14, color=K.PINK)
            self.play(FadeIn(dot), run_time=0.2)
            self.play(MoveAlongPath(dot, circ), run_time=1.4, rate_func=linear)
            self.play(FadeOut(dot), run_time=0.2)
        self.wait(0.6)
        with self.narrate(L[2], caption=True):
            self.play(FadeIn(facts[0], shift=RIGHT * 0.3), run_time=0.6)
            self.play(FadeIn(facts[1], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(0.6)
        with self.narrate(L[3], caption=True):
            self.play(GrowFromCenter(coin), FadeIn(names[0]), run_time=0.7)
            self.wait(0.6)
            self.play(GrowFromCenter(clock), FadeIn(names[1]), run_time=0.7)
        self.wait(1.2)
