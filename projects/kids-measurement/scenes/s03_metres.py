import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s03_metres")


class S03Metres(StudioScene):
    def construct(self):
        kw = tag(G.keyword("METRE (m)", G.YEL, 56).move_to(G.pt(0, 3.15)), "keyword")
        d = tag(G.door(4.2).move_to(G.pt(0.2, 0.0)), "door")
        man = tag(G.stickman("stand", at=(-3.6, -1.0), s=1.0), "stickman")
        x = d.get_right()[0] + 0.6
        arr = tag(DoubleArrow(G.pt(x, d.get_bottom()[1]), G.pt(x, d.get_top()[1]), color=G.YEL, stroke_width=7,
                              buff=0, tip_length=0.3), "height_arrow")
        lbl = tag(G.keyword("about 2 m", G.YEL, 50).next_to(arr, RIGHT, buff=0.35), "label_m")

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(d, shift=UP * 0.3), FadeIn(man), Write(kw), run_time=1.4)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(Transform(man, G.repose(man, "point")), run_time=0.5)
            self.play(GrowFromCenter(arr), run_time=1.0)
            self.play(FadeIn(lbl, scale=1.3), run_time=0.7)
            self.play(Indicate(lbl, color=G.ORG), run_time=0.9)
        G.pad_to(self, 8)
