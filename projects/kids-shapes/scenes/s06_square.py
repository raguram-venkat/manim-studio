import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s06_square")


class S06Square(StudioScene):
    def construct(self):
        sq = tag(K.flat("square", 1.85, K.CYAN), "square").move_to(K.pt(-3.6, 0.1))
        name = K.txt("SQUARE", 72, K.CYAN, bold=True)
        facts = VGroup(K.txt("4 equal sides", 44), K.txt("4 corners", 44)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        label = tag(VGroup(name, facts).arrange(DOWN, aligned_edge=LEFT, buff=0.3), "label_square")
        label.move_to(K.pt(0.4, 1.75), aligned_edge=LEFT)

        frame = Square(side_length=2.2, color=K.FG, stroke_width=10, fill_color=BLUE_E, fill_opacity=1)
        bars = VGroup(Line(frame.get_top(), frame.get_bottom()), Line(frame.get_left(), frame.get_right()))
        bars.set_stroke(K.FG, 8)
        sill = Rectangle(width=2.6, height=0.18, color=K.FG, fill_color=K.FG, fill_opacity=1, stroke_width=0)
        sill.next_to(frame, DOWN, buff=0)
        window = tag(VGroup(frame, bars, sill), "window").move_to(K.pt(4.6, -1.2))

        self.play(Create(sq), run_time=0.9)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            sides = K.count_sides(self, sq, glow=K.YEL, run=0.5)
            self.play(FadeIn(facts[0], shift=RIGHT * 0.3), run_time=0.6)
        vs = sq.get_vertices()
        ticks = VGroup()
        for i in range(4):
            a, b = vs[i], vs[(i + 1) % 4]
            mid, d = (a + b) / 2, (b - a) / np.linalg.norm(b - a)
            nrm = np.array([-d[1], d[0], 0])
            ticks.add(Line(mid - nrm * 0.25, mid + nrm * 0.25, color=K.PINK, stroke_width=7))
        tag(VGroup(sides[1], ticks), "side_marks")
        self.play(FadeOut(sides[0]), Create(ticks), run_time=0.5)
        with self.narrate(L[2], caption=True):
            dots = VGroup(*[Dot(v, radius=0.17, color=K.GRN) for v in vs])
            tag(dots, "corner_dots")
            self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.3), run_time=1.0)
            self.play(FadeIn(facts[1], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(0.5)
        with self.narrate(L[3], caption=True):
            self.play(GrowFromCenter(window), run_time=0.8)
        self.wait(1.2)
