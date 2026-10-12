import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s26_trap_clockwise")


class S26TrapClockwise(StudioScene):
    def construct(self):
        title, t1 = G.traps_title(), G.trap(1)
        circ = Circle(radius=1.0, color=G.BLUE, stroke_width=6).move_to(G.pt(-3.0, -0.4))
        ccw = G.heads([(circ.get_center() + pt_c(t), G.pt(-np.sin(t), np.cos(t))) for t in (0.5, 2.6, 4.6)], G.BLUE, 0.16)
        cw = G.heads([(circ.get_center() + pt_c(t), G.pt(np.sin(t), -np.cos(t))) for t in (0.5, 2.6, 4.6)], G.BAD, 0.16)
        trap_circle = tag(VGroup(circ, ccw), "trap1_circle")
        ans = tag(MathTex(r"2\pi", font_size=90, color=G.BLUE).move_to(G.pt(3.0, -0.4)), "trap1_answer")
        neg = MathTex(r"-2\pi", font_size=90, color=G.BAD).move_to(ans)
        with self.narrate(L[0]):
            self.play(Write(title), run_time=1.5)
        with self.narrate(L[1]):
            self.play(FadeIn(t1, shift=RIGHT * 0.3), Create(circ), FadeIn(ccw), FadeIn(ans), run_time=2)
            self.play(FadeOut(ccw), FadeIn(cw), circ.animate.set_color(G.BAD), ReplacementTransform(ans, neg), run_time=1.5)
        self.play(FadeOut(circ), FadeOut(cw), FadeOut(neg), run_time=1)


def pt_c(t):
    return G.pt(np.cos(t), np.sin(t))
