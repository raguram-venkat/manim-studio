import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s03_field")


class S03Field(StudioScene):
    def construct(self):
        field, curve, region, lc, ld = G.picture()
        arrows = sorted(field, key=lambda a: np.linalg.norm(a.mid - G.C0))
        with self.narrate(L[0]) as n:
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.03, run_time=max(3.5, n.duration)))
        with self.narrate(L[1]) as n:
            self.play(Create(curve.path), run_time=3)
            self.play(FadeIn(curve[1]), FadeIn(lc), run_time=0.8)
            self.play(FadeIn(region), FadeIn(ld), run_time=1)
        self.wait(1)
