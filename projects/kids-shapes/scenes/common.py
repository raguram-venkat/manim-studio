"""Shared drawings for the kids-shapes scenes: the stickman mascot, big labels and the solid shapes.

Scene files import this as `import common as K` (the linter only resolves explicit names).
Solids are flat 2D drawings (front face + lighter top + shaded side), never 3D scenes.
Colours: circle yellow, triangle pink, square cyan, rectangle green, pentagon orange, hexagon purple.
"""

from pathlib import Path

import numpy as np
import yaml
from manim import *
from studio.lib import *

FG, MUTED, BG, THEME_PANEL = THEME["fg"], THEME["muted"], THEME["bg"], THEME["panel"]
CYAN, YEL, PINK, GRN, ORG, PUR = THEME["accent"], YELLOW, PINK, GREEN, ORANGE, PURPLE
RED_K, BROWN = RED, "#a0522d"
LINE_W = 8


def lines(scene_id):
    """Narration lines of a scene, straight from the storyboard (so they are always verbatim)."""
    sb = yaml.safe_load((Path(__file__).parent.parent / "storyboard.yaml").read_text())
    return next(s["narration"] for s in sb["scenes"] if s["id"] == scene_id)


def pt(x, y):
    return np.array([x, y, 0.0])


def txt(s, size=36, color=FG, bold=False):
    return Text(s, font=THEME["font"], font_size=size, color=color, weight=BOLD if bold else NORMAL)


def big_label(name, detail=None, color=YEL, size=60, detail_size=38):
    """BIG keyword label: the shape name, with an optional line of facts underneath (left aligned)."""
    head = txt(name, size, color, bold=True)
    if detail is None:
        return VGroup(head)
    lines_ = [txt(d, detail_size, FG) for d in ([detail] if isinstance(detail, str) else detail)]
    g = VGroup(head, *lines_).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
    return g


def count_badge(n, color=FG, size=34, radius=0.28):
    """A number in a filled circle (used to count sides and corners)."""
    c = Circle(radius=radius, color=color, fill_color=BG, fill_opacity=1, stroke_width=5)
    t = txt(str(n), size, color, bold=True).move_to(c)
    return VGroup(c, t)


# ------------------------------------------------------------------ the stickman

# Pose = (left hand, right hand) offsets from the shoulder, plus mouth style. Units at scale 1 (2.9 tall).
SHOULDER = pt(0, 1.75)
POSES = {
    "stand": ((-0.55, -0.85), (0.55, -0.85), "smile"),
    "wave": ((-0.55, -0.85), (0.75, 0.75), "smile"),
    "wave2": ((-0.55, -0.85), (0.25, 0.95), "smile"),
    "point_right": ((-0.55, -0.85), (1.05, 0.15), "smile"),
    "point_left": ((-1.05, 0.15), (0.55, -0.85), "smile"),
    "puzzled": ((-0.55, -0.85), (0.35, 0.75), "flat"),
    "cheer": ((-0.75, 0.85), (0.75, 0.85), "big"),
    "hold_up": ((-0.4, 1.25), (0.4, 1.25), "big"),
}


class Stickman(VGroup):
    """Friendly stickman: round head, smile, thick lines. Feet at the local origin before moving.

    man = K.Stickman("wave", scale=0.8).move_to(...)
    self.play(man.pose("wave2"))          # change pose (Transform to the same structure)
    """

    def __init__(self, pose="stand", scale=1.0, color=FG, **kw):
        super().__init__(**kw)
        self.k, self.color = scale, color
        self._build(pose)

    def _parts(self, pose):
        lh, rh, mouth = POSES[pose]
        c = self.color
        sh = SHOULDER
        head_c = pt(0, 2.45)
        head = Circle(radius=0.45, color=c, stroke_width=LINE_W, fill_color=BG, fill_opacity=1).move_to(head_c)
        eyes = VGroup(Dot(head_c + pt(-0.16, 0.08), radius=0.06, color=c),
                      Dot(head_c + pt(0.16, 0.08), radius=0.06, color=c))
        if mouth == "flat":
            m = Line(head_c + pt(-0.14, -0.18), head_c + pt(0.14, -0.14), color=c, stroke_width=5)
        else:
            ang = 1.6 if mouth == "smile" else 2.4
            m = Arc(radius=0.22 if mouth == "smile" else 0.24, start_angle=-PI / 2 - ang / 2, angle=ang,
                    color=c, stroke_width=5).move_to(head_c + pt(0, -0.15))
        body = Line(pt(0, 2.0), pt(0, 0.85), color=c, stroke_width=LINE_W)
        arm_l = Line(sh, sh + pt(*lh), color=c, stroke_width=LINE_W)
        arm_r = Line(sh, sh + pt(*rh), color=c, stroke_width=LINE_W)
        leg_l = Line(pt(0, 0.85), pt(-0.45, 0), color=c, stroke_width=LINE_W)
        leg_r = Line(pt(0, 0.85), pt(0.45, 0), color=c, stroke_width=LINE_W)
        return [body, arm_l, arm_r, leg_l, leg_r, head, eyes, m]

    def _build(self, pose):
        self.add(*self._parts(pose))
        self.scale(self.k, about_point=ORIGIN)

    def pose(self, name, run_time=0.5):
        target = Stickman(name, self.k, self.color)
        target.shift(self.feet() - target.feet())
        return Transform(self, target, run_time=run_time)

    def feet(self):
        return (self[3].get_end() + self[4].get_end()) / 2

    def head(self):
        return self[5]

    def hand(self, side="right"):
        return self[2 if side == "right" else 1].get_end()


