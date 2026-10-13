import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s04_patch_area")


class S04PatchArea(StudioScene):
    def construct(self):
        z = G.zoom_state()
        self.add(*z.values())  # seamless: identical to the last frame of s03
        e = G.edges_state()
        area = tag(G.M(r"\text{area} = \left| \mathbf{r}_u\,du \times \mathbf{r}_v\,dv \right|", size=34)
                   .move_to(G.pt(4.0, 0.4)), "area_label")
        ds = G.ds_formula()
        with self.narrate(L[0]) as n:
            self.play(GrowArrow(e["edge_u"]), FadeIn(e["edge_u_label"]), run_time=1.5)
            self.play(GrowArrow(e["edge_v"]), FadeIn(e["edge_v_label"]), run_time=1.5)
        with self.narrate(L[1]) as n:
            self.play(Indicate(z["big_patch"], color=G.ORANGE, scale_factor=1.05), run_time=1.5)
            self.play(Write(area), run_time=2)
        with self.narrate(L[2]) as n:
            self.play(ReplacementTransform(area, ds), run_time=min(3, n.duration))
        self.wait(1)
