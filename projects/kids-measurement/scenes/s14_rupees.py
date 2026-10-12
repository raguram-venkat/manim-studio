import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s14_rupees")


class S14Rupees(StudioScene):
    def construct(self):
        head = tag(G.keyword("MONEY", G.GRN, 56).move_to(G.pt(-4.9, 3.15)), "label_money")
        rs = G.txt("Indian rupees (₹)", 36, G.FG).next_to(head, RIGHT, buff=0.6)
        coins = tag(VGroup(*[G.coin(v, r=0.72) for v in (1, 2, 5, 10)]).arrange(RIGHT, buff=0.7), "coins")
        coins.move_to(G.pt(0.9, 1.3))
        notes = tag(VGroup(*[G.note(v, w=2.4, h=1.2) for v in (10, 20, 50, 100)]).arrange(RIGHT, buff=0.3), "notes")
        notes.move_to(G.pt(0.9, -0.9))
        lc = G.txt("coins", 36, G.GRN).move_to(G.pt(-5.5, 1.3))
        ln = G.txt("notes", 36, G.GRN).move_to(G.pt(-5.5, -0.9))

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(head), run_time=0.9)
            self.play(FadeIn(rs), run_time=0.6)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(lc), LaggedStart(*[FadeIn(c, scale=0.5) for c in coins], lag_ratio=0.5),
                      run_time=max(1.5, n.duration - 0.4))
        G.pause(self, 0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(FadeIn(ln), LaggedStart(*[FadeIn(x, shift=UP * 0.3) for x in notes], lag_ratio=0.5),
                      run_time=max(1.5, n.duration - 0.4))
        G.pad_to(self, 13)
