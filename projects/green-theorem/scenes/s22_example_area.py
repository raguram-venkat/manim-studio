import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s22_example_area")


class S22ExampleArea(StudioScene):
    def construct(self):
        prob, pc, uc, c1 = G.problem(), G.problem_c(), G.unit_circle(), G.check1()
        pq, curl = G.step2_pq(), G.step3_curl()
        self.add(prob, pc, uc, c1, pq, curl)  # seamless: identical to the last frame of s21
        fill = tag(Circle(radius=1.5, fill_color=G.ORANGE, fill_opacity=0.5, stroke_width=0).move_to(G.UC)
                   .set_z_index(-1), "disk_fill")
        area = tag(G.left_at(MathTex(r"\iint_D 2\,dA = 2 \cdot \pi =", r"\boxed{2\pi}", font_size=40, color=G.ORANGE),
                             -1.9), "step4_area")
        self.wait(0.5)
        with self.narrate(L[0]):
            self.play(FadeIn(fill, scale=0.2), run_time=2.5)
        with self.narrate(L[1]):
            self.play(Write(area), run_time=2.5)
        self.wait(1)
