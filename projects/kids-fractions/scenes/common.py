"""Shared drawings for the kids-fractions scenes: the stickman mascot, food, pies, bars, labels.

Every whole that is cut is built from exactly equal pieces (Sector angles TAU/n, rectangles of width L/n),
except `unfair_roti()`, the deliberate unequal cut.
Fraction labels are always `frac(a, b)` (MathTex), and the word label comes first (`word(...)`).
"""

import numpy as np
from manim import *
from studio.lib import *

# Bright kids palette (manim colour constants + theme).
YEL, CYAN, PINK, GREEN, ORANGE = YELLOW, THEME["accent"], PINK, THEME["good"], ORANGE
FG, MUTED, BAD, PANEL, BG = THEME["fg"], THEME["muted"], THEME["bad"], THEME["panel"], THEME["bg"]
ROTI, ROTI_SPOT, CHOC, CHOC_DARK, CRUST = GOLD_A, GOLD_E, LIGHT_BROWN, DARK_BROWN, ORANGE
OUTLINE = 7

STICK_X, STICK_Y = -5.5, -0.75  # where the stickman stands (centre of his body)


def pt(x, y):
    return np.array([x, y, 0.0])


def word(s, color=FG, size=44, weight=BOLD, max_w=6.0):
    """Big keyword label (plain words, shown before the fraction label)."""
    return fit(Text(s, font=THEME["font"], font_size=size, color=color, weight=weight), max_width=max_w)


def frac(a, b, color=FG, size=96):
    """Fraction label as a stacked fraction, e.g. frac(1, 2)."""
    return MathTex(r"\frac{%s}{%s}" % (a, b), font_size=size, color=color).set_stroke(color, width=2.5)


# ------------------------------------------------------------------ stickman mascot

_ARMS = {  # (elbow, hand) for the left arm (viewer's left) and right arm, in a 2.4-unit-tall figure
    "stand": ((pt(-0.3, -0.05), pt(-0.45, -0.4)), (pt(0.3, -0.05), pt(0.45, -0.4))),
    "wave": ((pt(-0.3, -0.05), pt(-0.45, -0.4)), (pt(0.45, 0.35), pt(0.55, 0.95))),
    "wave2": ((pt(-0.3, -0.05), pt(-0.45, -0.4)), (pt(0.45, 0.35), pt(0.85, 0.8))),
    "point": ((pt(-0.3, -0.05), pt(-0.45, -0.4)), (pt(0.42, 0.3), pt(0.85, 0.35))),
    "puzzled": ((pt(-0.3, -0.05), pt(-0.45, -0.4)), (pt(0.5, 0.3), pt(0.3, 0.72))),
    "cheer": ((pt(-0.4, 0.55), pt(-0.65, 1.0)), (pt(0.4, 0.55), pt(0.65, 1.0))),
}
_SHOULDER = pt(0, 0.25)


class Stickman(VGroup):
    """Friendly stickman. man.to_pose("wave"|"wave2"|"point"|"puzzled"|"cheer"|"stand") -> animation.
    man.shake() -> head-shake animation. Submobjects: face (head, eyes, smile), body, arms, legs, question mark."""

    def __init__(self, color=YEL, height=2.4, pose="stand", **kw):
        super().__init__(**kw)
        self.c, self.h, self.pose = color, height, pose
        w = OUTLINE + 1
        head = Circle(radius=0.36, color=color, stroke_width=w).move_to(pt(0, 0.8))
        eyes = VGroup(Dot(pt(-0.13, 0.86), radius=0.055, color=color), Dot(pt(0.13, 0.86), radius=0.055, color=color))
        happy = pose not in ("puzzled",)
        smile = Arc(radius=0.2 if happy else 0.5, start_angle=-PI / 2 - (0.9 if happy else 0.25),
                    angle=1.8 if happy else 0.5, color=color, stroke_width=w - 2)
        smile.move_to(pt(0, 0.66))
        body = Line(pt(0, 0.44), pt(0, -0.45), color=color, stroke_width=w)
        (le, lh), (re, rh) = _ARMS[pose]
        arms = VGroup(*[VMobject(color=color, stroke_width=w).set_points_as_corners([_SHOULDER, e, h])
                        for e, h in ((le, lh), (re, rh))])
        legs = VGroup(Line(pt(0, -0.45), pt(-0.38, -1.2), color=color, stroke_width=w),
                      Line(pt(0, -0.45), pt(0.38, -1.2), color=color, stroke_width=w))
        q = Text("?", font=THEME["font"], font_size=56, color=color, weight=BOLD).move_to(pt(0.75, 1.25))
        q.set_opacity(1 if pose == "puzzled" else 0)
        self.add(VGroup(head, eyes, smile), body, arms, legs, q)  # self[0] = face (shakes as one)
        self.scale(height / 2.4)

    def posed(self, pose):
        new = Stickman(self.c, self.h, pose)
        new.scale(self[0][0].width / new[0][0].width)
        new.shift(self[0][0].get_center() - new[0][0].get_center())
        return new

    def to_pose(self, pose, run_time=0.5):
        self.pose = pose
        return Transform(self, self.posed(pose), run_time=run_time)

    def shake(self, run_time=1.0):
        return Wiggle(self[0], scale_value=1.0, rotation_angle=0.12 * TAU,
                      n_wiggles=4, run_time=run_time)


