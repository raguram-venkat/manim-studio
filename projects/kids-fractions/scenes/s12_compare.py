import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, GREEN, PINK, YEL, cut_lines, frac, pizza, pizza_slice, pt, whole_pizza, word


class S12Compare(StudioScene):
    def construct(self):
        r = 1.1
        cl, cr = pt(-3.6, 1.5), pt(3.6, 1.5)
        wl, wr = whole_pizza(r).move_to(cl), whole_pizza(r).move_to(cr)
        halves = tag(pizza(2, r).move_to(cl), "pizza_halves")
        quarters = tag(pizza(4, r).move_to(cr), "pizza_quarters")
        cuts = VGroup(cut_lines(2, r, cl), cut_lines(4, r, cr, start=0))
        half_col = pizza_slice(2, 0, r, True, PINK).move_to(halves[0])
        quart_col = pizza_slice(4, 0, r, True, CYAN).move_to(quarters[0])
        bigger = tag(word("one half is BIGGER", GREEN, size=48).move_to(pt(0, 3.3)), "bigger_label")

        with self.narrate("Here are two pizzas of the same size.", caption=True) as n:
            self.play(GrowFromCenter(wl), GrowFromCenter(wr), run_time=1.0)
        self.wait(0.6)
        with self.narrate("One has two equal parts. One has four equal parts.", caption=True) as n:
            self.play(Create(cuts), run_time=1.2)
            self.remove(wl, wr)
            self.add(halves, quarters)
            self.play(FadeOut(cuts), Transform(halves[0], half_col), Transform(quarters[0], quart_col), run_time=0.8)
        self.wait(0.6)
        with self.narrate("Put one half next to one quarter.", caption=True) as n:
            self.play(halves[0].animate.align_to(pt(-0.3, -2.3), DR),
                      quarters[0].animate.align_to(pt(0.3, -2.3), DL), run_time=1.2)
            half_tag = tag(frac(1, 2, PINK, size=96).next_to(halves[0], LEFT, buff=0.5), "half_tag")
            quarter_tag = tag(frac(1, 4, CYAN, size=96).next_to(quarters[0], RIGHT, buff=0.5), "quarter_tag")
            self.play(Write(half_tag), Write(quarter_tag), run_time=0.8)
        self.wait(0.6)
        with self.narrate("One half is bigger!", caption=True) as n:
            self.play(Write(bigger), Indicate(halves[0], scale_factor=1.08, color=PINK), run_time=1.0)
        self.wait(2.6)
