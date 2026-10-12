import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s07_question")


class S07Question(StudioScene):
    def construct(self):
        formula = G.theorem(colored=True)
        question = tag(G.txt(L[0], 32).move_to(G.pt(0, -1.3)), "question")
        fit(question)
        self.play(FadeIn(formula), run_time=1.5)
        with self.narrate(L[0]) as n:
            self.play(FadeIn(question, shift=UP * 0.2), run_time=1)
            self.play(Indicate(formula[1], color=G.FG, scale_factor=1.6), run_time=1.2)
        self.wait(1)
