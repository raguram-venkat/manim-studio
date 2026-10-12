import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import BAD, ORANGE, YEL, cut_lines, knife, pt, stickman, unfair_roti, word


class S03Unfair(StudioScene):
    def construct(self):
        c = pt(0.3, -0.3)
        man = tag(stickman(YEL), "stickman")
        pieces = tag(unfair_roti(r=1.5, cut_x=0.65).move_to(c), "unfair_roti")
        cut_x = pieces[0].get_right()[0]
        line = knife(pt(cut_x, c[1] + 1.8), pt(cut_x, c[1] - 1.8))
        big = tag(word("big", ORANGE, size=48), "big_label")
        small = tag(word("small", ORANGE, size=48), "small_label")
        cross = tag(VGroup(knife(pt(-0.6, -0.6), pt(0.6, 0.6), BAD, 0.22), knife(pt(-0.6, 0.6), pt(0.6, -0.6), BAD, 0.22)),
                    "cross").move_to(pt(5.3, -0.3))
        not_eq = tag(word("NOT EQUAL", BAD, size=56).move_to(pt(0.3, 3.1)), "not_equal")
        self.add(man)

        with self.narrate("Now look at this cut.", caption=True) as n:
            self.play(FadeIn(pieces), run_time=0.6)
            self.play(Create(line), run_time=0.8)
        self.wait(0.8)
        with self.narrate("One part is big. One part is small.", caption=True) as n:
            self.play(FadeOut(line), pieces[0].animate.shift(LEFT * 0.5), pieces[1].animate.shift(RIGHT * 0.9), run_time=0.8)
            big.next_to(pieces[0], UP, buff=0.3)
            small.next_to(pieces[1], UP, buff=0.3).align_to(big, DOWN)
            self.play(FadeIn(big, shift=DOWN * 0.2), run_time=0.6)
            self.play(FadeIn(small, shift=DOWN * 0.2), run_time=0.6)
        self.wait(0.8)
        with self.narrate("Not equal, so not halves!", caption=True) as n:
            self.play(Write(not_eq), GrowFromCenter(cross), run_time=1.0)
            self.play(man.shake(), run_time=1.2)
        self.wait(3.0)
