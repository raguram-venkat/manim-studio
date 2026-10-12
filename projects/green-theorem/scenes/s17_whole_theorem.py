import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s17_whole_theorem")


class S17WholeTheorem(StudioScene):
    def construct(self):
        region, curve, s_label, c_label = G.refined_state()
        self.add(region, curve, s_label, c_label)  # seamless: identical to the last frame of s16
        formula = G.theorem(colored=True, at=(0, 0.3))
        self.wait(0.5)
        with self.narrate(L[0]):
            self.play(ReplacementTransform(c_label, formula[0]), ReplacementTransform(s_label, formula[2]),
                      FadeIn(formula[1]), FadeOut(region), FadeOut(curve), run_time=3)
        self.wait(2)
