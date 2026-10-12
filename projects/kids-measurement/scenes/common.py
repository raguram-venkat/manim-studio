"""Shared drawings for the kids-measurement scenes.

The stickman mascot and every everyday object (pencil, bottle, coin, scale ...) are drawn here once
and reused, so the whole video looks the same. Scene files import this as `import common as G`.
Colour per quantity (whole video): LENGTH = yellow, WEIGHT = pink, CAPACITY = cyan, MONEY = green,
mascot = orange.
"""

from pathlib import Path

import numpy as np
import yaml
from manim import *
from studio.lib import *

FG, MUTED, PANEL, BG = THEME["fg"], THEME["muted"], THEME["panel"], THEME["bg"]
YEL, CYAN, PINK_, GRN, ORG = YELLOW, THEME["accent"], LIGHT_PINK, THEME["good"], ORANGE
RED_, BROWN = THEME["bad"], LIGHT_BROWN
COLOR = {"length": YEL, "weight": PINK_, "capacity": CYAN, "money": GRN}
THICK = 7
RUPEE_FONT = "Inter"  # DejaVu Sans has no rupee sign; Inter does


def lines(scene_id):
    """Narration lines of a scene, straight from the storyboard (so they are always verbatim)."""
    sb = yaml.safe_load((Path(__file__).parent.parent / "storyboard.yaml").read_text())
    return next(s["narration"] for s in sb["scenes"] if s["id"] == scene_id)


def pt(x, y):
    return np.array([x, y, 0.0])


def txt(s, size=40, color=FG, bold=True, **kw):
    """Big readable text. Anything with a rupee sign uses Inter, which has the glyph."""
    font = RUPEE_FONT if "₹" in s else THEME["font"]
    return Text(s, font=font, font_size=size, color=color, weight=BOLD if bold else NORMAL, **kw)


def keyword(s, color, size=52):
    """BIG keyword label that sits next to the picture while it is discussed."""
    return txt(s, size=size, color=color)


def pause(scene, t=0.8):
    scene.wait(t)


def pad_to(scene, target):
    """Hold the last picture so the scene ends at `target` seconds (never shorter than 0.5 s)."""
    scene.wait(max(0.5, target - float(scene.renderer.time)))


# ------------------------------------------------------------------ the stickman mascot

ARMS = {  # (right arm, left arm) as shoulder -> elbow -> hand, in units of the figure scale
    "stand": (((0, 0.95), (0.3, 0.6), (0.55, 0.2)), ((0, 0.95), (-0.3, 0.6), (-0.55, 0.2))),
    "wave": (((0, 0.95), (0.4, 1.3), (0.55, 1.85)), ((0, 0.95), (-0.3, 0.6), (-0.55, 0.2))),
    "wave2": (((0, 0.95), (0.5, 1.25), (0.95, 1.6)), ((0, 0.95), (-0.3, 0.6), (-0.55, 0.2))),
    "point": (((0, 0.95), (0.5, 1.0), (1.05, 1.05)), ((0, 0.95), (-0.3, 0.6), (-0.55, 0.2))),
    "puzzled": (((0, 0.95), (0.55, 1.2), (0.32, 1.6)), ((0, 0.95), (-0.3, 0.6), (-0.55, 0.2))),
    "cheer": (((0, 0.95), (0.4, 1.4), (0.7, 1.9)), ((0, 0.95), (-0.4, 1.4), (-0.7, 1.9))),
}


