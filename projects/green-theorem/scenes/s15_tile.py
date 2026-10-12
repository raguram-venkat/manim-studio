import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s15_tile")


class S15Tile(StudioScene):
    def construct(self):
        fa, fb, outer = G.pair_end()
        self.add(fa, fb, outer)  # seamless: identical to the last frame of s14
        region, curve, edge = G.tiled_state()
        inner, arrows = G.inner_edges(G.H0), G.cell_arrows(G.H0)
        grid = tag(VGroup(inner, arrows), "grid")
        pair = VGroup(fa, fb, outer)
        self.wait(0.5)
        with self.narrate(L[0]):
            self.play(pair.animate.scale(0.12).move_to(G.C1 + G.pt(0.3, 0.2)).set_opacity(0), FadeIn(region),
                      FadeIn(curve), run_time=2)
            self.remove(pair)
            self.play(Create(edge), FadeIn(inner), run_time=2)
            self.play(LaggedStart(*[FadeIn(a) for a in arrows], lag_ratio=0.05), run_time=2.5)
        with self.narrate(L[1]):
            self.play(inner.animate.set_stroke(G.FG, 3), run_time=1)
            self.play(FadeOut(inner), FadeOut(arrows), run_time=1.5)
            self.play(ShowPassingFlash(edge.copy().set_stroke(G.FG, 11), time_width=0.6), run_time=2)
        self.wait(1)
