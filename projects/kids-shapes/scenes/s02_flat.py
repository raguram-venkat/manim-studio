import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s02_flat")


class S02Flat(StudioScene):
    def construct(self):
        label = tag(K.txt("FLAT SHAPES", 72, K.YEL, bold=True), "label_flat").move_to(K.pt(0, 2.75))
        paper = tag(RoundedRectangle(corner_radius=0.15, width=6.4, height=4.0, stroke_color=K.MUTED, stroke_width=4,
                                     fill_color=WHITE, fill_opacity=0.93), "paper")
        paper.rotate(-0.04).move_to(K.pt(-1.8, -0.15))
        kw = dict(stroke_width=9, fill_opacity=0.35)
        shapes = VGroup(Circle(radius=0.75, color=RED, fill_color=RED, **kw),
                        Triangle(color=BLUE_D, fill_color=BLUE_D, **kw).scale(0.95),
                        Square(side_length=1.4, color=GREEN_D, fill_color=GREEN_D, **kw))
        shapes.arrange(RIGHT, buff=0.4)
        fit(shapes, max_width=5.0).move_to(paper)
        tag(shapes, "paper_shapes")
        man = tag(K.Stickman("stand", scale=1.0), "stickman")
        man.shift(K.pt(4.6, -2.4) - man.feet())

        self.play(FadeIn(paper, shift=UP * 0.3), FadeIn(man), run_time=0.8)
        with self.narrate(L[0], caption=True):
            self.play(Write(label), run_time=1.0)
        self.wait(0.6)
        with self.narrate(L[1], caption=True):
            self.play(LaggedStart(*[Create(m) for m in shapes], lag_ratio=0.5), run_time=1.8)
        self.wait(0.6)
        with self.narrate(L[2], caption=True):
            self.play(man.pose("point_left"))
            self.play(Indicate(shapes, scale_factor=1.05, color=None), run_time=0.8)
        self.wait(1.0)
