import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s16_cylinder")


class S16Cylinder(StudioScene):
    def construct(self):
        cyl = tag(K.cylinder(1.25, 2.6, K.GRN), "cylinder").move_to(K.pt(-3.8, 0.0))
        name = tag(K.txt("CYLINDER", 76, K.GRN, bold=True), "label_cylinder").move_to(K.pt(2.4, 2.5))
        facts = VGroup(K.txt("2 flat faces", 52, K.YEL, bold=True), K.txt("(both circles)", 40, K.YEL),
                       K.txt("1 curved side", 52, K.CYAN, bold=True))
        facts.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(K.pt(-0.4, 0.0), aligned_edge=LEFT)
        facts[2].shift(DOWN * 0.25)
        tag(facts, "cyl_counts")

        top_hl = cyl.top.copy().set_fill(K.YEL, 0.95).set_stroke(K.YEL, 8)
        bot_hl = cyl.bottom.copy().set_fill(opacity=0).set_stroke(K.YEL, 10)
        flat_hl = tag(VGroup(top_hl, bot_hl), "flat_faces_hl")
        side_fill = cyl.body.copy().set_fill(K.CYAN, 0.55)
        side_lines = VGroup(Line(cyl.body.get_corner(UL), cyl.body.get_corner(DL)),
                            Line(cyl.body.get_corner(UR), cyl.body.get_corner(DR))).set_stroke(K.CYAN, 12)
        curved_hl = tag(VGroup(side_fill, side_lines), "curved_hl")

        self.play(Create(cyl), run_time=1.0)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(FadeIn(flat_hl), FadeIn(facts[0], shift=RIGHT * 0.3), run_time=0.8)
            self.play(FadeIn(facts[1], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            self.play(FadeOut(flat_hl), run_time=0.3)
            self.add(curved_hl, cyl.top)  # curved side glows behind the top face
            self.play(FadeIn(curved_hl), FadeIn(facts[2], shift=RIGHT * 0.3), run_time=0.8)
        self.wait(1.2)