def stickman(pose="stand", at=(0, 0), s=1.0, facing=1, color=None):
    """Friendly stickman. `at` is the hip point; the figure is about 2.9*s tall (feet at -1.05*s, head top 1.9*s).
    facing=-1 mirrors him (points left). Pose 'puzzled' adds a '?' above his head."""
    color = color or ORG
    ox, oy = at
    sw = THICK * max(0.7, s)

    def P(x, y):
        return pt(ox + facing * x * s, oy + y * s)

    head = Circle(radius=0.34 * s, color=color, stroke_width=sw).move_to(P(0, 1.55))
    eyes = VGroup(*[Dot(P(dx, 1.62), radius=0.045 * s, color=color) for dx in (-0.12, 0.12)])
    smile = Arc(radius=0.17 * s, start_angle=200 * DEGREES, angle=140 * DEGREES, color=color,
                stroke_width=sw * 0.6).move_arc_center_to(P(0, 1.58))
    body = Line(P(0, 1.21), P(0, 0), color=color, stroke_width=sw)
    legs = VGroup(Line(P(0, 0), P(-0.42, -1.05), color=color, stroke_width=sw),
                  Line(P(0, 0), P(0.42, -1.05), color=color, stroke_width=sw))
    r, l = ARMS["wave" if pose == "wave" else pose]
    arm_r = VMobject(color=color, stroke_width=sw).set_points_as_corners([P(*q) for q in r])
    arm_l = VMobject(color=color, stroke_width=sw).set_points_as_corners([P(*q) for q in l])
    parts = [head, eyes, smile, body, legs, arm_l, arm_r]
    q = txt("?", size=int(56 * s), color=YEL).move_to(P(0.75, 2.15))
    q.set_opacity(1 if pose == "puzzled" else 0)
    parts.append(q)
    man = VGroup(*parts)
    man.hip, man.s, man.facing, man.color_, man.pose = (ox, oy), s, facing, color, pose
    return man


def repose(man, pose):
    """Target for Transform(man, repose(man, 'cheer'))."""
    return stickman(pose, at=man.hip, s=man.s, facing=man.facing, color=man.color_)


def wave(scene, man, times=2, run_time=0.35):
    for _ in range(times):
        scene.play(Transform(man, repose(man, "wave2")), run_time=run_time)
        scene.play(Transform(man, repose(man, "wave")), run_time=run_time)


# ------------------------------------------------------------------ everyday objects

def pencil(length=3.0, h=0.36):
    """Horizontal pencil, tip pointing right; its left end is the eraser end."""
    body = Rectangle(width=length * 0.78, height=h, fill_color=YEL, fill_opacity=1, stroke_color=ORG, stroke_width=4)
    rub = RoundedRectangle(width=length * 0.1, height=h, corner_radius=0.06, fill_color=PINK_, fill_opacity=1,
                           stroke_color=PINK_, stroke_width=4)
    rub.next_to(body, LEFT, buff=0)
    wood = Polygon(body.get_corner(UR), body.get_corner(DR), body.get_right() + RIGHT * length * 0.12,
                   fill_color=LIGHT_BROWN, fill_opacity=1, stroke_color=ORG, stroke_width=4)
    lead = Polygon(body.get_right() + RIGHT * length * 0.08 + UP * h * 0.17,
                   body.get_right() + RIGHT * length * 0.08 + DOWN * h * 0.17,
                   body.get_right() + RIGHT * length * 0.12, fill_color=GREY_D, fill_opacity=1, stroke_width=0)
    return VGroup(rub, body, wood, lead)


def rice_bag(w=1.6, h=1.9, label=True):
    sack = RoundedRectangle(width=w, height=h, corner_radius=0.35, fill_color=WHITE, fill_opacity=0.9,
                            stroke_color=PINK_, stroke_width=THICK)
    tie = VGroup(Line(sack.get_top() + LEFT * 0.3 + DOWN * 0.25, sack.get_top() + RIGHT * 0.3 + DOWN * 0.25,
                      color=PINK_, stroke_width=THICK))
    ear = VGroup(Line(sack.get_top() + DOWN * 0.25, sack.get_top() + LEFT * 0.25 + UP * 0.2, color=PINK_, stroke_width=5),
                 Line(sack.get_top() + DOWN * 0.25, sack.get_top() + RIGHT * 0.25 + UP * 0.2, color=PINK_, stroke_width=5))
    g = VGroup(sack, tie, ear)
    if label:
        g.add(txt("RICE", size=int(30 * w / 1.6), color=BG).move_to(sack.get_center() + DOWN * 0.15 * h / 1.9))
    return g


