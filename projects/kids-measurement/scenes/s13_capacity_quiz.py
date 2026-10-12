import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s13_capacity_quiz")


class S13CapacityQuiz(StudioScene):
    def construct(self):
        head = G.keyword("Which unit?", G.CYAN, 52).move_to(G.pt(0, 3.15))
        man = tag(G.stickman("puzzled", at=(-5.2, -0.6), s=0.95), "stickman")
        c1 = tag(G.card(G.medicine(1.6), "medicine in a spoon", "ml", G.CYAN, w=3.8, h=4.1).move_to(G.pt(-1.2, 0.3)),
                 "card_medicine")
        c2 = tag(G.card(G.bucket(1.5), "bucket of water", "l", G.CYAN, w=3.8, h=4.1).move_to(G.pt(3.2, 0.3)),
                 "card_bucket")

        self.play(FadeIn(man), Write(head), FadeIn(c1, shift=UP * 0.3), FadeIn(c2, shift=UP * 0.3), run_time=1.0)
        with self.narrate(L[0], caption=True) as n:
            self.wait(max(0.1, n.duration - 1.1))
            G.reveal(self, c1)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            G.reveal(self, c2)
            self.play(Transform(man, G.repose(man, "cheer")), run_time=0.5)
        G.pad_to(self, 8)
