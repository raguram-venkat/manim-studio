import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s07_tally_count"
L = G.lines(SID)


class S07TallyCount(StudioScene):
    def construct(self):
        table, tallies = G.tally_table()
        tag(table, "table"); tag(tallies, "tallies")
        label = G.big_label("TALLY TABLE", "count in 5s", G.YEL, size=40, sub_size=30).move_to(G.pt(5.0, 2.4))
        mango_n = tag(G.table_count("mango"), "mango_count")
        self.add(table, tallies, label, mango_n)

        tip = tag(G.big_label("Count 5s,", "then add!", G.ORANGE, size=40, sub_size=40).move_to(G.pt(5.0, -0.2)), "tip")
        hl = None
        for line, fruit, rest in zip(L[:3], ["apple", "banana", "grapes"], [1.0, 1.0, 1.0]):
            row = tallies[G.FRUITS.index(fruit)]
            new_hl = G.row_highlight(fruit)
            num = tag(G.table_count(fruit), f"{fruit}_count")
            with self.narrate(line, caption=True) as n:
                self.play(FadeIn(new_hl) if hl is None else Transform(hl, new_hl), run_time=0.5)
                hl = hl or new_hl
                self.play(Indicate(row, color=G.CYAN, scale_factor=1.15), run_time=1.0)
                self.play(FadeIn(num, scale=0.5), run_time=0.6)
            self.wait(0.6)
        with self.narrate(L[3], caption=True) as n:
            self.play(FadeOut(hl), FadeIn(tip, shift=LEFT * 0.3), run_time=0.8)
            for t in tallies[:3]:  # the three rows that have a bundle of five
                self.play(Indicate(t[0], color=G.ORANGE, scale_factor=1.2), run_time=0.5)
        G.finish(self, SID)
