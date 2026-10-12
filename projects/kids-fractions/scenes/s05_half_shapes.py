import sys
from pathlib import Path

from manim import *
from studio.lib import *

sys.path.insert(0, str(Path(__file__).parent))
from common import CYAN, FG, GREEN, OUTLINE, ORANGE, PANEL, PINK, YEL, frac, knife, pt


def _piece(points, color):
    return Polygon(*points, fill_color=color, fill_opacity=1, stroke_color=FG, stroke_width=OUTLINE,
                   joint_type=LineJointType.ROUND)


class S05HalfShapes(StudioScene):
    def construct(self):
        y = 0.6
        # square, cut down the middle into two EQUAL rectangles
        sc, a = pt(-4.4, y), 1.15
        sq = tag(VGroup(_piece([sc + pt(-a, a), sc + pt(0, a), sc + pt(0, -a), sc + pt(-a, -a)], YEL),
                        _piece([sc + pt(0, a), sc + pt(a, a), sc + pt(a, -a), sc + pt(0, -a)], CYAN)), "square_halves")
        sq_whole = Square(side_length=2 * a, fill_color=PANEL, fill_opacity=1, stroke_color=FG,
                          stroke_width=OUTLINE).move_to(sc)
        # circle, cut across into two EQUAL half discs
        cc, r = pt(0, y), 1.2
        circ = tag(VGroup(*[Sector(radius=r, angle=PI, start_angle=s0, fill_color=col, fill_opacity=1,
                                   stroke_color=FG, stroke_width=OUTLINE).shift(cc) for s0, col in ((0, PINK), (PI, GREEN))]),
                   "circle_halves")
        circ_whole = Circle(radius=r, fill_color=PANEL, fill_opacity=1, stroke_color=FG, stroke_width=OUTLINE).move_to(cc)
        # rectangle, cut corner to corner into two EQUAL triangles
        rc, w, h = pt(4.4, y), 1.55, 0.95
        rect = tag(VGroup(_piece([rc + pt(-w, h), rc + pt(w, h), rc + pt(-w, -h)], ORANGE),
                          _piece([rc + pt(w, h), rc + pt(w, -h), rc + pt(-w, -h)], CYAN)), "rect_halves")
        rect_whole = Rectangle(width=2 * w, height=2 * h, fill_color=PANEL, fill_opacity=1, stroke_color=FG,
                               stroke_width=OUTLINE).move_to(rc)
        tags = tag(VGroup(*[frac(1, 2, col, size=80).move_to(pt(x, -1.65)) for x, col in ((-4.4, YEL), (0, PINK), (4.4, ORANGE))]),
                   "half_tags")

        def cut(whole, halves, p0, p1):
            k = knife(p0, p1)
            self.play(Create(k), run_time=0.8)
            self.remove(whole)
            self.play(FadeIn(halves), FadeOut(k), run_time=0.5)

        with self.narrate("Shapes can be cut into two equal parts too.", caption=True) as n:
            self.play(LaggedStart(GrowFromCenter(sq_whole), GrowFromCenter(circ_whole), GrowFromCenter(rect_whole),
                                  lag_ratio=0.3), run_time=1.5)
        self.wait(0.5)
        with self.narrate("A square, cut down the middle.", caption=True) as n:
            cut(sq_whole, sq, sc + pt(0, a + 0.3), sc + pt(0, -a - 0.3))
        self.wait(0.5)
        with self.narrate("A circle, cut across.", caption=True) as n:
            cut(circ_whole, circ, cc + pt(-r - 0.3, 0), cc + pt(r + 0.3, 0))
        self.wait(0.5)
        with self.narrate("A rectangle, cut corner to corner.", caption=True) as n:
            cut(rect_whole, rect, rc + pt(-w, -h), rc + pt(w, h))
        self.wait(0.5)
        with self.narrate("Each part is one half.", caption=True) as n:
            self.play(LaggedStart(*[Write(t) for t in tags], lag_ratio=0.4), run_time=1.5)
        self.wait(2.0)