def stickman(color=YEL, height=2.8, pose="stand", at=None):
    man = Stickman(color, height, pose)
    man.move_to(pt(STICK_X, STICK_Y) if at is None else at)
    return man


def wave(scene, man, times=2):
    for _ in range(times):
        scene.play(man.to_pose("wave2", 0.3))
        scene.play(man.to_pose("wave", 0.3))


# ------------------------------------------------------------------ food and shapes

def _slice(n, i, r, fill, start, stroke=BG, opacity=1.0):
    return Sector(radius=r, angle=TAU / n, start_angle=start + i * TAU / n, fill_color=fill,
                  fill_opacity=opacity, stroke_color=stroke, stroke_width=OUTLINE)


def pie(n, r=1.3, colored=(), color=CYAN, start=PI / 2, plain=PANEL, stroke=FG):
    """A circle cut into n EQUAL sectors; sectors in `colored` are filled with `color`."""
    g = VGroup(*[_slice(n, i, r, color if i in colored else plain, start, stroke=stroke) for i in range(n)])
    return g


def whole_circle(r=1.3, fill=PANEL, stroke=FG):
    return Circle(radius=r, fill_color=fill, fill_opacity=1, stroke_color=stroke, stroke_width=OUTLINE)


def _spots(center, r, a0, a1, k, seed, color, rad):
    rng = np.random.default_rng(seed)
    dots = VGroup()
    for j in range(k):
        a = a0 + (a1 - a0) * (j + 0.5) / k + rng.uniform(-0.12, 0.12)
        d = r * rng.uniform(0.35, 0.72)
        dots.add(Dot(center + d * np.array([np.cos(a), np.sin(a), 0]), radius=rad, color=color))
    return dots


