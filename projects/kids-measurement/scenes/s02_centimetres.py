import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s02_centimetres")


class S02Centimetres(StudioScene):
    def construct(self):
        head = tag(G.keyword("LENGTH", G.YEL, 56).move_to(G.pt(-4.6, 3.15)), "label_length")
        r = tag(G.ruler(15, unit=0.78).move_to(G.pt(0, -1.0)), "ruler")
        x0, u, top = r.x0(), r.unit, r[0].get_top()[1]
        step = Rectangle(width=u, height=0.42, fill_color=G.RED_, fill_opacity=0.6, stroke_width=0)
        step.move_to(G.pt(x0 + u / 2, top - 0.21))
        unit_lbl = G.txt("1 small step = 1 cm", 38, G.YEL).move_to(G.pt(2.6, 3.15))
        pen = tag(G.pencil(15 * u, h=0.42), "pencil")
        pen.move_to(G.pt(x0 + 15 * u / 2, top + 0.55))
        dot = tag(Dot(G.pt(x0, top + 0.18), radius=0.11, color=G.RED_), "counter")
        arrow = DoubleArrow(G.pt(x0, top + 1.25), G.pt(x0 + 15 * u, top + 1.25), color=G.YEL, stroke_width=6,
                            buff=0, tip_length=0.25)
        cm = tag(G.keyword("15 cm", G.YEL, 60).next_to(arrow, UP, buff=0.2), "label_cm")

        with self.narrate(L[0], caption=True) as n:
            self.play(Write(head), Create(r), run_time=1.6)
        G.pause(self)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(step), run_time=0.6)
            self.play(step.animate.shift(RIGHT * u), run_time=0.5)
            self.play(step.animate.shift(RIGHT * u), FadeIn(unit_lbl), run_time=0.6)
        G.pause(self)
        with self.narrate(L[2], caption=True) as n:
            self.play(FadeOut(step), FadeIn(pen, shift=DOWN * 0.4), run_time=0.8)
            self.add(dot)
            self.play(dot.animate.move_to(G.pt(x0 + 15 * u, top + 0.18)),
                      LaggedStart(*[m.animate.set_color(G.RED_) for m in r.nums], lag_ratio=0.15),
                      run_time=max(1.5, n.duration - 1.0), rate_func=linear)
        G.pause(self, 0.6)
        with self.narrate(L[3], caption=True) as n:
            self.play(GrowFromCenter(arrow), FadeIn(cm, scale=1.3), run_time=1.0)
            self.play(Indicate(cm, color=G.ORG), run_time=1.0)
        G.pad_to(self, 15)
