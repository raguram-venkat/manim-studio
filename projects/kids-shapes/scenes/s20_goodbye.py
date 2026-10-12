import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s20_goodbye")


class S20Goodbye(StudioScene):
    def construct(self):
        man = tag(K.Stickman("stand", scale=1.2), "stickman")
        man.shift(K.pt(-3.8, -2.35) - man.feet())
        word = K.txt("Shape Detective!", 56, K.YEL, bold=True)
        frame = RoundedRectangle(corner_radius=0.3, width=word.width + 0.8, height=word.height + 0.7,
                                 color=K.YEL, stroke_width=8)
        badge = tag(VGroup(frame, word), "badge").move_to(K.pt(2.0, 0.6))
        bits = [("circle", K.PINK, (-0.6, 2.7)), ("triangle", K.CYAN, (2.0, 2.8)), ("square", K.GRN, (4.6, 2.6)),
                ("hexagon", K.ORG, (6.4, 2.0)), ("pentagon", K.PUR, (6.2, -1.3)), ("circle", K.YEL, (0.6, -1.4)),
                ("triangle", K.ORG, (2.9, -1.6)), ("square", K.PINK, (-1.4, -0.9)), ("hexagon", K.CYAN, (-6.2, 1.9))]
        confetti = VGroup(*[K.flat(k, 0.28, c, fill=0.7).set_stroke(width=5).move_to(K.pt(*p)).rotate(0.3 * i)
                            for i, (k, c, p) in enumerate(bits)])
        tag(confetti, "confetti")

        self.play(FadeIn(man), run_time=0.6)
        with self.narrate(L[0], caption=True):
            self.play(man.pose("cheer", 0.4))
            self.play(man.animate.shift(UP * 0.5), run_time=0.25, rate_func=there_and_back)
            self.play(man.animate.shift(UP * 0.5), run_time=0.25, rate_func=there_and_back)
        self.wait(0.4)
        with self.narrate(L[1], caption=True):
            self.play(GrowFromCenter(badge), LaggedStart(*[GrowFromCenter(c) for c in confetti], lag_ratio=0.08),
                      run_time=1.2)
            self.play(man.animate.shift(UP * 0.5), run_time=0.3, rate_func=there_and_back)
        self.wait(2.6)
