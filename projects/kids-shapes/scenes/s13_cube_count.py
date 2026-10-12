import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s13_cube_count")


class S13CubeCount(StudioScene):
    def construct(self):
        cube = tag(K.cube(2.6, K.CYAN, dots=True), "cube").move_to(K.pt(-3.6, 0.0))
        name = tag(K.txt("CUBE", 80, K.CYAN, bold=True), "label_cube").move_to(K.pt(2.6, 2.5))
        counts = VGroup(K.txt("6 faces", 56, K.YEL, bold=True), K.txt("12 edges", 56, K.PINK, bold=True),
                        K.txt("8 corners", 56, K.GRN, bold=True))
        counts.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(K.pt(-0.6, 0.0), aligned_edge=LEFT)
        tag(counts, "cube_counts")

        self.add(cube, name)
        self.wait(0.3)
        with self.narrate(L[0], caption=True):
            for c in counts:
                self.play(FadeIn(c, shift=RIGHT * 0.3), run_time=0.5)
                self.wait(0.6)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(Indicate(counts[0], color=K.YEL, scale_factor=1.15), run_time=0.8)
            sq = tag(cube.front.copy().set_fill(K.CYAN, 0.8), "square_face")
            self.play(sq.animate.scale(0.55).move_to(K.pt(5.2, -0.5)), run_time=1.0)
            sq_t = K.txt("SQUARE", 40, K.CYAN, bold=True).next_to(sq, DOWN, buff=0.25)
            self.play(FadeIn(sq_t), run_time=0.4)
        self.wait(1.2)
