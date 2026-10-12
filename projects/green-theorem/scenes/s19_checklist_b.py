import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s19_checklist_b")


class S19ChecklistB(StudioScene):
    def construct(self):
        title, s1, s2 = G.checklist_title(), G.step(1), G.step(2)
        self.add(title, s1, s2)  # seamless: identical to the last frame of s18
        s3, s4 = G.step(3), G.step(4)
        self.wait(0.5)
        with self.narrate(L[0]) as n:
            self.play(FadeIn(s3, shift=RIGHT * 0.3), run_time=min(1.5, n.duration))
        with self.narrate(L[1]) as n:
            self.play(FadeIn(s4, shift=RIGHT * 0.3), run_time=min(1.5, n.duration))
        self.wait(1.5)
