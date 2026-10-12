import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s17_cone")


class S17Cone(StudioScene):
    def construct(self):
        cone = tag(K.cone(1.3, 3.0, K.ORG), "cone").move_to(K.pt(-4.4, 0.1))
        cream = K.ice_cream(0.95).move_to(K.pt(-1.7, 0.2))
        name = tag(K.txt("CONE", 80, K.ORG, bold=True), "label_cone").move_to(K.pt(2.6, 2.5))
        facts = VGroup(K.txt("1 flat face", 50, K.YEL, bold=True), K.txt("(a circle)", 40, K.YEL),
                       K.txt("1 curved side", 50, K.CYAN, bold=True), K.txt("1 point", 50, K.GRN, bold=True))
        facts.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(K.pt(0.4, -0.1), aligned_edge=LEFT)
        tag(facts, "cone_counts")
        base_hl = tag(cone.base.copy().set_fill(K.YEL, 0.9).set_stroke(K.YEL, 8), "base_hl")
        tip = K.cone_tip(cone)
        tip_hl = tag(Dot(tip, radius=0.2, color=K.GRN), "tip_hl")

        self.play(Create(cone), run_time=1.0)
        with self.narrate(L[0], caption=True):
            self.play(Write(name), run_time=0.8)
            self.play(FadeIn(cream, shift=UP * 0.3), run_time=0.7)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(FadeIn(base_hl), FadeIn(facts[0], shift=RIGHT * 0.3), run_time=0.8)
            self.play(FadeIn(facts[1], shift=RIGHT * 0.3), run_time=0.5)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            self.play(FadeIn(facts[2], shift=RIGHT * 0.3), run_time=0.6)
            self.wait(0.6)
            self.play(GrowFromCenter(tip_hl), Flash(tip, color=K.GRN, line_length=0.3), FadeIn(facts[3], shift=RIGHT * 0.3),
                      run_time=0.8)
        self.wait(1.2)
