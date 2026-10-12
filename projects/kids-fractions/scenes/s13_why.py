import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, GREEN, PINK, YEL, cut_lines, pizza, pt, whole_pizza, word


class S13Why(StudioScene):
    def construct(self):
        r, y = 1.3, 0.9
        xs = (-4.4, 0, 4.4)
        wholes = [whole_pizza(r).move_to(pt(x, y)) for x in xs]
        cut = [tag(pizza(n, r, colored=(0,), color=PINK).move_to(pt(x, y)), f"pizza{n}") for n, x in zip((2, 3, 4), xs)]
        names = [word(f"{n} parts", CYAN, size=40).move_to(pt(x, y - r - 0.6)) for n, x in zip((2, 3, 4), xs)]
        smaller = tag(word("more parts = smaller parts", GREEN, size=52, max_w=11).move_to(pt(0, -2.1)), "smaller_label")

        with self.narrate("Why? The more equal parts we cut, the smaller each part gets.", caption=True) as n:
            self.play(LaggedStart(*[GrowFromCenter(w) for w in wholes], lag_ratio=0.3), run_time=1.5)
        self.wait(0.6)
        with self.narrate("Two parts. Three parts. Four parts.", caption=True) as n:
            for k, (w, p, nm) in enumerate(zip(wholes, cut, names)):
                lines = cut_lines(k + 2, r, w.get_center(), start=0 if k == 2 else PI / 2)
                self.play(Create(lines), run_time=0.5)
                self.remove(w)
                self.add(p)
                self.play(FadeOut(lines), FadeIn(nm), run_time=0.4)
        self.wait(0.6)
        with self.narrate("The slices get smaller!", caption=True) as n:
            self.play(LaggedStart(*[Indicate(p[0], scale_factor=1.1, color=PINK) for p in cut], lag_ratio=0.4),
                      run_time=1.4)
            self.play(Write(smaller), run_time=1.0)
        self.wait(2.4)
