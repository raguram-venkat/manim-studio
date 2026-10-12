import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s18_checklist_a")


class S18ChecklistA(StudioScene):
    def construct(self):
        title, s1, s2 = G.checklist_title(), G.step(1), G.step(2)
        with self.narrate(L[0]):
            self.play(Write(title), run_time=1.5)
        with self.narrate(L[1]) as n:
            self.play(FadeIn(s1, shift=RIGHT * 0.3), run_time=min(1.5, n.duration))
        with self.narrate(L[2]) as n:
            self.play(FadeIn(s2, shift=RIGHT * 0.3), run_time=min(1.5, n.duration))
        self.wait(1)
