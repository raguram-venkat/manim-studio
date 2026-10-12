import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s12_thousand_ml")


class S12ThousandMl(StudioScene):
    def construct(self):
        gl = [G.glass(1.35) for _ in range(4)]
        for i, g in enumerate(gl):
            g.move_to(G.pt(-6.0 + 1.75 * i, 0.5))
        labels = VGroup(*[G.txt("250 ml", 26, G.CYAN).next_to(g, DOWN, buff=0.3) for g in gl])
        glasses = tag(VGroup(*gl, labels), "glasses")
        bt = tag(G.bottle(3.6, fill=0.0), "bottle")
        bt.move_to(G.pt(3.6, 0.3))
        one = G.keyword("1 l", G.CYAN, 50).next_to(bt.body, RIGHT, buff=0.5)
        fact = tag(G.keyword("1000 ml = 1 l", G.CYAN, 64).move_to(G.pt(0, 3.1)), "fact")

        self.play(FadeIn(glasses), FadeIn(bt), FadeIn(one), run_time=0.8)
        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(fact, scale=1.2), run_time=0.8)
        G.pause(self, 0.5)
        with self.narrate(L[1], caption=True) as n:
            for k, g in enumerate(gl, start=1):
                self.play(Transform(g.water, G.glass_level(g, 0.0)), Transform(bt.water, G.water_level(bt, k / 4)),
                          Indicate(labels[k - 1], color=G.ORG), run_time=1.0)
        G.pause(self, 0.5)
        with self.narrate(L[2], caption=True) as n:
            self.play(Indicate(fact, color=G.ORG), Indicate(one, color=G.ORG), run_time=1.0)
        G.pad_to(self, 13)
