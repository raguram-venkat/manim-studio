import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import PINK, YEL, frac, pt, quiz_square, stickman, word


class S11QuizAnswer(StudioScene):
    def construct(self):
        c = pt(-0.6, 0.1)
        man = tag(stickman(YEL, pose="puzzled"), "stickman")
        sq = tag(quiz_square().move_to(c), "quiz_square")
        ans_word = tag(word("one quarter", PINK, size=52).move_to(pt(4.2, 1.7)), "answer_word")
        ans_label = tag(frac(1, 4, PINK, size=120).next_to(ans_word, DOWN, buff=0.4), "answer_label")
        self.add(man, sq)

        with self.narrate("It is one quarter!", caption=True) as n:
            self.play(Write(ans_word), man.to_pose("cheer"), run_time=1.0)
            self.play(Write(ans_label), run_time=0.9)
        self.wait(0.8)
        with self.narrate("One part out of four equal parts.", caption=True) as n:
            self.play(Indicate(sq[0], scale_factor=1.1, color=PINK), run_time=1.0)
            self.play(LaggedStart(*[Indicate(p, scale_factor=1.05, color=YEL) for p in sq], lag_ratio=0.3), run_time=1.4)
        self.wait(2.8)