def roti_piece(n, i, r=1.3, start=PI / 2):
    """One of n EQUAL pieces of a roti: golden sector plus a few brown spots."""
    a0 = start + i * TAU / n
    sec = Sector(radius=r, angle=TAU / n, start_angle=a0, fill_color=ROTI, fill_opacity=1,
                 stroke_color=ROTI_SPOT, stroke_width=OUTLINE)
    return VGroup(sec, _spots(ORIGIN, r, a0, a0 + TAU / n, 3 * 2 // n + 2, 7 + i, ROTI_SPOT, 0.09 * r / 1.3))


def roti(n=1, r=1.3):
    """A roti; n=1 is whole, n=2 is two EQUAL halves (left and right)."""
    if n == 1:
        disc = Circle(radius=r, fill_color=ROTI, fill_opacity=1, stroke_color=ROTI_SPOT, stroke_width=OUTLINE)
        return VGroup(VGroup(disc, _spots(ORIGIN, r, 0, TAU, 8, 7, ROTI_SPOT, 0.09 * r / 1.3)))
    return VGroup(*[roti_piece(n, i, r) for i in range(n)])


def unfair_roti(r=1.3, cut_x=0.55):
    """The deliberate UNEQUAL cut: a vertical chord off-centre -> one big and one small piece."""
    circ = Circle(radius=r)
    big = Intersection(circ, Rectangle(width=2 * r + 1, height=2 * r + 1).move_to(pt(cut_x - r - 0.5, 0)),
                       fill_color=ROTI, fill_opacity=1, stroke_color=ROTI_SPOT, stroke_width=OUTLINE)
    small = Intersection(circ, Rectangle(width=2 * r + 1, height=2 * r + 1).move_to(pt(cut_x + r + 0.5, 0)),
                         fill_color=ROTI, fill_opacity=1, stroke_color=ROTI_SPOT, stroke_width=OUTLINE)
    big_sp = VGroup(*[Dot(pt(x, y), radius=0.09, color=ROTI_SPOT) for x, y in [(-0.6, 0.5), (-0.2, -0.6), (-0.8, -0.3), (0.1, 0.3)]])
    small_sp = VGroup(Dot(pt(0.9, 0.2), radius=0.09, color=ROTI_SPOT))
    return VGroup(VGroup(big, big_sp), VGroup(small, small_sp))


def pizza_slice(n, i, r=1.4, colored=False, color=PINK, start=PI / 2):
    """One of n EQUAL pizza slices: cheese sector, crust arc and pepperoni."""
    a0 = start + i * TAU / n
    fill = color if colored else YEL
    k = min(1.0, r / 1.2)  # thinner lines on small pizzas
    sec = Sector(radius=r, angle=TAU / n, start_angle=a0, fill_color=fill, fill_opacity=1,
                 stroke_color=BG, stroke_width=OUTLINE * k)
    crust = Arc(radius=r, start_angle=a0 + 0.04 / k, angle=TAU / n - 0.08 / k, color=CRUST, stroke_width=(OUTLINE + 5) * k)
    pep = _spots(ORIGIN, r, a0 + 0.15, a0 + TAU / n - 0.15, max(1, 4 // n + 1), 3 + i, BAD, 0.13 * r / 1.4)
    return VGroup(sec, crust, pep)


def pizza(n, r=1.4, colored=(), color=PINK):
    """A pizza cut into n EQUAL slices; slices in `colored` are coloured `color`."""
    return VGroup(*[pizza_slice(n, i, r, i in colored, color) for i in range(n)])


def whole_pizza(r=1.4):
    sec = Circle(radius=r, fill_color=YEL, fill_opacity=1, stroke_width=0)
    crust = Circle(radius=r, color=CRUST, stroke_width=OUTLINE + 5)
    pep = _spots(ORIGIN, r, 0, TAU, 6, 11, BAD, 0.13 * r / 1.4)
    return VGroup(sec, crust, pep)


def knife(a, b, color=FG, w=0.1):
    """A cut line from a to b, drawn as a thin bar (a bare vertical Line has a zero-width box)."""
    d = b - a
    nrm = np.array([-d[1], d[0], 0]) / (np.linalg.norm(d) + 1e-9) * w / 2
    return Polygon(a + nrm, b + nrm, b - nrm, a - nrm, fill_color=color, fill_opacity=1, stroke_width=0)


def cut_lines(n, r, center=ORIGIN, start=PI / 2, color=FG):
    """Knife lines from the centre that split a circle into n EQUAL sectors."""
    g = VGroup()
    u = lambda a: np.array([np.cos(a), np.sin(a), 0])
    if n == 2:
        g.add(knife(center + r * 1.12 * u(start), center - r * 1.12 * u(start), color))
        return g
    for i in range(n):
        a = start + i * TAU / n
        g.add(knife(center, center + r * 1.12 * u(a), color))
    return g


def spread(pieces, d=0.12):
    """Animation: push each sector piece outward from the centre a little, so the cuts show."""
    c = pieces.get_center()
    anims = []
    for p in pieces:
        v = p.get_center() - c
        v = v / (np.linalg.norm(v) + 1e-9)
        anims.append(p.animate.shift(d * v))
    return AnimationGroup(*anims)


def bar(n, length=6.0, height=0.8, colored=(), color=CYAN, plain=PANEL):
    """A bar cut into n EQUAL rectangles, laid left to right."""
    g = VGroup(*[Rectangle(width=length / n, height=height, fill_color=color if i in colored else plain,
                           fill_opacity=1, stroke_color=FG, stroke_width=OUTLINE - 1) for i in range(n)])
    g.arrange(RIGHT, buff=0)
    return g


def choc_bar(n=3, w=1.4, h=2.2):
    """Chocolate bar of n EQUAL pieces; each piece has two little squares pressed in."""
    g = VGroup()
    for i in range(n):
        piece = RoundedRectangle(corner_radius=0.12, width=w, height=h, fill_color=CHOC, fill_opacity=1,
                                 stroke_color=CHOC_DARK, stroke_width=OUTLINE)
        grooves = VGroup(*[RoundedRectangle(corner_radius=0.08, width=w * 0.6, height=h * 0.32, fill_opacity=0,
                                            stroke_color=CHOC_DARK, stroke_width=4).move_to(pt(0, dy * h * 0.22))
                           for dy in (1, -1)])
        g.add(VGroup(piece, grooves))
    g.arrange(RIGHT, buff=0)
    return g


def friends(k, colors=(CYAN, PINK, GREEN, ORANGE), height=1.5, buff=0.35):
    g = VGroup(*[Stickman(colors[i % len(colors)], height) for i in range(k)])
    g.arrange(RIGHT, buff=buff)
    return g


def quiz_square(side=3.2, color=PINK):
    """Square cut into 4 EQUAL small squares (2 x 2); the top-left one coloured."""
    parts = VGroup(*[Square(side_length=side / 2, fill_color=color if i == 0 else PANEL, fill_opacity=1,
                            stroke_color=FG, stroke_width=OUTLINE) for i in range(4)])
    parts.arrange_in_grid(rows=2, cols=2, buff=0)
    return parts
