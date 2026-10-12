import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, GREEN, ORANGE, PINK, YEL, choc_bar, frac, friends, knife, pt, word


class S06Thirds(StudioScene):
    def construct(self):
        pals = tag(friends(3, colors=(CYAN, PINK, GREEN), height=1.7, buff=0.6).move_to(pt(-3.2, 1.6)), "friends3")
        bar = tag(choc_bar(3, w=1.3, h=2.0).move_to(pt(-3.2, -1.2)), "choc_bar")
        third_word = tag(word("one third", ORANGE, size=60).move_to(pt(3.6, 1.5)), "third_word")
        third_label = tag(frac(1, 3, ORANGE, size=120).next_to(third_word, DOWN, buff=0.4), "third_label")
        top, bot = bar.get_top()[1] + 0.25, bar.get_bottom()[1] - 0.25
        cuts = VGroup(*[knife(pt(x, top), pt(x, bot)) for x in (bar[0].get_right()[0], bar[1].get_right()[0])])

        with self.narrate("Three friends share a chocolate bar.", caption=True) as n:
            self.play(LaggedStart(*[FadeIn(p, shift=DOWN * 0.3) for p in pals], lag_ratio=0.3), run_time=1.2)
            self.play(FadeIn(bar, shift=UP * 0.3), run_time=0.8)
        self.wait(0.8)
        with self.narrate("We cut it into three equal pieces.", caption=True) as n:
            self.play(Create(cuts), run_time=1.0)
            self.play(FadeOut(cuts), bar[0].animate.shift(LEFT * 0.3), bar[2].animate.shift(RIGHT * 0.3), run_time=0.8)
        self.wait(0.8)
        with self.narrate("Each piece is one third.", caption=True) as n:
            self.play(bar[0].animate.shift(UP * 0.3), Write(third_word), run_time=1.0)
            self.play(bar[0][0].animate.set_stroke(YEL, width=9), run_time=0.4)
        self.wait(0.8)
        with self.narrate("One third!", caption=True) as n:
            self.play(Write(third_label), run_time=1.0)
        self.wait(2.5)
