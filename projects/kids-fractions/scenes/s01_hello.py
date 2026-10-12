import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, PINK, YEL, Stickman, pt, roti, stickman, wave, word


class S01Hello(StudioScene):
    def construct(self):
        title = tag(word("Fractions", YEL, size=60).move_to(pt(0, 3.1)), "title")
        man = tag(stickman(YEL), "stickman")
        friend = tag(stickman(PINK, at=pt(5.5, -0.75)), "friend")
        bread = tag(roti(1).move_to(pt(0, -0.4)), "roti")
        question = tag(word("Share it fairly?", CYAN, size=44).move_to(pt(0, 1.75)), "question")

        with self.narrate("Hello, friends!", caption=True) as n:
            self.play(FadeIn(title), FadeIn(man), run_time=0.8)
            wave(self, man, 1)
        self.wait(1.0)
        with self.narrate("I have one round roti.", caption=True) as n:
            self.play(man.to_pose("point"), GrowFromCenter(bread), run_time=1.0)
        self.wait(0.8)
        with self.narrate("My friend wants some too.", caption=True) as n:
            self.play(FadeIn(friend, shift=LEFT * 0.5), run_time=0.8)
            self.play(friend.to_pose("wave"), run_time=0.4)
        self.wait(0.8)
        with self.narrate("How do we share it fairly?", caption=True) as n:
            self.play(man.to_pose("puzzled"), friend.to_pose("stand"), Write(question), run_time=1.2)
        self.wait(2.5)
