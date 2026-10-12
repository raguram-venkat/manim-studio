import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, GREEN, ORANGE, PINK, YEL, frac, pie, pt, stickman, word


class S16Recap(StudioScene):
    def construct(self):
        man = tag(stickman(YEL), "stickman")
        title = tag(word("Remember", YEL, size=60).move_to(pt(0.6, 3.1)), "recap_title")
        equal = tag(word("EQUAL parts", GREEN, size=52).move_to(pt(0.6, 1.95)), "recap_equal")
        xs, cols = (-2.4, 0.6, 3.6), (PINK, ORANGE, CYAN)
        pies = VGroup(*[pie(n, 0.7, colored=(0,), color=c).move_to(pt(x, 0.45)) for n, x, c in zip((2, 3, 4), xs, cols)])
        labs = VGroup(*[frac(1, n, c, size=64).move_to(pt(x + 1.25, 0.45)) for n, x, c in zip((2, 3, 4), xs, cols)])
        fracs = tag(VGroup(pies, labs), "recap_fracs")
        smaller = tag(word("more parts = smaller parts", CYAN, size=48, max_w=10).move_to(pt(0.6, -1.3)), "recap_smaller")
        self.add(man)

        with self.narrate("Let's remember.", caption=True) as n:
            self.play(Write(title), man.to_pose("wave"), run_time=0.9)
        self.wait(0.6)
        with self.narrate("A fraction means equal parts.", caption=True) as n:
            self.play(Write(equal), man.to_pose("point"), run_time=1.0)
        self.wait(0.6)
        with self.narrate("Halves, thirds and quarters.", caption=True) as n:
            for p, l in zip(pies, labs):
                self.play(GrowFromCenter(p), Write(l), run_time=0.6)
        self.wait(0.6)
        with self.narrate("More parts means smaller parts.", caption=True) as n:
            self.play(Write(smaller), run_time=1.0)
        self.wait(2.4)
