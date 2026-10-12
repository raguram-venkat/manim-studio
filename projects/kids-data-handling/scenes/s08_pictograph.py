import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s08_pictograph"
L = G.lines(SID)


class S08Pictograph(StudioScene):
    def construct(self):
        title = tag(G.txt("PICTOGRAPH", 60, G.YEL, bold=True).move_to(G.pt(-3.5, 3.2)), "picto_title")
        rows, divider = G.picto_rows(per_picture=1, size=0.62, step=0.8)
        tag(rows, "picto_rows")
        key = tag(G.key_box(1, G.pt(3.7, 2.9), size=0.5), "key1")
        eight = tag(G.txt("8", 52, G.YEL, bold=True).move_to(G.pt(3.2, G.PICTO_ROWS[0])), "mango_eight")
        others = VGroup(*[G.txt(str(G.VOTES[f]), 40, G.FG, bold=True).move_to(G.pt(3.2, y))
                          for f, y in zip(G.FRUITS[1:], G.PICTO_ROWS[1:])])

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(title), Create(divider), run_time=0.8)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(r[0]), LaggedStart(*[FadeIn(p, scale=0.5) for p in r[1]], lag_ratio=0.15))
                                    for r in rows], lag_ratio=0.4), run_time=min(2.6, n.duration - 1.2))
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(key, shift=LEFT * 0.3), run_time=0.8)
            self.play(Indicate(key, color=G.YEL, scale_factor=1.08), run_time=0.8)
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            pics = rows[0][1]
            self.play(LaggedStart(*[Indicate(p, scale_factor=1.4, color=G.YEL) for p in pics], lag_ratio=0.35),
                      run_time=min(2.4, n.duration - 0.9))
            self.play(FadeIn(eight, scale=0.5), run_time=0.5)
        self.play(FadeIn(others), run_time=0.6)
        G.finish(self, SID)
