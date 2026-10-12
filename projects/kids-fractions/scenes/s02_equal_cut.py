import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import FG, GREEN, YEL, cut_lines, pt, roti, stickman, word


class S02EqualCut(StudioScene):
    def construct(self):
        c = pt(0.5, -0.3)
        man = tag(stickman(YEL), "stickman")
        whole = roti(1, r=1.5).move_to(c)
        halves = tag(roti(2, r=1.5).move_to(c), "roti")
        knife = tag(cut_lines(2, 1.5, c), "cut_line")
        same = Text("=", font=THEME["font"], font_size=80, color=GREEN, weight=BOLD).move_to(c)
        label = tag(word("EQUAL PARTS", GREEN, size=56).move_to(pt(0.5, 2.6)), "equal_label")
        self.add(man, whole)

        with self.narrate("Let's cut the roti into two equal parts.", caption=True) as n:
            self.play(Create(knife), run_time=1.2)
            self.remove(whole)
            self.add(halves)
            self.play(FadeOut(knife), halves[0].animate.shift(LEFT * 0.6), halves[1].animate.shift(RIGHT * 0.6),
                      run_time=1.0)
        self.wait(0.8)
        with self.narrate("Both parts are the same size.", caption=True) as n:
            self.play(FadeIn(same, scale=0.5), Indicate(halves[0], color=GREEN, scale_factor=1.05), run_time=1.0)
            self.play(Indicate(halves[1], color=GREEN, scale_factor=1.05), run_time=0.8)
        self.wait(0.8)
        with self.narrate("Equal parts. That is fair!", caption=True) as n:
            self.play(Write(label), man.to_pose("point"), run_time=1.0)
            self.play(man.to_pose("cheer"), run_time=0.5)
        self.wait(3.5)
