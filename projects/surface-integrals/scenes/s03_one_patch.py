import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s03_one_patch")


class S03OnePatch(StudioScene):
    def construct(self):
        m = G.top_mobs(extras=True)
        top = [m[k] for k in G.TOP_IDS]
        self.add(*top)  # seamless: identical to the last frame of s02
        z = G.zoom_state()
        with self.narrate(L[0]) as n:
            self.play(FadeIn(m["cell"]), FadeIn(m["patch"]), run_time=0.6)
            self.play(*[G.xf_anim(x) for x in top + [m["cell"], m["patch"]]], run_time=1.6)
            self.play(ReplacementTransform(m["cell"].copy(), z["big_cell"]),
                      FadeIn(z["du_label"]), FadeIn(z["dv_label"]), run_time=1.2)
        self.play(GrowArrow(z["zoom_arrow"][0]), FadeIn(z["zoom_arrow"][1]), run_time=0.8)
        self.wait(0.3)
        with self.narrate(L[1]):  # review note n_0002: a spoken aside at about 5 s
            pass
        with self.narrate(L[2]) as n:
            self.play(ReplacementTransform(m["patch"].copy(), z["big_patch"]), run_time=2)
        self.wait(1)
