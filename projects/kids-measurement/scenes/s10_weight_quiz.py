import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s10_weight_quiz")


class S10WeightQuiz(StudioScene):
    def construct(self):
        head = G.keyword("Which unit?", G.PINK_, 52).move_to(G.pt(0, 3.15))
        man = tag(G.stickman("puzzled", at=(-5.7, -0.6), s=0.9), "stickman")
        c1 = tag(G.card(G.apple(1.4), "apple", "g", G.PINK_, w=3.4, h=4.1).move_to(G.pt(-2.0, 0.3)), "card_apple")
        c2 = tag(G.card(G.watermelon(1.4), "watermelon", "kg", G.PINK_, w=3.4, h=4.1).move_to(G.pt(1.6, 0.3)),
                 "card_melon")
        c3 = tag(G.card(G.school_bag(1.4), "school bag", "kg", G.PINK_, w=3.4, h=4.1).move_to(G.pt(5.2, 0.3)),
                 "card_bag")

        self.play(FadeIn(man), Write(head), LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c in (c1, c2, c3)],
                                                        lag_ratio=0.3), run_time=1.4)
        with self.narrate(L[0], caption=True) as n:
            self.wait(max(0.1, n.duration - 1.1))
            G.reveal(self, c1)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            G.reveal(self, c2)
        G.pause(self, 0.6)
        with self.narrate(L[2], caption=True) as n:
            G.reveal(self, c3)
            self.play(Transform(man, G.repose(man, "cheer")), run_time=0.5)
        G.pad_to(self, 10)
