import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, FG, GREEN, YEL, frac, pt, roti, word


class S04OneHalf(StudioScene):
    def construct(self):
        c = pt(-3.2, -0.2)
        halves = tag(roti(2, r=1.6).move_to(c), "roti")
        halves[1].shift(RIGHT * 0.25)
        half_word = tag(word("one half", YEL, size=60).move_to(pt(3.4, 1.9)), "half_word")
        half_label = tag(frac(1, 2, YEL, size=120).next_to(half_word, DOWN, buff=0.4), "half_label")
        meaning = tag(word("1 part out of 2 equal parts", CYAN, size=36).move_to(pt(3.4, -2.1)), "meaning")
        self.add(halves)

        with self.narrate("Each equal part is called one half.", caption=True) as n:
            self.play(halves[0].animate.set_color(YEL).shift(LEFT * 0.25), run_time=0.8)
            self.play(Write(half_word), run_time=1.0)
        self.wait(0.8)
        with self.narrate("One half. We write it like this.", caption=True) as n:
            self.play(Indicate(half_word, color=YEL), run_time=0.8)
            self.play(Write(half_label), run_time=1.2)
        self.wait(0.8)
        with self.narrate("One part out of two equal parts.", caption=True) as n:
            self.play(FadeIn(meaning, shift=UP * 0.2), run_time=0.8)
            self.play(Indicate(halves[0], scale_factor=1.05, color=YEL), run_time=0.8)
        self.wait(3.0)
