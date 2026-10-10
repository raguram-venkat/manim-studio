import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
from common import grad, loss, make_axes

LR = 0.3


class S02Descent(StudioScene):
    def construct(self):
        axes, curve = make_axes()
        tag(axes, "axes")
        tag(curve, "curve")
        self.play(Create(axes), Create(curve), run_time=2)

        w = -1.5
        ball = tag(Dot(axes.c2p(w, loss(w)), radius=0.12, color=THEME["accent2"]), "ball")
        lr_label = tag(Text(f"learning rate = {LR}", font=THEME["mono"], font_size=THEME["small_size"] + 4,
                            color=THEME["accent2"]), "lr_label")
        lr_label.to_corner(UR, buff=0.6)
        self.play(FadeIn(ball, scale=0.5), FadeIn(lr_label), run_time=1)

        with self.narrate("With a small learning rate, each step moves downhill until it settles at the minimum."):
            for _ in range(6):
                new_w = w - LR * grad(w)
                ghost = Dot(ball.get_center(), radius=0.06, color=THEME["accent2"]).set_opacity(0.35)
                self.add(ghost)
                self.play(ball.animate.move_to(axes.c2p(new_w, loss(new_w))), run_time=1.1)
                w = new_w
        self.say("Settles at the minimum, w = 2")
        self.wait(1.4)
