import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s01_hello"
L = G.lines(SID)


class S01Hello(StudioScene):
    def construct(self):
        title = tag(G.txt("Data Handling", 64, G.YEL, bold=True).to_edge(UP, buff=0.5), "title")
        kw = dict(feet=G.pt(-3.6, -2.3), height=3.6)
        man = tag(G.stickman("stand", **kw), "stickman")
        question = tag(G.txt("Favourite fruit?", 52, G.CYAN, bold=True).move_to(G.pt(2.4, 1.2)), "question")
        fruits = VGroup(*[G.fruit(f, 0.9) for f in G.FRUITS]).arrange(RIGHT, buff=0.45).move_to(G.pt(2.4, -0.4))

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(title, shift=DOWN * 0.3), FadeIn(man), run_time=1.0)
            self.play(Transform(man, G.stickman("wave", **kw)), run_time=0.4)
            G.wave(self, man, kw, times=2, run_time=0.3)
        self.wait(0.7)
        with self.narrate(L[1], caption=True) as n:
            self.play(Transform(man, G.stickman("stand", **kw)), run_time=0.5)
        self.wait(0.5)
        with self.narrate(L[2], caption=True) as n:
            self.play(Transform(man, G.stickman("puzzled", **kw)), run_time=0.6)
            qm = tag(G.qmark(man, size=96), "question_mark")
            self.play(FadeIn(qm, scale=0.5), Write(question), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(f, scale=0.5) for f in fruits], lag_ratio=0.25), run_time=1.0)
        G.finish(self, SID)
