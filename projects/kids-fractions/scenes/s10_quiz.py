import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, FG, OUTLINE, PANEL, PINK, YEL, knife, pt, quiz_square, stickman, word


class S10Quiz(StudioScene):
    def construct(self):
        c = pt(0.3, 0.1)
        man = tag(stickman(YEL), "stickman")
        whole = Square(side_length=3.2, fill_color=PANEL, fill_opacity=1, stroke_color=FG, stroke_width=OUTLINE).move_to(c)
        sq = tag(quiz_square().move_to(c), "quiz_square")
        cuts = VGroup(knife(c + pt(0, 1.85), c + pt(0, -1.85)), knife(c + pt(-1.85, 0), c + pt(1.85, 0)))
        question = tag(word("Which fraction?", CYAN, size=52).move_to(pt(0.3, 2.65)), "question")
        self.add(man)

        with self.narrate("Look at this square.", caption=True) as n:
            self.play(GrowFromCenter(whole), man.to_pose("point"), run_time=1.0)
        self.wait(0.6)
        with self.narrate("It has four equal parts. One part is coloured.", caption=True) as n:
            self.play(Create(cuts), run_time=1.0)
            self.remove(whole)
            self.add(sq.set_fill(PANEL))
            self.play(FadeOut(cuts), run_time=0.4)
            self.play(sq[0].animate.set_fill(PINK), run_time=0.8)
        self.wait(0.8)
        with self.narrate("Which fraction is coloured?", caption=True) as n:
            self.play(man.to_pose("puzzled"), Write(question), run_time=1.0)
        self.wait(3.3)
