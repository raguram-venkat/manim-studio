import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s09_thousand_g")


class S09ThousandG(StudioScene):
    def construct(self):
        b = tag(G.Balance(at=(0, -2.0), arm=3.4, pan_w=2.6), "scale")
        bag = tag(G.kg_bag(1.25), "kg_bag")
        bag.move_to(b.seat(1), aligned_edge=DOWN)
        packs = [G.packet(1.0) for _ in range(10)]
        pile = tag(VGroup(*packs).arrange_in_grid(2, 5, buff=0.06), "packets")
        pile.move_to(b.seat(-1), aligned_edge=DOWN)
        G.set_tilt(b, 12, items_l=pile, items_r=bag)  # the 1 kg bag pulls its side down; the pile spots ride up
        fact = tag(G.keyword("1000 g = 1 kg", G.PINK_, 64).move_to(G.pt(0, 3.2)), "fact")
        ten = G.txt("10 × 100 g", 36, G.PINK_).next_to(pile, UP, buff=0.3)

        self.play(FadeIn(b), FadeIn(bag), run_time=0.8)
        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(fact, scale=1.2), run_time=0.8)
        G.pause(self, 0.5)
        with self.narrate(L[1], caption=True) as n:
            self.play(LaggedStart(*[FadeIn(p, shift=DOWN * 0.6) for p in packs], lag_ratio=0.25), run_time=2.4)
            self.play(FadeIn(ten), run_time=0.4)
            self.play(*b.tilt_anims(0, pile, bag), run_time=1.0)
        G.pause(self, 0.5)
        with self.narrate(L[2], caption=True) as n:
            self.play(Indicate(fact, color=G.ORG), run_time=1.0)
        G.pad_to(self, 12)