def bottle(h=2.6, fill=1.0, label=None):
    """Water bottle; `fill` 0..1 is how full it is. Water is a separate submobject: g.water."""
    w = h * 0.42
    body = RoundedRectangle(width=w, height=h * 0.78, corner_radius=w * 0.25, stroke_color=CYAN, stroke_width=THICK)
    neck = Rectangle(width=w * 0.45, height=h * 0.12, stroke_color=CYAN, stroke_width=THICK)
    neck.next_to(body, UP, buff=0)
    cap = RoundedRectangle(width=w * 0.55, height=h * 0.1, corner_radius=0.05, fill_color=CYAN, fill_opacity=1,
                           stroke_color=CYAN, stroke_width=THICK)
    cap.next_to(neck, UP, buff=0)
    inner_h = h * 0.78 - 0.2
    water = Rectangle(width=w - 0.22, height=max(inner_h * fill, 0.001), fill_color=BLUE, fill_opacity=0.85, stroke_width=0)
    water.move_to(body.get_bottom() + UP * (0.1 + water.height / 2))
    g = VGroup(water, body, neck, cap)
    g.water, g.body, g.inner_h = water, body, inner_h
    if label:
        g.add(txt(label, size=30, color=FG).next_to(body, DOWN, buff=0.2))
    return g


def water_level(b, fill):
    """New water rectangle for bottle `b` at `fill` (use with Transform(b.water, ...))."""
    w = Rectangle(width=b.water.width, height=max(b.inner_h * fill, 0.001), fill_color=BLUE, fill_opacity=0.85, stroke_width=0)
    return w.move_to(b.body.get_bottom() + UP * (0.1 + w.height / 2))


def coin(value, r=0.55, color=GOLD):
    c = Circle(radius=r, fill_color=color, fill_opacity=1, stroke_color=YEL, stroke_width=THICK)
    ring = Circle(radius=r * 0.78, stroke_color=ORG, stroke_width=3)
    t = txt(f"₹{value}", size=int(36 * r / 0.55), color=BG)
    fit(t, max_width=r * 1.35).move_to(c)
    return VGroup(c, ring, t)


def note(value, w=2.2, h=1.1, color=None):
    color = color or {10: ORG, 20: GRN, 50: CYAN, 100: PINK_}.get(value, GRN)
    paper = RoundedRectangle(width=w, height=h, corner_radius=0.15, fill_color=color, fill_opacity=0.9,
                             stroke_color=WHITE, stroke_width=5)
    circ = Circle(radius=h * 0.3, stroke_color=BG, stroke_width=4).move_to(paper.get_left() + RIGHT * w * 0.22)
    t = txt(f"₹{value}", size=int(40 * h / 1.1), color=BG)
    fit(t, max_width=w * 0.5).move_to(paper.get_center() + RIGHT * w * 0.15)
    return VGroup(paper, circ, t)


def ruler(cm=15, unit=0.75, numbers=True):
    """Ruler from 0 to `cm`; g.x0 is the x of the 0 mark, g.unit the length of 1 cm."""
    w = cm * unit + 0.6
    board = RoundedRectangle(width=w, height=1.2, corner_radius=0.12, fill_color=YEL, fill_opacity=0.95,
                             stroke_color=ORG, stroke_width=THICK)
    x0 = board.get_left()[0] + 0.3
    top = board.get_top()[1]
    ticks, nums = VGroup(), VGroup()
    for i in range(cm + 1):
        ln = 0.42 if i % 5 == 0 else 0.26
        ticks.add(Line(pt(x0 + i * unit, top), pt(x0 + i * unit, top - ln), color=BG, stroke_width=4))
        if numbers:
            nums.add(txt(str(i), size=22, color=BG).move_to(pt(x0 + i * unit, top - 0.72)))
    g = VGroup(board, ticks, nums)
    g.ticks, g.nums, g.unit = ticks, nums, unit
    g.x0 = lambda: g[0].get_left()[0] + 0.3
    return g


def door(h=3.6):
    w = h * 0.45
    frame = RoundedRectangle(width=w, height=h, corner_radius=0.1, fill_color=BROWN, fill_opacity=1,
                             stroke_color=ORG, stroke_width=THICK)
    p1 = RoundedRectangle(width=w * 0.65, height=h * 0.3, corner_radius=0.08, stroke_color=DARK_BROWN, stroke_width=5)
    p1.move_to(frame.get_center() + UP * h * 0.2)
    p2 = p1.copy().move_to(frame.get_center() + DOWN * h * 0.2)
    knob = Dot(frame.get_center() + RIGHT * w * 0.33, radius=0.09, color=YEL)
    return VGroup(frame, p1, p2, knob)


