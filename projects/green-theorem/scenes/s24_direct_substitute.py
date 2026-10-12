import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s24_direct_substitute")


class S24DirectSubstitute(StudioScene):
    def construct(self):
        title, param, diff = G.direct_title(), G.param(), G.differentials()
        self.add(title, param, diff)  # seamless: identical to the last frame of s23
        sub = tag(MathTex(r"(\cos t - \sin t)(-\sin t) + (\cos t + \sin t)(\cos t)", font_size=38).move_to(G.pt(0, 0.9)),
                  "substituted")
        exp = MathTex("=", r"-\sin t \cos t", r"+ \sin^2 t + \cos^2 t", r"+ \sin t \cos t", font_size=38)
        exp.move_to(G.pt(0, -0.2))
        crosses = VGroup(Cross(exp[1], stroke_color=G.BAD, stroke_width=5), Cross(exp[3], stroke_color=G.BAD, stroke_width=5))
        crosses.set_stroke(opacity=0)  # struck out later; part of the same element so it is not flagged as a stray line
        expanded = tag(VGroup(exp, crosses), "expanded")
        brace = Brace(exp[2], DOWN, buff=0.1, color=G.ORANGE)
        one = MathTex("= 1", font_size=38, color=G.ORANGE).next_to(brace, DOWN, buff=0.1)
        result = tag(MathTex(r"\int_0^{2\pi} 1\,dt =", r"\boxed{2\pi}", font_size=44, color=G.BLUE).move_to(G.pt(0, -2.0)),
                     "direct_result")
        self.wait(0.5)
        with self.narrate(L[0]):
            self.play(param.animate.scale(0.75).move_to(G.pt(0, 2.6)), diff.animate.scale(0.75).move_to(G.pt(0, 2.0)),
                      run_time=1)
            self.play(Write(sub), run_time=2.5)
        self.play(sub.animate.set_color(G.MUTED), Write(expanded), run_time=2.5)
        with self.narrate(L[1]):
            self.play(crosses.animate.set_stroke(opacity=1), run_time=1.5)
            self.play(GrowFromCenter(brace), FadeIn(one), run_time=1.5)
        with self.narrate(L[2]):
            self.play(Write(result), run_time=2.5)
        self.wait(1)
