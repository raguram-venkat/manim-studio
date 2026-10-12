import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s04_triangle")


class S04Triangle(StudioScene):
    def construct(self):
        tri = tag(K.flat("triangle", 2.1, K.PINK), "triangle").move_to(K.pt(-3.4, 0.0))
        name = K.txt("TRIANGLE", 72, K.PINK, bold=True)
        facts = VGroup(K.txt("3 sides", 46), K.txt("3 corners", 46)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        label = tag(VGroup(name, facts).arrange(DOWN, aligned_edge=LEFT, buff=0.3), "label_triangle")
        label.move_to(K.pt(1.0, 0.6), aligned_edge=LEFT)

        self.play(Create(tri), run_time=0.9)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
        self.wait(0.6)
        with self.narrate(L[1], caption=True):
            self.wait(0.6)
            sides = K.count_sides(self, tri, glow=K.YEL, run=0.6)
            tag(sides, "side_numbers")
        self.wait(0.5)
        self.play(FadeOut(sides), run_time=0.4)
        with self.narrate(L[2], caption=True):
            self.wait(0.6)
            corners = K.count_corners(self, tri, color=K.GRN, run=0.6)
            tag(corners, "corner_numbers")
        self.wait(0.5)
        with self.narrate(L[3], caption=True):
            self.play(FadeIn(facts[0], shift=RIGHT * 0.3), Indicate(tri, color=K.YEL), run_time=0.8)
            self.play(FadeIn(facts[1], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(1.2)
