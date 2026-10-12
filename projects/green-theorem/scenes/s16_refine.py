import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s16_refine")


class S16Refine(StudioScene):
    def construct(self):
        region, curve, edge = G.tiled_state()
        self.add(region, curve, edge)  # seamless: identical to the last frame of s15
        s_label, c_label = G.sum_circ_labels()
        pic = VGroup(region, curve, edge)
        with self.narrate(L[0]):
            self.play(pic.animate.scale(G.REFINE_K, about_point=G.C1), FadeIn(s_label), FadeIn(c_label), run_time=2.5)
        with self.narrate(L[1]):
            for h in (G.H0 / 2, G.H0 / 4):
                inner = G.shrink(G.inner_edges(h))
                new = G.shrink(G.staircase(h).set_z_index(3))
                self.play(FadeIn(inner), run_time=0.7)
                self.play(FadeOut(inner), ReplacementTransform(edge, new), run_time=1.3)
                edge = new
            self.play(FadeOut(edge), curve.animate.set_stroke(opacity=1), run_time=1.5)
        self.wait(1)
