import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s16_shop")


class S16Shop(StudioScene):
    def construct(self):
        shop = G.keyword("SHOP", G.GRN, 48).move_to(G.pt(-1.4, 3.2))
        man = tag(G.stickman("stand", at=(-5.8, -0.9), s=0.9), "stickman")
        pen = tag(G.pencil(2.4, h=0.4).move_to(G.pt(-2.8, 2.0)), "pencil")
        p5 = G.keyword("₹5", G.GRN, 50).move_to(G.pt(-2.8, 1.1))
        er = tag(G.eraser(1.3).move_to(G.pt(0.0, 2.0)), "eraser")
        p3 = G.keyword("₹3", G.GRN, 50).move_to(G.pt(0.0, 1.1))
        shelf = Rectangle(width=5.9, height=0.14, fill_color=G.BROWN, fill_opacity=1, stroke_width=0).move_to(G.pt(-1.45, 0.55))
        total = tag(G.keyword("₹5 + ₹3 = ₹8", G.GRN, 58).move_to(G.pt(0.3, -0.35)), "sum")
        nt = tag(G.note(10, w=2.4, h=1.2).move_to(G.pt(4.4, 1.6)), "note")
        pay = G.txt("pay", 32, G.MUTED).next_to(nt, UP, buff=0.25)
        chg = tag(G.keyword("₹10 − ₹8 = ₹2 back", G.ORG, 48).move_to(G.pt(0.3, -1.65)), "change")
        two = G.coin(2, r=0.5).move_to(G.pt(4.4, -1.65))

        self.play(FadeIn(man), FadeIn(shop), Create(shelf), run_time=0.8)
        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(pen, shift=DOWN * 0.3), FadeIn(p5, scale=1.3), run_time=0.9)
            self.wait(max(0.1, n.duration / 2 - 1.2))
            self.play(FadeIn(er, shift=DOWN * 0.3), FadeIn(p3, scale=1.3), run_time=0.9)
        G.pause(self, 0.7)
        with self.narrate(L[1], caption=True) as n:
            self.play(Write(total), run_time=1.4)
            self.play(Indicate(total[-2:], color=G.ORG), run_time=0.8)
        G.pause(self, 0.7)
        with self.narrate(L[2], caption=True) as n:
            self.play(Transform(man, G.repose(man, "point")), FadeIn(nt, shift=LEFT * 0.5), FadeIn(pay), run_time=1.0)
            self.wait(max(0.1, n.duration / 2 - 1.0))
            self.play(FadeIn(chg, scale=1.2), FadeIn(two, shift=LEFT * 0.5), run_time=1.0)
        self.play(Transform(man, G.repose(man, "cheer")), run_time=0.5)
        G.pad_to(self, 17)
