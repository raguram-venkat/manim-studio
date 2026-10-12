import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import BAD, CYAN, GREEN, PINK, YEL, pizza, pt, stickman, word


class S15SameSize(StudioScene):
    def construct(self):
        man = tag(stickman(YEL), "stickman")
        careful = word("Be careful!", BAD, size=52).move_to(pt(0.5, 3.0))
        tiny = tag(pizza(2, 0.55, colored=(0,), color=PINK).move_to(pt(-2.0, 0.3)), "tiny_pizza")
        huge = tag(pizza(4, 1.9, colored=(0,), color=CYAN).move_to(pt(3.0, 0.3)), "huge_pizza")
        tiny_lab = word("half", PINK, size=40).next_to(tiny, DOWN, buff=0.35)
        huge_lab = word("quarter", CYAN, size=40).next_to(huge, DOWN, buff=0.25)
        not_fair = tag(word("Not fair to compare!", BAD, size=52, max_w=9).move_to(pt(0.5, 3.0)), "not_fair")
        rule = tag(word("SAME SIZE wholes", GREEN, size=52, max_w=9).move_to(pt(0.5, 3.0)), "rule_label")
        self.add(man)

        with self.narrate("Be careful!", caption=True) as n:
            self.play(Write(careful), man.to_pose("point"), run_time=0.8)
        self.wait(0.6)
        with self.narrate("This is half of a tiny pizza. This is a quarter of a huge pizza.", caption=True) as n:
            self.play(GrowFromCenter(tiny), FadeIn(tiny_lab), run_time=1.0)
            self.wait(0.8)
            self.play(GrowFromCenter(huge), FadeIn(huge_lab), run_time=1.0)
        self.wait(0.6)
        with self.narrate("Not fair to compare!", caption=True) as n:
            self.play(ReplacementTransform(careful, not_fair), man.to_pose("stand"), run_time=0.8)
            self.play(man.shake(), run_time=1.0)
        self.wait(0.6)
        with self.narrate("Compare only when the wholes are the same size.", caption=True) as n:
            self.play(ReplacementTransform(not_fair, rule), run_time=0.8)
            self.play(man.to_pose("point"), run_time=0.5)
        self.wait(2.2)
