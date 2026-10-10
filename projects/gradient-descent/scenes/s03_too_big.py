import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
from common import grad, loss, make_axes

LR = 1.15


class S03TooBig(StudioScene):
    def construct(self):
        axes, curve = make_axes()
        tag(axes, "axes")
        tag(curve, "curve")
        self.add(axes, curve)

        w = 1.0
        ball = tag(Dot(axes.c2p(w, loss(w)), radius=0.12, color=THEME["bad"]), "ball")
        lr_label = tag(Text(f"learning rate = {LR}", font=THEME["mono"], font_size=THEME["small_size"] + 4,
                            color=THEME["bad"]), "lr_label")
        lr_label.to_corner(UR, buff=0.6)
        self.play(FadeIn(ball, scale=0.5), FadeIn(lr_label), run_time=1)

        with self.narrate("Too large a step overshoots the minimum and the loss grows."):
            for _ in range(4):
                new_w = w - LR * grad(w)
                start, end = ball.get_center(), axes.c2p(new_w, loss(new_w))
                path = Line(start, end, color=THEME["bad"], stroke_width=2).set_opacity(0.6)
                self.play(Create(path), ball.animate.move_to(end), run_time=1.3)
                w = new_w

        warning = tag(Text("too large: it diverges", font=THEME["font"], font_size=THEME["body_size"],
                           color=THEME["bad"]), "warning")
        warning.move_to([0, self.caption_y, 0])  # bottom band, clear of the curve
        self.play(FadeIn(warning, shift=UP * 0.2), run_time=0.8)
        self.wait(2)
