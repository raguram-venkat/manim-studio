import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s07_balance")


class S07Balance(StudioScene):
    def construct(self):
        head = tag(G.keyword("WEIGHT", G.PINK_, 56).move_to(G.pt(-4.6, 3.15)), "label_weight")
        b = tag(G.Balance(at=(0, -1.5), arm=3.2, pan_w=2.4), "scale")
        f = tag(G.feather(1.3), "feather")
        f.move_to(b.seat(-1) + UP * 1.2)
        bk = tag(G.book(1.5), "book")
        bk.move_to(b.seat(1) + UP * 1.2)
        heavy = tag(G.keyword("HEAVIER", G.PINK_, 50), "label_heavier")
        light = G.txt("lighter", 34, G.MUTED)

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(head), run_time=1.0)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(b, shift=UP * 0.3), run_time=1.0)
        G.pause(self, 0.5)
        with self.narrate(L[2], caption=True) as n:
            self.play(f.animate.move_to(b.seat(-1), aligned_edge=DOWN), run_time=0.8)
            self.add(bk)
            self.play(bk.animate.move_to(b.seat(1), aligned_edge=DOWN), run_time=0.7)
            self.play(*b.tilt_anims(14, f, bk), run_time=1.2)
        G.pause(self, 0.5)
        with self.narrate(L[3], caption=True) as n:
            heavy.next_to(bk, UP, buff=0.45)
            light.next_to(f, LEFT, buff=0.3)
            self.play(FadeIn(heavy, scale=1.3), FadeIn(light), run_time=0.8)
            self.play(Indicate(heavy, color=G.ORG), run_time=0.9)
        G.pad_to(self, 12)
