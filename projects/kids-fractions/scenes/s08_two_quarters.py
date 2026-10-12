import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import GREEN, PINK, frac, pizza, pt, word


class S08TwoQuarters(StudioScene):
    def construct(self):
        c, r = pt(-4.3, 0.4), 1.45
        quarters = tag(pizza(4, r=r).move_to(c), "pizza")
        coloured = pizza(4, r=r, colored=(0, 1)).move_to(c)
        tq_word = tag(word("two quarters", PINK, size=48).move_to(pt(4.2, 1.9)), "two_quarters_word")
        tq_label = tag(frac(2, 4, PINK, size=110).next_to(tq_word, DOWN, buff=0.4), "two_quarters_label")
        half = tag(pizza(2, r=r, colored=(0,)).move_to(pt(-0.2, 0.4)), "half_pizza")
        eq = Text("=", font=THEME["font"], font_size=90, color=GREEN, weight=BOLD).move_to(pt(-2.25, 0.4))
        same = tag(word("same as one half", GREEN, size=44).move_to(pt(-2.15, -1.9)), "same_label")
        self.add(quarters)

        with self.narrate("Let's colour two quarters of the pizza.", caption=True) as n:
            self.play(Transform(quarters[0], coloured[0]), run_time=0.8)
            self.play(Transform(quarters[1], coloured[1]), run_time=0.8)
        self.wait(0.8)
        with self.narrate("Two quarters.", caption=True) as n:
            self.play(Write(tq_word), run_time=1.0)
        self.wait(0.5)
        self.play(Write(tq_label), run_time=1.0)
        self.wait(0.8)
        with self.narrate("Look! It is the same as one half.", caption=True) as n:
            self.play(FadeIn(half, shift=LEFT * 0.4), FadeIn(eq), run_time=1.0)
            self.play(Write(same), run_time=1.0)
        self.wait(2.5)
