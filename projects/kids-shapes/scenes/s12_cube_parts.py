import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s12_cube_parts")


class S12CubeParts(StudioScene):
    def construct(self):
        cube = tag(K.cube(2.6, K.CYAN, dots=True), "cube").move_to(K.pt(-3.4, 0.0))
        name = tag(K.txt("CUBE", 80, K.CYAN, bold=True), "label_cube").move_to(K.pt(2.6, 2.5))
        words = VGroup(K.txt("FACE", 56, K.YEL, bold=True), K.txt("EDGE", 56, K.PINK, bold=True),
                       K.txt("CORNER", 56, K.GRN, bold=True))
        words.arrange(DOWN, aligned_edge=LEFT, buff=0.55).move_to(K.pt(1.2, 0.0), aligned_edge=LEFT)
        tag(words, "word_labels")

        face = tag(cube.front.copy().set_fill(K.YEL, 0.9), "face_hl")
        edge = tag(Line(K.box_point(cube, "tr"), K.box_point(cube, "tro"), color=K.PINK, stroke_width=18), "edge_hl")
        corner = tag(Dot(K.box_point(cube, "bro"), radius=0.22, color=K.GRN), "corner_hl")
        ring = Circle(radius=0.38, color=K.GRN, stroke_width=6).move_to(corner)

        def arrow_to(word, target):
            return Arrow(word.get_left() + LEFT * 0.1, target, buff=0.15, color=word.get_color(), stroke_width=7,
                         max_tip_length_to_length_ratio=0.12)

        self.play(Create(cube), run_time=1.0)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
            self.play(Wiggle(cube), run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            a1 = arrow_to(words[0], face.get_center() + RIGHT * 0.6)
            self.play(FadeIn(face), FadeIn(words[0], shift=RIGHT * 0.3), GrowArrow(a1), run_time=0.9)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            a2 = arrow_to(words[1], edge.get_center())
            self.play(Create(edge), FadeIn(words[1], shift=RIGHT * 0.3), GrowArrow(a2), run_time=0.9)
        self.wait(0.5)
        with self.narrate(L[3], caption=True):
            a3 = arrow_to(words[2], corner.get_center())
            self.play(GrowFromCenter(corner), Create(ring), FadeIn(words[2], shift=RIGHT * 0.3), GrowArrow(a3),
                      run_time=0.9)
        self.wait(1.2)
