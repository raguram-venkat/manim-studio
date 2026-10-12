import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s11_ml_litres")


class S11MlLitres(StudioScene):
    def construct(self):
        head = tag(G.keyword("CAPACITY", G.CYAN, 56).move_to(G.pt(-4.4, 3.15)), "label_capacity")
        sub = G.txt("how much water it holds", 32, G.FG).next_to(head, RIGHT, buff=0.5)
        sp = tag(G.spoon(1.9).move_to(G.pt(-3.6, 1.0)), "spoon")
        lml = tag(G.keyword("MILLILITRE (ml)", G.CYAN, 46).move_to(G.pt(-3.6, -0.5)), "label_ml")
        few = G.txt("a few ml", 34, G.FG).move_to(G.pt(-3.6, -1.4))
        bt = tag(G.bottle(3.0).move_to(G.pt(3.6, 1.0)), "bottle")
        ll = tag(G.keyword("LITRE (l)", G.CYAN, 50).move_to(G.pt(3.6, -1.0)), "label_l")
        one = G.txt("1 l", 34, G.FG).move_to(G.pt(3.6, -1.85))

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(head), run_time=1.0)
            self.play(FadeIn(sub), run_time=0.6)
        G.pause(self, 0.5)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(sp, shift=DOWN * 0.3), run_time=0.7)
            self.play(FadeIn(lml, scale=1.3), FadeIn(few), run_time=0.7)
        G.pause(self, 0.5)
        with self.narrate(L[2], caption=True) as n:
            self.play(FadeIn(bt, shift=DOWN * 0.3), run_time=0.7)
            self.play(FadeIn(ll, scale=1.3), FadeIn(one), run_time=0.7)
        G.pad_to(self, 10)
