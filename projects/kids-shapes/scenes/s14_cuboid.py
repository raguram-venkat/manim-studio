import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s14_cuboid")


class S14Cuboid(StudioScene):
    def construct(self):
        cub = tag(K.cuboid(3.4, 1.9, K.ORG), "cuboid").move_to(K.pt(-3.5, 0.1))
        bricks = VGroup(Line(LEFT * 1.7, RIGHT * 1.7), Line(UP * 0.95, DOWN * 0.95))  # brick look on the front
        bricks.set_stroke(K.FG, 3, opacity=0.6).move_to(cub.front)
        name = tag(K.txt("CUBOID", 80, K.ORG, bold=True), "label_cuboid").move_to(K.pt(2.6, 2.5))
        counts = VGroup(K.txt("6 faces", 52, K.YEL, bold=True), K.txt("12 edges", 52, K.PINK, bold=True),
                        K.txt("8 corners", 52, K.GRN, bold=True))
        counts.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(K.pt(-0.6, 0.1), aligned_edge=LEFT)
        tag(counts, "cuboid_counts")

        self.play(Create(cub), run_time=1.0)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
            self.play(Create(bricks), run_time=0.6)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            for c in counts:
                self.play(FadeIn(c, shift=RIGHT * 0.3), run_time=0.5)
                self.wait(0.4)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            rc = tag(cub.front.copy().set_fill(K.GRN, 0.85), "rect_face")
            self.play(rc.animate.scale(0.55).move_to(K.pt(5.2, -0.5)), run_time=1.0)
            rt = K.txt("RECTANGLE", 40, K.GRN, bold=True).next_to(rc, DOWN, buff=0.25)
            self.play(FadeIn(rt), run_time=0.4)
        self.wait(1.2)
