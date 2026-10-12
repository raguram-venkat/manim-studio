import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s19_goodbye")


class S19Goodbye(StudioScene):
    def construct(self):
        man = tag(G.stickman("stand", at=(0, -1.1), s=1.3), "stickman")
        title = tag(G.keyword("Now you can measure anything!", G.YEL, 54).move_to(G.pt(0, 2.9)), "title")
        cols = [G.YEL, G.CYAN, G.PINK_, G.GRN, G.ORG, G.YEL]
        spots = [(-5.2, 1.2), (5.2, 1.2), (-4.0, -1.3), (4.0, -1.3), (-6.0, -0.2), (6.0, -0.2)]
        stars = VGroup(*[Star(n=5, outer_radius=0.35, fill_color=c, fill_opacity=1, stroke_width=0).move_to(G.pt(*p))
                         for c, p in zip(cols, spots)])

        self.play(FadeIn(man), run_time=0.6)
        with self.narrate(L[0], caption=True) as n:
            self.play(Transform(man, G.repose(man, "cheer")), Write(title), run_time=1.2)
            self.play(LaggedStart(*[GrowFromCenter(s) for s in stars], lag_ratio=0.2), run_time=1.2)
        self.play(Transform(man, G.repose(man, "wave")), run_time=0.4)
        G.wave(self, man, times=2)
        G.pad_to(self, 8)
