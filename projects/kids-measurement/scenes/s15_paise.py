import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s15_paise")


class S15Paise(StudioScene):
    def construct(self):
        fact = tag(G.keyword("100 paise = ₹1", G.GRN, 72).move_to(G.pt(0, 0.6)), "fact")
        target = tag(G.keyword("₹10 =", G.GRN, 64).move_to(G.pt(-4.9, 0.1)), "target")
        r = 0.55
        w1 = tag(VGroup(G.coin(10, r=r)).move_to(G.pt(-2.4, 1.4), aligned_edge=LEFT), "way_one")
        or2 = G.txt("or", 34, G.MUTED).move_to(G.pt(-3.2, 0.05))
        w2 = tag(VGroup(*[G.coin(5, r=r) for _ in range(2)]).arrange(RIGHT, buff=0.25)
                 .move_to(G.pt(-2.4, 0.05), aligned_edge=LEFT), "way_two")
        or5 = G.txt("or", 34, G.MUTED).move_to(G.pt(-3.2, -1.3))
        w5 = tag(VGroup(*[G.coin(2, r=r) for _ in range(5)]).arrange(RIGHT, buff=0.25)
                 .move_to(G.pt(-2.4, -1.3), aligned_edge=LEFT), "way_five")
        sums = VGroup(G.txt("₹10", 36, G.FG).next_to(w1, RIGHT, buff=0.6),
                      G.txt("₹5 + ₹5", 36, G.FG).next_to(w2, RIGHT, buff=0.6),
                      G.txt("5 × ₹2", 36, G.FG).next_to(w5, RIGHT, buff=0.5))

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(fact, scale=1.2), run_time=0.9)
            self.play(Indicate(fact, color=G.ORG), run_time=0.9)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(fact.animate.scale(0.75).move_to(G.pt(0, 3.1)), run_time=0.8)
            self.play(FadeIn(target, scale=1.2), run_time=0.7)
        G.pause(self, 0.4)
        with self.narrate(L[2], caption=True) as n:
            part = max(0.9, n.duration / 3 - 0.1)
            self.play(FadeIn(w1, scale=0.5), FadeIn(sums[0]), run_time=part)
            self.play(FadeIn(or2), LaggedStart(*[FadeIn(c, scale=0.5) for c in w2], lag_ratio=0.4), FadeIn(sums[1]),
                      run_time=part)
            self.play(FadeIn(or5), LaggedStart(*[FadeIn(c, scale=0.5) for c in w5], lag_ratio=0.25), FadeIn(sums[2]),
                      run_time=part)
        G.pad_to(self, 14)