def house(s=1.0, color=None):
    color = color or ORG
    wall = Square(side_length=1.6 * s, fill_color=PANEL, fill_opacity=1, stroke_color=color, stroke_width=THICK)
    roof = Polygon(wall.get_corner(UL) + LEFT * 0.25 * s, wall.get_corner(UR) + RIGHT * 0.25 * s,
                   wall.get_top() + UP * 0.9 * s, fill_color=RED_, fill_opacity=1, stroke_color=color, stroke_width=THICK)
    dr = Rectangle(width=0.45 * s, height=0.75 * s, fill_color=BROWN, fill_opacity=1, stroke_width=0)
    dr.move_to(wall.get_bottom() + UP * 0.375 * s)
    win = Square(side_length=0.35 * s, fill_color=YEL, fill_opacity=1, stroke_width=0).move_to(
        wall.get_center() + UP * 0.3 * s + RIGHT * 0.45 * s)
    return VGroup(wall, roof, dr, win)


def school(s=1.0):
    wall = Rectangle(width=2.6 * s, height=1.7 * s, fill_color=PANEL, fill_opacity=1, stroke_color=CYAN, stroke_width=THICK)
    roof = Polygon(wall.get_corner(UL) + LEFT * 0.2 * s, wall.get_corner(UR) + RIGHT * 0.2 * s,
                   wall.get_top() + UP * 0.7 * s, fill_color=CYAN, fill_opacity=1, stroke_color=CYAN, stroke_width=THICK)
    pole = Line(roof.get_top(), roof.get_top() + UP * 0.8 * s, color=FG, stroke_width=4)
    flag = Polygon(pole.get_end(), pole.get_end() + DOWN * 0.3 * s, pole.get_end() + RIGHT * 0.45 * s + DOWN * 0.15 * s,
                   fill_color=ORG, fill_opacity=1, stroke_width=0)
    wins = VGroup(*[Square(side_length=0.4 * s, fill_color=YEL, fill_opacity=1, stroke_width=0) for _ in range(2)])
    wins.arrange(RIGHT, buff=1.1 * s).move_to(wall.get_center() + UP * 0.25 * s)
    dr = Rectangle(width=0.5 * s, height=0.8 * s, fill_color=BROWN, fill_opacity=1, stroke_width=0)
    dr.move_to(wall.get_bottom() + UP * 0.4 * s)
    return VGroup(wall, roof, pole, flag, wins, dr)


def eraser(w=1.4):
    a = RoundedRectangle(width=w * 0.55, height=w * 0.5, corner_radius=0.1, fill_color=PINK_, fill_opacity=1,
                         stroke_color=WHITE, stroke_width=5)
    b = RoundedRectangle(width=w * 0.45, height=w * 0.5, corner_radius=0.1, fill_color=CYAN, fill_opacity=1,
                         stroke_color=WHITE, stroke_width=5)
    b.next_to(a, RIGHT, buff=0)
    return VGroup(a, b)


def classroom(w=2.0):
    board = Rectangle(width=w, height=w * 0.55, fill_color=DARK_BROWN, fill_opacity=0.0, stroke_color=BROWN, stroke_width=THICK)
    green = Rectangle(width=w - 0.15, height=w * 0.55 - 0.15, fill_color=GREEN_E, fill_opacity=1, stroke_width=0)
    chalk = VGroup(*[Line(LEFT * 0.4 * w / 2, RIGHT * 0.4 * w / 2, color=WHITE, stroke_width=4) for _ in range(3)])
    chalk.arrange(DOWN, buff=0.15).move_to(green)
    desks = VGroup(*[RoundedRectangle(width=w * 0.26, height=0.22, corner_radius=0.05, fill_color=BROWN,
                                      fill_opacity=1, stroke_width=0) for _ in range(3)])
    desks.arrange(RIGHT, buff=0.12).next_to(board, DOWN, buff=0.25)
    return VGroup(green, board, chalk, desks)


def trip(w=2.2):
    home = house(0.42).move_to(pt(-w / 2 + 0.35, -0.15))
    granny = house(0.42, color=PINK_).move_to(pt(w / 2 - 0.35, 0.35))
    road = DashedLine(home.get_right() + DOWN * 0.25, granny.get_left() + DOWN * 0.3, color=YEL, stroke_width=6,
                      dash_length=0.12)
    return VGroup(road, home, granny)


