import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, GREEN, ORANGE, PINK, YEL, cut_lines, frac, friends, pizza, pt, spread, whole_pizza, word


class S07Quarters(StudioScene):
    def construct(self):
        c = pt(-3.2, -1.0)
        pals = tag(friends(4, colors=(CYAN, PINK, GREEN, ORANGE), height=1.6, buff=0.45).move_to(pt(-3.2, 2.0)), "friends4")
        whole = whole_pizza(r=1.45).move_to(c)
        slices = tag(pizza(4, r=1.45).move_to(c), "pizza")
        cuts = cut_lines(4, 1.45, c, start=0)
        q_word = tag(word("one quarter", CYAN, size=60).move_to(pt(3.6, 1.5)), "quarter_word")
        q_label = tag(frac(1, 4, CYAN, size=120).next_to(q_word, DOWN, buff=0.4), "quarter_label")

        with self.narrate("Now four friends share a pizza.", caption=True) as n:
            self.play(LaggedStart(*[FadeIn(p, shift=DOWN * 0.3) for p in pals], lag_ratio=0.25), run_time=1.2)
            self.play(GrowFromCenter(whole), run_time=0.8)
        self.wait(0.8)
        with self.narrate("We cut it into four equal slices.", caption=True) as n:
            self.play(Create(cuts), run_time=1.0)
            self.remove(whole)
            self.add(slices)
            self.play(FadeOut(cuts), spread(slices, 0.15), run_time=0.8)
        self.wait(0.8)
        with self.narrate("Each slice is one quarter.", caption=True) as n:
            v = slices[0].get_center() - c
            self.play(slices[0].animate.shift(0.35 * v / np.linalg.norm(v)), Write(q_word), run_time=1.2)
        self.wait(0.8)
        with self.narrate("One quarter!", caption=True) as n:
            self.play(Write(q_label), run_time=1.0)
        self.wait(2.5)