def question_mark(man, color=YEL):
    return txt("?", int(64 * man.k), color, bold=True).next_to(man.head(), UR, buff=0.05)


def wave(scene, man, times=2):
    for _ in range(times):
        scene.play(man.pose("wave2", 0.3))
        scene.play(man.pose("wave", 0.3))


# ------------------------------------------------------------------ flat shapes

def flat(kind, size=1.0, color=YEL, fill=0.4):
    """Big rounded-looking flat shapes with thick outlines. size ~ radius."""
    kw = dict(color=color, stroke_width=LINE_W, fill_color=color, fill_opacity=fill)
    if kind == "circle":
        m = Circle(radius=size, **kw)
    elif kind == "triangle":
        m = Triangle(**kw).scale(size * 1.1)
    elif kind == "square":
        m = Square(side_length=size * 1.7, **kw)
    elif kind == "rectangle":
        m = Rectangle(width=size * 2.6, height=size * 1.4, **kw)
    elif kind == "pentagon":
        m = RegularPolygon(5, **kw).scale(size)
    elif kind == "hexagon":
        m = RegularPolygon(6, **kw).scale(size)
    else:
        raise ValueError(kind)
    m.joint_type = LineJointType.ROUND
    return m


def floor_line(x0, x1, y, color=MUTED, thick=0.07):
    """A floor as a thin filled bar (a flat Line has a zero-height box, which the checker reads as off-frame)."""
    return Rectangle(width=x1 - x0, height=thick, stroke_width=0, fill_color=color, fill_opacity=1).move_to(
        pt((x0 + x1) / 2, y))


def outward(p, c, d):
    v = p - c
    return p + d * v / np.linalg.norm(v)


def count_sides(scene, poly, glow=YEL, badge_color=FG, d=0.6, run=0.45, radius=0.28, size=34):
    """Light up each side in turn with a number badge outside it. Returns VGroup(glows, badges)."""
    vs = poly.get_vertices()
    c = poly.get_center()
    glows, badges = VGroup(), VGroup()
    for i in range(len(vs)):
        a, b = vs[i], vs[(i + 1) % len(vs)]
        g = Line(a, b, color=glow, stroke_width=LINE_W + 6)
        bd = count_badge(i + 1, badge_color, size, radius).move_to(outward((a + b) / 2, c, d))
        scene.play(Create(VGroup(g, bd)), run_time=run)  # one group: a lone flat Line reads as off-frame
        glows.add(g)
        badges.add(bd)
    return VGroup(glows, badges)


def count_corners(scene, poly, color=GRN, d=0.6, run=0.45, radius=0.28, size=34):
    """Dot on each corner in turn with a number badge outside it. Returns VGroup(dots, badges)."""
    vs = poly.get_vertices()
    c = poly.get_center()
    dots, badges = VGroup(), VGroup()
    for i, v in enumerate(vs):
        dt = Dot(v, radius=0.14, color=color)
        bd = count_badge(i + 1, color, size, radius).move_to(outward(v, c, d))
        scene.play(GrowFromCenter(dt), GrowFromCenter(bd), run_time=run)
        dots.add(dt)
        badges.add(bd)
    return VGroup(dots, badges)


# ------------------------------------------------------------------ solid shapes (2D drawings)

def box(w=2.0, h=2.0, depth=0.9, color=CYAN, stroke=FG):
    """Front face + lighter top + darker side. Returns VGroup(front, top, side) with .corners for highlights."""
    dx, dy = depth * 0.75, depth * 0.55
    bl, br, tr, tl = pt(-w / 2, -h / 2), pt(w / 2, -h / 2), pt(w / 2, h / 2), pt(-w / 2, h / 2)
    o = pt(dx, dy)
    sk = dict(stroke_color=stroke, stroke_width=6)
    front = Polygon(bl, br, tr, tl, fill_color=color, fill_opacity=1, **sk)
    top = Polygon(tl, tr, tr + o, tl + o, fill_color=interpolate_color(ManimColor(color), WHITE, 0.35),
                  fill_opacity=1, **sk)
    side = Polygon(br, br + o, tr + o, tr, fill_color=interpolate_color(ManimColor(color), BLACK, 0.4),
                   fill_opacity=1, **sk)
    g = VGroup(side, top, front)
    for m in g:
        m.joint_type = LineJointType.ROUND
    g.front, g.top, g.side = front, top, side
    g.pts = dict(bl=bl, br=br, tr=tr, tl=tl, tro=tr + o, tlo=tl + o, bro=br + o)
    g.center_shift = -pt(dx / 2, dy / 2)
    g.shift(g.center_shift)
    return g


