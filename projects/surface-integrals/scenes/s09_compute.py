import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s09_compute")


class S09Compute(StudioScene):
    def construct(self):
        problem = G.problem()
        text = G.problem_text(problem)
        param, ranges, stretch, integral = G.param(), G.ranges(), G.stretch(), G.integral()
        self.add(problem, text, param, ranges, stretch, integral)  # seamless: identical to the last frame of s08
        step_theta = G.step_line(r"2\pi \int_0^{\pi/2} \sin\varphi \, \cos\varphi \, d\varphi", "step_theta")
        step_phi = G.step_line(r"2\pi \cdot \tfrac{1}{2}", "step_phi")
        answer = G.step_line(r"\pi", "answer", color=G.GOOD)
        with self.narrate(L[0]) as n:
            self.play(Indicate(integral[5][3:], color=G.BLUE), run_time=1.2)
            self.play(ReplacementTransform(integral, step_theta), run_time=min(2, n.duration - 1.2))
        with self.narrate(L[1]) as n:
            self.play(Indicate(step_theta[2][3:], color=G.ORANGE), run_time=1.2)
            self.play(ReplacementTransform(step_theta, step_phi), run_time=min(2, n.duration - 1.2))
        with self.narrate(L[2]) as n:
            self.play(ReplacementTransform(step_phi, answer), run_time=1.5)
            box = SurroundingRectangle(answer, color=G.GOOD, buff=0.2)
            self.play(Create(box), run_time=0.8)
        self.wait(1)
