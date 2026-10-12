import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s27_trap_closed_swap")


class S27TrapClosedSwap(StudioScene):
    def construct(self):
        title, t1 = G.traps_title(), G.trap(1)
        self.add(title, t1)  # seamless: identical to the last frame of s26
        t2, t3 = G.trap(2), G.trap(3)
        self.wait(0.5)
        with self.narrate(L[0]) as n:
            self.play(FadeIn(t2, shift=RIGHT * 0.3), run_time=min(2, n.duration))
        with self.narrate(L[1]) as n:
            self.play(FadeIn(t3, shift=RIGHT * 0.3), run_time=min(2, n.duration))
        self.wait(1.5)