def box_point(g, name):
    """Current position of a named corner of a box() drawing (after any moves/scales)."""
    keys = ["br", "bro", "tro", "tr"]  # side polygon vertex order
    if name in keys:
        return g.side.get_vertices()[keys.index(name)]
    keys = ["tl", "tr", "tro", "tlo"]
    if name in keys:
        return g.top.get_vertices()[keys.index(name)]
    keys = ["bl", "br", "tr", "tl"]
    return g.front.get_vertices()[keys.index(name)]


def cube(size=2.0, color=CYAN, dots=False):
    g = box(size, size, size * 0.8, color)
    if dots:  # dice dots on the front: five
        c = g.front.get_center()
        s = size * 0.27
        pips = VGroup(*[Dot(c + pt(x, y), radius=size * 0.07, color=FG)
                        for x, y in [(-s, s), (s, s), (0, 0), (-s, -s), (s, -s)]])
        g.add(pips)
        g.pips = pips
    return g


def cuboid(w=3.0, h=1.6, color=ORG):
    return box(w, h, 1.1, color)


def sphere(r=1.2, color=PINK):
    ball = Circle(radius=r, color=FG, stroke_width=6, fill_color=color, fill_opacity=1)
    stripe = Arc(radius=r * 1.0, start_angle=PI + 0.35, angle=PI - 0.7, color=FG, stroke_width=5)
    stripe.stretch(0.45, 1).move_to(ball.get_center() + pt(0, -r * 0.05))
    shine = Ellipse(width=r * 0.45, height=r * 0.28, color=WHITE, fill_color=WHITE, fill_opacity=0.8,
                    stroke_width=0).rotate(0.6).move_to(ball.get_center() + pt(-r * 0.42, r * 0.45))
    g = VGroup(ball, stripe, shine)
    g.ball = ball
    return g


def cylinder(r=1.0, h=2.2, color=GRN):
    ry = r * 0.35
    dark = interpolate_color(ManimColor(color), BLACK, 0.3)
    bottom = Ellipse(width=2 * r, height=2 * ry, color=FG, stroke_width=6, fill_color=dark, fill_opacity=1)
    bottom.move_to(pt(0, -h / 2))
    body = Rectangle(width=2 * r, height=h, stroke_width=0, fill_color=dark, fill_opacity=1)
    sides = VGroup(Line(pt(-r, -h / 2), pt(-r, h / 2)), Line(pt(r, -h / 2), pt(r, h / 2))).set_stroke(FG, 6)
    top = Ellipse(width=2 * r, height=2 * ry, color=FG, stroke_width=6,
                  fill_color=interpolate_color(ManimColor(color), WHITE, 0.25), fill_opacity=1).move_to(pt(0, h / 2))
    g = VGroup(bottom, body, sides, top)
    g.top, g.bottom, g.body, g.r, g.ry, g.h = top, bottom, body, r, ry, h
    return g


def cone(r=1.1, h=2.5, color=ORG, stripes=True):
    ry = r * 0.35
    dark = interpolate_color(ManimColor(color), BLACK, 0.3)
    base = Ellipse(width=2 * r, height=2 * ry, color=FG, stroke_width=6, fill_color=dark, fill_opacity=1)
    base.move_to(pt(0, -h / 2))
    apex = pt(0, h / 2)
    body = Polygon(apex, pt(-r, -h / 2), pt(r, -h / 2), fill_color=color, fill_opacity=1, stroke_width=0)
    sides = VGroup(Line(apex, pt(-r, -h / 2)), Line(apex, pt(r, -h / 2))).set_stroke(FG, 6)
    g = VGroup(base, body, sides)
    if stripes:  # party-hat stripes
        for f in (0.35, 0.65):
            y = h / 2 - f * h
            w = r * f
            g.add(Line(pt(-w, y), pt(w, y), color=YEL, stroke_width=6))
    g.base, g.apex_local = base, apex
    g.r, g.ry, g.h = r, ry, h
    return g


def cone_tip(g):
    return g[1].get_vertices()[0]


def ice_cream(scale=1.0):
    """Cone point down with a scoop on top."""
    c = Polygon(pt(0, -1.2), pt(-0.55, 0.2), pt(0.55, 0.2), fill_color=GOLD, fill_opacity=1,
                stroke_color=FG, stroke_width=5)
    grid = VGroup(Line(pt(-0.3, 0.2), pt(0.15, -0.8)), Line(pt(0.3, 0.2), pt(-0.15, -0.8))).set_stroke(BROWN, 4)
    scoop = Circle(radius=0.55, color=FG, stroke_width=5, fill_color=PINK, fill_opacity=1).move_to(pt(0, 0.55))
    return VGroup(scoop, c, grid).scale(scale)


def stamp_print(kind, color, size=0.7):
    """A flat 'printed' outline left by a stamp."""
    return flat(kind, size, color, fill=0.55)
