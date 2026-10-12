import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s09_picto_key"
L = G.lines(SID)


class S09PictoKey(StudioScene):
    def construct(self):
        kw = dict(feet=G.pt(-5.2, -2.3), height=3.4)
        man = tag(G.stickman("stand", **kw), "stickman")
        key = tag(G.txt("one picture = 2 votes", 52, G.YEL, bold=True).move_to(G.pt(1.4, 2.8)), "key2")
        whole = tag(G.fruit("mango", 1.5).shift(G.pt(0.0, 1.0)), "whole_icon")
        half = tag(G.fruit("mango", 1.5, half=True).shift(G.pt(0.0, -1.1)), "half_icon")
        eq2 = G.txt("= 2 votes", 52, G.FG, bold=True).next_to(whole, RIGHT, buff=0.5)
        eq1 = G.txt("= 1 vote", 52, G.FG, bold=True).move_to(G.pt(0, half.get_center()[1])).align_to(eq2, LEFT)
        many = VGroup(*[G.fruit("mango", 0.35).shift(G.pt(-3.0 + 0.45 * (i % 6), 1.9 - 0.45 * (i // 6))) for i in range(18)])
        self.add(man)

        with self.narrate(L[0], caption=True) as n:
            self.play(Transform(man, G.stickman("puzzled", **kw)), run_time=0.6)
            qm = G.qmark(man, size=80)
            self.play(FadeIn(qm, scale=0.5), LaggedStart(*[FadeIn(m, scale=0.4) for m in many], lag_ratio=0.08), run_time=1.6)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeOut(many), FadeOut(qm), Transform(man, G.stickman("point", **kw)), run_time=0.6)
            self.play(Write(key), FadeIn(whole, scale=0.6), run_time=1.0)
            self.play(FadeIn(eq2, shift=LEFT * 0.2), run_time=0.6)
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(TransformFromCopy(whole, half), run_time=1.0)
            self.play(FadeIn(eq1, shift=LEFT * 0.2), run_time=0.6)
        G.finish(self, SID)