def feather(s=1.0):
    vane = Ellipse(width=1.7 * s, height=0.55 * s, fill_color=CYAN, fill_opacity=0.8, stroke_color=WHITE, stroke_width=4)
    spine = Line(vane.get_left() + LEFT * 0.25 * s, vane.get_right(), color=WHITE, stroke_width=4)
    return VGroup(vane, spine).rotate(15 * DEGREES)


def book(s=1.0):
    cover = RoundedRectangle(width=1.7 * s, height=0.55 * s, corner_radius=0.06, fill_color=RED_, fill_opacity=1,
                             stroke_color=WHITE, stroke_width=5)
    pages = Line(cover.get_corner(UL) + RIGHT * 0.2 * s + DOWN * 0.14 * s, cover.get_corner(UR) + DOWN * 0.14 * s,
                 color=WHITE, stroke_width=4)
    return VGroup(cover, pages)


def packet(s=1.0, label="100 g"):
    box = RoundedRectangle(width=0.85 * s, height=0.6 * s, corner_radius=0.08, fill_color=PINK_, fill_opacity=1,
                           stroke_color=WHITE, stroke_width=3)
    t = txt(label, size=int(18 * s), color=BG)
    fit(t, max_width=0.72 * s).move_to(box)
    return VGroup(box, t)


def kg_bag(s=1.0):
    bag = RoundedRectangle(width=1.5 * s, height=1.2 * s, corner_radius=0.3 * s, fill_color=ORG, fill_opacity=1,
                           stroke_color=WHITE, stroke_width=5)
    t = txt("1 kg", size=int(36 * s), color=BG).move_to(bag)
    return VGroup(bag, t)


def apple(s=1.0):
    fruit = Circle(radius=0.5 * s, fill_color=RED_, fill_opacity=1, stroke_color=WHITE, stroke_width=4)
    stem = Line(fruit.get_top() + DOWN * 0.05 * s, fruit.get_top() + UP * 0.25 * s, color=BROWN, stroke_width=6)
    leaf = Ellipse(width=0.35 * s, height=0.16 * s, fill_color=GREEN, fill_opacity=1, stroke_width=0).move_to(
        fruit.get_top() + UP * 0.18 * s + RIGHT * 0.2 * s).rotate(25 * DEGREES)
    return VGroup(fruit, stem, leaf)


def watermelon(s=1.0):
    rind = Sector(radius=0.85 * s, angle=PI, start_angle=PI, fill_color=GREEN_D, fill_opacity=1, stroke_color=WHITE,
                  stroke_width=4)
    flesh = Sector(radius=0.7 * s, angle=PI, start_angle=PI, fill_color=RED_, fill_opacity=1, stroke_width=0)
    seeds = VGroup(*[Dot(pt(x * s, y * s), radius=0.04 * s, color=BG)
                     for x, y in ((-0.35, -0.2), (0, -0.35), (0.35, -0.2), (-0.15, -0.5), (0.18, -0.5))])
    return VGroup(rind, flesh, seeds)


def school_bag(s=1.0):
    bag = RoundedRectangle(width=1.1 * s, height=1.3 * s, corner_radius=0.25 * s, fill_color=CYAN, fill_opacity=1,
                           stroke_color=WHITE, stroke_width=5)
    pocket = RoundedRectangle(width=0.7 * s, height=0.45 * s, corner_radius=0.1 * s, fill_color=BLUE_D, fill_opacity=1,
                              stroke_color=WHITE, stroke_width=3).move_to(bag.get_bottom() + UP * 0.35 * s)
    handle = Arc(radius=0.25 * s, start_angle=0, angle=PI, color=WHITE, stroke_width=6).next_to(bag, UP, buff=0)
    return VGroup(handle, bag, pocket)


def spoon(s=1.0, liquid=CYAN):
    bowl = Ellipse(width=0.9 * s, height=0.6 * s, stroke_color=WHITE, stroke_width=5)
    drop = Ellipse(width=0.62 * s, height=0.36 * s, fill_color=liquid, fill_opacity=0.9, stroke_width=0).move_to(bowl)
    handle = Line(bowl.get_right(), bowl.get_right() + RIGHT * 1.1 * s + DOWN * 0.2 * s, color=WHITE, stroke_width=7)
    return VGroup(drop, bowl, handle)


