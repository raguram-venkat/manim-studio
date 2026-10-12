import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s11_solid")


class S11Solid(StudioScene):
    def construct(self):
        label = tag(K.txt("SOLID SHAPES", 72, K.GRN, bold=True), "label_solid").move_to(K.pt(0, 2.95))
        floor = K.floor_line(-6.5, 6.5, -2.43)
        man = tag(K.Stickman("stand", scale=1.0), "stickman")
        man.shift(K.pt(-2.8, -2.4) - man.feet())
        bx = tag(K.box(1.3, 1.0, 0.8, K.ORG), "box")
        bx.move_to(K.pt(-1.0, -2.4), aligned_edge=DOWN)
        facts = VGroup(K.txt("You can hold it", 46, K.FG), K.txt("It takes up space", 46, K.FG))
        facts.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(K.pt(0.9, 0.2), aligned_edge=LEFT)

        self.play(FadeIn(man), Create(floor), FadeIn(bx, shift=DOWN * 0.3), run_time=0.8)
        with self.narrate(L[0], caption=True):
            self.play(Write(label), run_time=0.9)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            self.play(man.pose("hold_up", 0.6), bx.animate.move_to(K.pt(-2.8, 0.62), aligned_edge=DOWN),
                      run_time=1.0)
            self.play(FadeIn(facts[0], shift=RIGHT * 0.3), run_time=0.6)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            ghost = SurroundingRectangle(bx, color=K.YEL, buff=0.12, stroke_width=5, corner_radius=0.1)
            self.play(Create(ghost), FadeIn(facts[1], shift=RIGHT * 0.3), run_time=0.8)
            self.play(FadeOut(ghost), run_time=0.4)
        self.wait(1.0)
