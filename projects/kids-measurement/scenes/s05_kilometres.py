import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s05_kilometres")


class S05Kilometres(StudioScene):
    def construct(self):
        h = tag(G.house(1.2).move_to(G.pt(-5.2, 0.4)), "house")
        sc = tag(G.school(1.0).move_to(G.pt(5.0, 0.4)), "school")
        y = -2.0
        tarmac = RoundedRectangle(width=12.4, height=0.7, corner_radius=0.3, fill_color=GREY_D, fill_opacity=1,
                                  stroke_color=G.FG, stroke_width=4).move_to(G.pt(0, y))
        stripe = DashedLine(G.pt(-5.8, y), G.pt(5.8, y), color=G.YEL, stroke_width=6, dash_length=0.35)
        road = tag(VGroup(tarmac, stripe), "road")
        kw = tag(G.keyword("KILOMETRE (km)", G.YEL, 56).move_to(G.pt(0, 2.9)), "keyword")
        far = G.txt("a long way!", 36, G.ORG).move_to(G.pt(0, 0.4))

        self.play(FadeIn(h), FadeIn(sc), run_time=0.8)
        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(road, shift=RIGHT * 0.5), run_time=1.4)
            self.play(Write(kw), FadeIn(far), run_time=1.0)
        G.pause(self, 0.6)
        self.play(Indicate(kw, color=G.ORG), run_time=1.0)
        G.pad_to(self, 8)
