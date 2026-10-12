import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import GREEN, YEL, frac, pizza, pt, stickman, word


class S09ThreeQuarters(StudioScene):
    def construct(self):
        c, r = pt(-1.3, 0.1), 1.6
        man = tag(stickman(YEL), "stickman")
        slices = tag(pizza(4, r=r).move_to(c), "pizza")
        coloured = pizza(4, r=r, colored=(0, 1, 2), color=GREEN).move_to(c)
        tq_word = tag(word("three quarters", GREEN, size=48).move_to(pt(3.9, 1.9)), "three_quarters_word")
        tq_label = tag(frac(3, 4, GREEN, size=110).next_to(tq_word, DOWN, buff=0.4), "three_quarters_label")
        self.add(man, slices)

        with self.narrate("Now colour three quarters.", caption=True) as n:
            self.play(man.to_pose("point"), run_time=0.5)
            for i in range(3):
                self.play(Transform(slices[i], coloured[i]), run_time=0.5)
        self.wait(0.6)
        with self.narrate("Three slices out of four equal slices.", caption=True) as n:
            for i in range(3):
                self.play(Indicate(slices[i], scale_factor=1.08, color=GREEN), run_time=0.5)
            self.play(Write(tq_word), run_time=1.0)
        self.wait(0.8)
        with self.narrate("Three quarters!", caption=True) as n:
            self.play(Write(tq_label), man.to_pose("cheer"), run_time=1.0)
        self.wait(2.2)
