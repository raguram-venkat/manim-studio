import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s10_picto_half"
L = G.lines(SID)
STEP, SIZE = 0.95, 0.7
TOTAL_X = 1.4


class S10PictoHalf(StudioScene):
    def construct(self):
        key = tag(G.key_box(2, G.pt(3.9, 3.05), size=0.55), "key2")
        rows, divider = G.picto_rows(per_picture=2, size=SIZE, step=STEP)
        tag(rows, "picto2_rows")
        legend = VGroup(
            VGroup(G.fruit("mango", 0.55), G.txt("= 2", 36, G.FG, bold=True)).arrange(RIGHT, buff=0.25),
            VGroup(G.fruit("mango", 0.55, half=True), G.txt("= 1", 36, G.FG, bold=True)).arrange(RIGHT, buff=0.25),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(G.pt(4.6, 0.4))
        totals = VGroup(*[G.txt(str(G.VOTES[f]), 48, G.YEL, bold=True).move_to(G.pt(TOTAL_X, y))
                          for f, y in zip(G.FRUITS, G.PICTO_ROWS)])
        tag(totals, "row_totals")
        self.play(FadeIn(key), Create(divider), FadeIn(legend), run_time=0.6)

        # mango: count by twos
        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(rows[0][0]), LaggedStart(*[FadeIn(p, scale=0.5) for p in rows[0][1]], lag_ratio=0.2), run_time=1.0)
            step = max(0.35, (n.duration - 1.3) / 4)
            run = None
            for i, p in enumerate(rows[0][1]):
                t = G.txt(str(2 * (i + 1)), 48, G.YEL, bold=True).move_to(G.pt(TOTAL_X, G.PICTO_ROWS[0]))
                anims = [Indicate(p, scale_factor=1.35, color=G.YEL)]
                anims.append(FadeIn(t) if run is None else Transform(run, t))
                self.play(*anims, run_time=step)
                run = run or t
            self.remove(run)
            self.add(totals[0])
        self.wait(0.5)
        for k, line in enumerate(L[1:], start=1):
            with self.narrate(line, caption=True) as n:
                self.play(FadeIn(rows[k][0]), LaggedStart(*[FadeIn(p, scale=0.5) for p in rows[k][1]], lag_ratio=0.25),
                          run_time=min(1.4, n.duration - 1.0))
                if G.VOTES[G.FRUITS[k]] % 2:
                    self.play(Indicate(rows[k][1][-1], scale_factor=1.35, color=G.YEL), run_time=0.6)
                self.play(FadeIn(totals[k], scale=0.5), run_time=0.4)
            self.wait(0.5)
        G.finish(self, SID)
