import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s14_shared_cancel")


class S14SharedCancel(StudioScene):
    def construct(self):
        left, right, hd, shared, up, down = G.two_squares()
        self.add(left, right, hd, shared, up, down)  # seamless: identical to the last frame of s13
        outer = G.pair_end()[2]
        with self.narrate(L[0]):
            self.play(Indicate(up, color=G.FG), Indicate(down, color=G.FG), run_time=1.5)
            self.play(FadeOut(shared), FadeOut(up), FadeOut(down), left.edges[1].animate.set_stroke(opacity=0),
                      right.edges[3].animate.set_stroke(opacity=0),
                      run_time=1.5)
        with self.narrate(L[1]):
            self.play(Create(outer[0]), FadeIn(outer[1]),
                      *[left.edges[i].animate.set_stroke(opacity=0) for i in (0, 2, 3)],
                      *[right.edges[i].animate.set_stroke(opacity=0) for i in (0, 1, 2)], FadeOut(hd),
                      run_time=3)
        self.wait(1)
