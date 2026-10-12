import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s06_tally_table"
L = G.lines(SID)


class S06TallyTable(StudioScene):
    def construct(self):
        table, tallies = G.tally_table()
        tag(table, "table"); tag(tallies, "tallies")
        hl = tag(G.row_highlight("mango"), "mango_highlight")
        mango = tallies[0]  # VGroup(bundle, extra lines)
        label = G.big_label("TALLY TABLE", "count in 5s", G.YEL, size=40, sub_size=30).move_to(G.pt(5.0, 2.4))

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeIn(table[0]), FadeIn(table[1]), Write(table[2]), FadeIn(label), run_time=1.0)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(nm, shift=RIGHT * 0.2), Create(t))
                                    for nm, t in zip(table[3], tallies)], lag_ratio=0.35), run_time=min(2.2, n.duration - 1.4))
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.add_foreground_mobjects()
            self.play(FadeIn(hl), run_time=0.5)
            self.play(Indicate(mango[0], color=G.ORANGE, scale_factor=1.25), run_time=1.0)
            self.play(Indicate(mango[1], color=G.CYAN, scale_factor=1.25), run_time=1.0)
        self.wait(0.6)
        count = G.table_count("mango", 5)
        tag(count, "mango_count")
        with self.narrate(L[2], caption=True) as n:
            step = max(0.4, (n.duration - 0.6) / 5)
            self.play(Indicate(mango[0], color=G.ORANGE, scale_factor=1.15), FadeIn(count, scale=0.6), run_time=step)
            for i, v in enumerate((6, 7, 8)):
                nxt = tag(G.table_count("mango", v), "mango_count")
                self.play(Indicate(mango[1][i], color=G.CYAN, scale_factor=1.4), Transform(count, nxt), run_time=step)
            self.play(Circumscribe(count, color=G.YEL, shape=Circle), run_time=step)
        G.finish(self, SID)
