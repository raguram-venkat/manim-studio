import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s07_rectangle")


class S07Rectangle(StudioScene):
    def construct(self):
        rect = tag(K.flat("rectangle", 1.75, K.GRN), "rectangle").move_to(K.pt(-3.4, 0.7))
        name = K.txt("RECTANGLE", 68, K.GRN, bold=True)
        facts = VGroup(K.txt("4 sides", 44), K.txt("4 corners", 44)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        label = tag(VGroup(name, facts).arrange(DOWN, aligned_edge=LEFT, buff=0.3), "label_rectangle")
        label.move_to(K.pt(0.3, 1.8), aligned_edge=LEFT)

        door_b = Rectangle(width=1.4, height=2.5, color=K.FG, stroke_width=6, fill_color=K.BROWN, fill_opacity=1)
        panels = VGroup(Rectangle(width=0.9, height=0.8), Rectangle(width=0.9, height=0.8))
        panels.arrange(DOWN, buff=0.3).move_to(door_b).shift(UP * 0.1).set_stroke(K.FG, 3)
        knob = Dot(door_b.get_right() + LEFT * 0.25, radius=0.09, color=GOLD)
        door = tag(VGroup(door_b, panels, knob), "door").move_to(K.pt(-4.6, -1.3))
        cover = Rectangle(width=1.7, height=2.2, color=K.FG, stroke_width=6, fill_color=RED_D, fill_opacity=1)
        spine = Rectangle(width=0.25, height=2.2, stroke_width=0, fill_color=MAROON_E, fill_opacity=1)
        spine.align_to(cover, LEFT)
        band = Rectangle(width=1.2, height=0.3, stroke_width=0, fill_color=GOLD, fill_opacity=1).move_to(cover).shift(
            UP * 0.4 + RIGHT * 0.1)
        book = tag(VGroup(cover, spine, band), "book").move_to(K.pt(-2.1, -1.45))

        self.play(Create(rect), run_time=0.9)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(FadeIn(facts[0], shift=RIGHT * 0.3), run_time=0.6)
            dots = VGroup(*[Dot(v, radius=0.16, color=K.YEL) for v in rect.get_vertices()])
            self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.3), run_time=0.9)
            self.play(FadeIn(facts[1], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            v = rect.get_vertices()  # UR, UL, DL, DR
            long_ = VGroup(Line(v[0], v[1]), Line(v[2], v[3])).set_stroke(K.ORG, 16)
            short = VGroup(Line(v[1], v[2]), Line(v[3], v[0])).set_stroke(K.PINK, 16)
            marks = tag(VGroup(long_, short), "opposite_marks")
            self.play(Create(long_), run_time=0.9)
            self.play(Create(short), run_time=0.9)
            self.bring_to_front(dots)
        self.wait(0.5)
        self.play(FadeOut(rect), FadeOut(marks), FadeOut(dots), run_time=0.5)
        with self.narrate(L[3], caption=True):
            self.play(GrowFromCenter(door), run_time=0.7)
            self.play(GrowFromCenter(book), run_time=0.7)
        self.wait(1.2)
