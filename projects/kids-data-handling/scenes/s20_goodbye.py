import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s20_goodbye"
L = G.lines(SID)


class S20Goodbye(StudioScene):
    def construct(self):
        kw = dict(feet=G.pt(-3.4, -2.3), height=3.8)
        man = tag(G.stickman("stand", **kw), "stickman")
        text = tag(fit(G.txt("Now you can count anything!", 56, G.YEL, bold=True), max_width=12.5).move_to(G.pt(0, 3.0)), "goodbye_text")
        rng = np.random.default_rng(3)
        cols = [G.YEL, G.CYAN, G.PINK, G.GREEN, G.ORANGE]
        spots = [(-5.9, 1.4), (-5.4, -0.6), (-1.2, 1.6), (-0.9, -0.4), (1.6, 0.9), (3.4, -0.5), (4.6, 1.5), (5.8, -1.3), (2.3, -1.8)]
        stars = VGroup(*[Star(5, outer_radius=rng.uniform(0.25, 0.45), inner_radius=0.15, fill_color=cols[i % 5], fill_opacity=1,
                              stroke_width=0).move_to(G.pt(x, y)) for i, (x, y) in enumerate(spots)])
        tag(stars, "stars")
        self.add(man)

        with self.narrate(L[0], caption=True) as n:
            self.play(Transform(man, G.stickman("cheer", **kw)), run_time=0.6)
            self.play(LaggedStart(*[GrowFromCenter(s) for s in stars], lag_ratio=0.1), Write(text), run_time=1.4)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(Transform(man, G.stickman("wave", **kw)), run_time=0.4)
            G.wave(self, man, kw, times=2, run_time=0.3)
        G.finish(self, SID)
