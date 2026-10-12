import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s04_hundred_cm")


class S04HundredCm(StudioScene):
    def construct(self):
        side = 0.24
        cells = [Square(side_length=side, fill_color=G.YEL, fill_opacity=0.9, stroke_color=G.ORG, stroke_width=2)
                 for _ in range(100)]
        blocks = tag(VGroup(*cells).arrange_in_grid(10, 10, buff=0.05).move_to(G.pt(-2.4, 0.6)), "blocks")
        lbl = tag(G.keyword("100 × 1 cm", G.YEL, 48).next_to(blocks, RIGHT, buff=0.8), "label_blocks")
        bw = 12.0 / 100
        row = VGroup(*[Rectangle(width=bw, height=0.5, fill_color=G.YEL, fill_opacity=0.9, stroke_color=G.ORG,
                                 stroke_width=1.5) for _ in range(100)]).arrange(RIGHT, buff=0).move_to(G.pt(0, -0.6))
        stick = tag(RoundedRectangle(width=12.0, height=0.5, corner_radius=0.1, fill_color=G.YEL, fill_opacity=1,
                                     stroke_color=G.ORG, stroke_width=G.THICK).move_to(row), "metre_stick")
        one_m = G.txt("1 m", 40, G.YEL).next_to(stick, DOWN, buff=0.3)
        fact = tag(G.keyword("100 cm = 1 m", G.YEL, 64).move_to(G.pt(0, 1.9)), "fact")

        with self.narrate(L[0], caption=True) as n:
            self.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in cells], lag_ratio=0.02), run_time=1.6)
            self.play(FadeIn(lbl), run_time=0.6)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeOut(lbl), run_time=0.4)
            self.play(LaggedStart(*[Transform(c, r) for c, r in zip(cells, row)], lag_ratio=0.01), run_time=2.2)
            self.play(FadeIn(stick), FadeIn(one_m), run_time=0.6)
            self.remove(blocks)
        G.pause(self, 0.5)
        with self.narrate(L[2], caption=True) as n:
            self.play(FadeIn(fact, scale=1.3), run_time=0.8)
            self.play(Indicate(fact, color=G.ORG), run_time=1.0)
        G.pad_to(self, 12)
