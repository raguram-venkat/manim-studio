import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s06_length_quiz")


class S06LengthQuiz(StudioScene):
    def construct(self):
        head = G.keyword("Which unit?", G.YEL, 52).move_to(G.pt(0, 3.15))
        man = tag(G.stickman("puzzled", at=(-5.7, -0.6), s=0.9), "stickman")
        c1 = tag(G.card(G.eraser(1.6), "eraser", "cm", G.YEL, w=3.4, h=4.1).move_to(G.pt(-2.0, 0.3)), "card_eraser")
        c2 = tag(G.card(G.classroom(2.0), "classroom", "m", G.YEL, w=3.4, h=4.1).move_to(G.pt(1.6, 0.3)), "card_room")
        c3 = tag(G.card(G.trip(2.2), "Grandma's house", "km", G.YEL, w=3.4, h=4.1).move_to(G.pt(5.2, 0.3)),
                 "card_trip")

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(man), Write(head), run_time=1.0)
            self.play(LaggedStart(FadeIn(c1, shift=UP * 0.3), FadeIn(c2, shift=UP * 0.3), FadeIn(c3, shift=UP * 0.3),
                                  lag_ratio=0.3), run_time=1.2)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            G.reveal(self, c1)
        G.pause(self, 0.6)
        with self.narrate(L[2], caption=True) as n:
            G.reveal(self, c2)
        G.pause(self, 0.6)
        with self.narrate(L[3], caption=True) as n:
            G.reveal(self, c3)
            self.play(Transform(man, G.repose(man, "cheer")), run_time=0.5)
        G.pad_to(self, 12)