def glass(s=1.0, fill=1.0):
    top_w, bot_w, h = 0.9 * s, 0.65 * s, 1.1 * s
    cup = Polygon(pt(-top_w / 2, h / 2), pt(-bot_w / 2, -h / 2), pt(bot_w / 2, -h / 2), pt(top_w / 2, h / 2),
                  stroke_color=WHITE, stroke_width=5)
    g = VGroup(cup)
    g.water = _glass_water(s, fill)
    g.add_to_back(g.water)
    g.cup, g.s = cup, s
    return g


def glass_level(g, fill):
    """New water shape for glass `g` at `fill` (use with Transform(g.water, ...))."""
    return _glass_water(g.s, fill).shift(g.cup.get_center())


def _glass_water(s, fill):
    top_w, bot_w, h = 0.9 * s, 0.65 * s, 1.1 * s
    fh = max((h - 0.12 * s) * fill, 0.001)
    wt = bot_w + (top_w - bot_w) * (fh / h)
    y0 = -h / 2 + 0.06 * s
    return Polygon(pt(-bot_w / 2 + 0.06 * s, y0), pt(bot_w / 2 - 0.06 * s, y0), pt(wt / 2 - 0.08 * s, y0 + fh),
                   pt(-wt / 2 + 0.08 * s, y0 + fh), fill_color=BLUE, fill_opacity=0.85, stroke_width=0)


def bucket(s=1.0):
    top_w, bot_w, h = 1.4 * s, 1.0 * s, 1.2 * s
    pail = Polygon(pt(-top_w / 2, h / 2), pt(-bot_w / 2, -h / 2), pt(bot_w / 2, -h / 2), pt(top_w / 2, h / 2),
                   fill_color=GREY_D, fill_opacity=1, stroke_color=WHITE, stroke_width=5)
    water = Ellipse(width=top_w * 0.9, height=0.25 * s, fill_color=BLUE, fill_opacity=1, stroke_width=0).move_to(
        pt(0, h / 2 - 0.12 * s))
    handle = Arc(radius=top_w / 2, start_angle=0, angle=PI, color=WHITE, stroke_width=5).move_arc_center_to(pt(0, h / 2))
    return VGroup(handle, pail, water)


def medicine(s=1.0):
    return spoon(s, liquid=PINK_)


# ------------------------------------------------------------------ balance scale

class Balance(VGroup):
    """Balance scale centred at `at`: a beam on a post, with a plate on a short stand at each end.
    Put an item on a plate with item.move_to(b.seat(-1 or 1), aligned_edge=DOWN); tilt with
    self.play(*b.tilt_anims(deg, items_l, items_r)) (positive deg = right side goes down; items ride along)."""

    def __init__(self, at=(0, -0.4), arm=2.3, pan_w=1.8, color=None, **kw):
        super().__init__(**kw)
        color = color or PINK_
        cx, cy = at
        self.pivot, self.arm, self.angle, self.pan_w = pt(cx, cy + 0.9), arm, 0.0, pan_w
        base = Polygon(pt(cx - 0.9, cy - 1.0), pt(cx + 0.9, cy - 1.0), pt(cx, cy - 0.4), fill_color=color,
                       fill_opacity=1, stroke_color=color, stroke_width=THICK)
        post = Line(pt(cx, cy - 0.4), self.pivot, color=color, stroke_width=THICK + 2)
        self.beam = Line(self.pivot + LEFT * arm, self.pivot + RIGHT * arm, color=FG, stroke_width=THICK + 2)
        knob = Dot(self.pivot, radius=0.14, color=YEL)
        self.pan_l, self.pan_r = self._pan(-1), self._pan(1)
        self.add(base, post, self.pan_l, self.pan_r, self.beam, knob)

    def _pan(self, side):
        end = self.pivot + side * RIGHT * self.arm
        stand = Line(end, end + UP * 0.35, color=FG, stroke_width=THICK)
        r = self.pan_w / 2 / np.sin(0.9)
        dish = Arc(radius=r, start_angle=1.5 * PI - 0.9, angle=1.8, color=FG, stroke_width=THICK)
        dish.move_to(end + UP * 0.35, aligned_edge=DOWN)
        return VGroup(stand, dish)

    def seat(self, side):
        """Point where the bottom of an item rests on the left (-1) or right (+1) plate."""
        pan = self.pan_l if side < 0 else self.pan_r
        return pt(pan[1].get_center()[0], pan[1].get_top()[1] + 0.03)

    def tilt_anims(self, deg, items_l=None, items_r=None):
        d = deg - self.angle
        dy = self.arm * (np.sin(deg * DEGREES) - np.sin(self.angle * DEGREES))
        self.angle = deg
        anims = [Rotate(self.beam, angle=-d * DEGREES, about_point=self.pivot),
                 self.pan_l.animate.shift(UP * dy), self.pan_r.animate.shift(DOWN * dy)]
        if items_l is not None:
            anims.append(items_l.animate.shift(UP * dy))
        if items_r is not None:
            anims.append(items_r.animate.shift(DOWN * dy))
        return anims


