import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s10_area_check")


class S10AreaCheck(StudioScene):
    def construct(self):
        area = tag(G.M(r"\iint_S 1 \, dS", "=", r"\int_0^{2\pi} \int_0^{\pi/2} \sin\varphi \, d\varphi \, d\theta",
                       "=", r"2\pi", size=42).move_to(G.pt(0, 0.8)), "area_integral")
        area[4].set_color(G.GOOD)
        half = tag(G.M(r"\text{half a sphere: } 2\pi r^2", "=", r"2\pi", r"\quad (r = 1)", size=42)
                   .move_to(G.pt(0, -0.8)), "half_sphere")
        half[2].set_color(G.GOOD)
        mid = (area[4].get_center() + half[2].get_center()) / 2
        check = tag(VMobject(stroke_color=G.GOOD, stroke_width=8)
                    .set_points_as_corners([G.pt(-0.3, 0), G.pt(-0.1, -0.28), G.pt(0.35, 0.32)])
                    .move_to(mid + RIGHT * 1.4), "check_mark")
        with self.narrate(L[0]) as n:
            self.play(Write(VGroup(*area[:4])), run_time=min(4, n.duration))
        with self.narrate(L[1]) as n:
            self.play(Write(area[4]), run_time=1)
            self.play(Write(half), run_time=2)
            self.play(Indicate(area[4], color=G.GOOD), Indicate(half[2], color=G.GOOD), run_time=1)
            self.play(Create(check), run_time=0.6)
        self.wait(1)
