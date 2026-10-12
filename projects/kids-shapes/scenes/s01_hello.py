import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s01_hello")


class S01Hello(StudioScene):
    def construct(self):
        man = tag(K.Stickman("stand", scale=1.1), "stickman")
        man.shift(K.pt(-5.2, -2.4) - man.feet())
        title = tag(K.txt("Shape Hunt!", 80, K.YEL, bold=True), "title").move_to(K.pt(0, 2.6))
        parade = VGroup(K.flat("circle", 0.85, K.YEL), K.flat("triangle", 0.95, K.PINK),
                        K.flat("square", 0.9, K.CYAN), K.cube(1.4, K.GRN))
        parade.arrange(RIGHT, buff=0.6).move_to(K.pt(1.4, -0.6))
        tag(parade, "shape_parade")

        self.play(FadeIn(man, shift=UP * 0.3), run_time=0.8)
        with self.narrate(L[0], caption=True):
            self.play(man.pose("wave", 0.3))
            K.wave(self, man, 1)
        self.wait(0.6)
        with self.narrate(L[1], caption=True):
            self.play(Write(title), run_time=1.0)
            self.play(LaggedStart(*[GrowFromCenter(m) for m in parade], lag_ratio=0.25), run_time=1.2)
        self.wait(0.6)
        with self.narrate(L[2], caption=True):
            self.play(man.pose("point_right"))
            self.play(Indicate(parade, scale_factor=1.08, color=None), run_time=1)
        self.wait(0.8)