def set_tilt(b, deg, items_l=None, items_r=None):
    """Tilt Balance `b` to `deg` at once (no animation); items on the plates move with it."""
    dy = b.arm * (np.sin(deg * DEGREES) - np.sin(b.angle * DEGREES))
    b.beam.rotate(-(deg - b.angle) * DEGREES, about_point=b.pivot)
    b.pan_l.shift(UP * dy)
    b.pan_r.shift(DOWN * dy)
    if items_l is not None:
        items_l.shift(UP * dy)
    if items_r is not None:
        items_r.shift(DOWN * dy)
    b.angle = deg
    return b


# ------------------------------------------------------------------ "which unit?" cards

def card(icon, name, unit, color, w=3.4, h=3.6):
    """Quiz card: picture, its name, and a unit badge that starts as '?' (card.unit / card.answer)."""
    panel = RoundedRectangle(width=w, height=h, corner_radius=0.3, fill_color=PANEL, fill_opacity=1,
                             stroke_color=color, stroke_width=THICK)
    fit(icon, max_width=w * 0.7, max_height=h * 0.38)
    icon.move_to(panel.get_center() + UP * h * 0.22)
    label = txt(name, size=32, color=FG)
    fit(label, max_width=w * 0.85).move_to(panel.get_center() + DOWN * h * 0.06)
    q = txt("?", size=60, color=MUTED).move_to(panel.get_center() + DOWN * h * 0.3)
    ans = txt(unit, size=60, color=color).move_to(q)
    g = VGroup(panel, icon, label, q)
    g.q, g.answer = q, ans
    return g


def reveal(scene, c, run_time=0.8):
    c.answer.move_to(c.q)
    scene.play(ReplacementTransform(c.q, c.answer), run_time=run_time * 0.6)
    scene.play(Indicate(c.answer, color=ORG, scale_factor=1.3), run_time=run_time * 0.6)
    c.remove(c.q)
    c.add(c.answer)


# ------------------------------------------------------------------ recap table (s17 -> s18 seamless)

RECAP = [
    ("row_length", "LENGTH", "cm, m, km", "100 cm = 1 m", "length"),
    ("row_weight", "WEIGHT", "g, kg", "1000 g = 1 kg", "weight"),
    ("row_liquid", "LIQUID", "ml, l", "1000 ml = 1 l", "capacity"),
    ("row_money", "MONEY", "paise, ₹", "100 paise = ₹1", "money"),
]
ROW_Y = [1.65, 0.45, -0.75, -1.95]


def recap_heading():
    return tag(txt("Let's remember!", size=50, color=YEL).move_to(pt(0, 3.1)), "heading")


def recap_row(i):
    rid, name, units, conv, q = RECAP[i]
    c = COLOR[q]
    panel = RoundedRectangle(width=12.6, height=1.0, corner_radius=0.25, fill_color=PANEL, fill_opacity=1,
                             stroke_color=c, stroke_width=5)
    y = ROW_Y[i]
    panel.move_to(pt(0, y))
    a = txt(name, size=36, color=c).move_to(pt(-4.45, y))
    b = txt(units, size=36, color=FG).move_to(pt(-0.6, y))
    d = txt(conv, size=36, color=c).move_to(pt(3.75, y))
    return tag(VGroup(panel, a, b, d), rid)
