import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, GREEN, PINK, YEL, cut_lines, frac, pt, roti, stickman, word


class S17Goodbye(StudioScene):
    def construct(self):
        c = pt(0, -0.4)
        man = tag(stickman(YEL), "stickman")
        friend = tag(stickman(PINK, at=pt(5.5, -0.75)), "friend")
        whole = roti(1, r=1.4).move_to(c)
        halves = tag(roti(2, r=1.4).move_to(c), "roti")
        cut = cut_lines(2, 1.4, c)
        bye = tag(word("Bye bye!", YEL, size=56).move_to(pt(0, -2.2)), "bye")
        self.add(man, friend, whole)

        with self.narrate("Now we can share the roti fairly.", caption=True) as n:
            self.play(Create(cut), run_time=0.9)
            self.remove(whole)
            self.add(halves)
            self.play(FadeOut(cut), run_time=0.4)
        self.wait(0.6)
        with self.narrate("One half for me. One half for my friend.", caption=True) as n:
            self.play(halves[0].animate.shift(LEFT * 2.1), man.to_pose("point"), run_time=1.0)
            self.play(halves[1].animate.shift(RIGHT * 2.1), run_time=1.0)
            tags = tag(VGroup(frac(1, 2, YEL, size=80).next_to(halves[0], UP, buff=0.35),
                              frac(1, 2, PINK, size=80).next_to(halves[1], UP, buff=0.35)), "half_tags")
            self.play(Write(tags), run_time=0.8)
        self.wait(0.6)
        with self.narrate("Hooray! Bye bye!", caption=True) as n:
            self.play(man.to_pose("cheer"), friend.to_pose("cheer"), Write(bye), run_time=1.0)
            self.play(man.to_pose("wave"), friend.to_pose("wave"), run_time=0.4)
            self.play(man.to_pose("wave2"), friend.to_pose("wave2"), run_time=0.4)
        self.wait(2.2)
