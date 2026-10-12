"""Shared pictures for the kids-data-handling scenes.

The stickman mascot, the fruit pictures, tally bundles and the four charts are
drawn ONLY here, so every scene shows the same thing in the same place.
Scene files import this as `import common as G`.

Colours (whole video): mango = orange, apple = red, banana = yellow, grapes = purple;
pie chart: walk = green, bus = yellow, car = pink. Stickman = cyan.
"""

from pathlib import Path

import numpy as np
import yaml
from manim import *
from studio.lib import *

FG, MUTED, PANEL, BG = THEME["fg"], THEME["muted"], THEME["panel"], THEME["bg"]
CYAN, ORANGE, GREEN, RED = THEME["accent"], THEME["accent2"], THEME["good"], THEME["bad"]
YEL, PINK, PURP = YELLOW, PINK, PURPLE_B

FRUITS = ["mango", "apple", "banana", "grapes"]
VOTES = {"mango": 8, "apple": 5, "banana": 6, "grapes": 3}
FRUIT_COLOR = {"mango": ORANGE, "apple": RED, "banana": YEL, "grapes": PURP}

_SB = yaml.safe_load((Path(__file__).parent.parent / "storyboard.yaml").read_text())


def _scene(scene_id):
    return next(s for s in _SB["scenes"] if s["id"] == scene_id)


def lines(scene_id):
    """Narration lines of a scene, straight from the storyboard (always verbatim)."""
    return _scene(scene_id)["narration"]


def finish(scene, scene_id, min_wait=0.8):
    """Hold the last picture until the scene reaches its storyboard duration."""
    left = float(_scene(scene_id)["duration"]) - float(scene.renderer.time)
    scene.wait(max(min_wait, left))


def pt(x, y):
    return np.array([x, y, 0.0])


def txt(s, size=32, color=FG, bold=False, **kw):
    return Text(s, font=THEME["font"], font_size=size, color=color, weight=BOLD if bold else NORMAL, **kw)


def big_label(word, sub=None, color=YEL, size=52, sub_size=32):
    """A BIG keyword with an optional smaller line under it (e.g. 'TALLEST' / 'mango')."""
    head = txt(word, size, color, bold=True)
    if sub is None:
        return head
    return VGroup(head, txt(sub, sub_size, FG)).arrange(DOWN, buff=0.18)


# ------------------------------------------------------------------ stickman mascot

# Local coordinates: feet on y = 0, top of the head at y = 2.85.
_SH, _HIP, _HEAD = (0, 1.8), (0, 0.9), (0, 2.45)
_ARMS = {
    "down_l": [(0, 1.8), (-0.35, 1.35), (-0.6, 0.95)],
    "down_r": [(0, 1.8), (0.35, 1.35), (0.6, 0.95)],
    "wave_r": [(0, 1.8), (0.55, 2.0), (0.75, 2.6)],
    "wave2_r": [(0, 1.8), (0.55, 2.0), (1.0, 2.4)],
    "point_r": [(0, 1.8), (0.55, 1.85), (1.1, 1.95)],
    "point_l": [(0, 1.8), (-0.55, 1.85), (-1.1, 1.95)],
    "head_r": [(0, 1.8), (0.6, 2.05), (0.42, 2.55)],
    "up_l": [(0, 1.8), (-0.45, 2.25), (-0.8, 2.8)],
    "up_r": [(0, 1.8), (0.45, 2.25), (0.8, 2.8)],
}
_POSES = {  # pose: (left arm, right arm, mouth)
    "stand": ("down_l", "down_r", "smile"),
    "wave": ("down_l", "wave_r", "smile"),
    "wave2": ("down_l", "wave2_r", "smile"),
    "point": ("down_l", "point_r", "smile"),
    "point_left": ("point_l", "down_r", "smile"),
    "puzzled": ("down_l", "head_r", "flat"),
    "cheer": ("up_l", "up_r", "big"),
}


def _poly(points, color, width):
    m = VMobject(stroke_color=color, stroke_width=width)
    m.set_points_as_corners([pt(*p) for p in points])
    m.joint_type = LineJointType.ROUND
    m.cap_style = CapStyleType.ROUND
    return m


def stickman(pose="stand", feet=ORIGIN, height=3.0, color=CYAN, width=10):
    """The mascot: VGroup(head, eyes, mouth, body, left arm, right arm, legs).

    Every pose has the same parts, so Transform(man, stickman(other_pose, same feet/height)) animates
    smoothly. Use the same `feet` and `height` for every pose in a scene.
    """
    arm_l, arm_r, mouth_kind = _POSES[pose]
    head = Circle(radius=0.4, stroke_color=color, stroke_width=width, fill_color=PANEL, fill_opacity=1).move_to(pt(*_HEAD))
    eyes = VGroup(Dot(pt(-0.14, 2.52), radius=0.055, color=color), Dot(pt(0.14, 2.52), radius=0.055, color=color))
    if mouth_kind == "smile":
        mouth = Arc(radius=0.2, start_angle=-PI * 0.8, angle=PI * 0.6, arc_center=pt(0, 2.44), stroke_color=color, stroke_width=width * 0.5)
    elif mouth_kind == "big":
        mouth = Arc(radius=0.24, start_angle=-PI * 0.9, angle=PI * 0.8, arc_center=pt(0, 2.47), stroke_color=color, stroke_width=width * 0.6)
    else:
        mouth = Line(pt(-0.13, 2.28), pt(0.13, 2.33), stroke_color=color, stroke_width=width * 0.5)
    body = _poly([(0, 2.05), _HIP], color, width)
    legs = _poly([(-0.45, 0.0), _HIP, (0.45, 0.0)], color, width)
    man = VGroup(head, eyes, mouth, body, _poly(_ARMS[arm_l], color, width), _poly(_ARMS[arm_r], color, width), legs)
    man.scale(height / 2.85, about_point=ORIGIN).shift(feet)
    return man


def qmark(man, color=YEL, size=72):
    """A puzzled '?' just above the stickman's head, on the side away from his hand."""
    return txt("?", size, color, bold=True).next_to(man[0], UL, buff=0.05)


def wave(scene, man, pose_kw, times=2, run_time=0.35):
    """Wave the right arm back and forth (man must already be in pose 'wave')."""
    for _ in range(times):
        scene.play(Transform(man, stickman("wave2", **pose_kw)), run_time=run_time)
        scene.play(Transform(man, stickman("wave", **pose_kw)), run_time=run_time)


# ------------------------------------------------------------------ fruit pictures

def _style(m, color):
    return m.set_fill(color, 1).set_stroke(ManimColor(color).lighter(0.35), 3)


def _fruit_parts(kind):
    """Parts of a fruit picture in a box about 1 x 1 around the origin."""
    if kind == "mango":
        body = _style(Ellipse(width=1.0, height=0.74).rotate(PI / 6), ORANGE)
        leaf = _style(Ellipse(width=0.36, height=0.16).rotate(PI / 5).move_to(pt(0.36, 0.38)), GREEN)
        return [body, leaf]
    if kind == "apple":
        body = _style(Circle(radius=0.42).stretch(1.08, 0).shift(DOWN * 0.04), RED)
        stem = Line(pt(0, 0.32), pt(0.05, 0.52), stroke_color=FG, stroke_width=5)
        leaf = _style(Ellipse(width=0.3, height=0.14).rotate(PI / 7).move_to(pt(0.2, 0.47)), GREEN)
        return [body, stem, leaf]
    if kind == "banana":
        moon = Difference(Circle(radius=0.5), Circle(radius=0.52).shift(pt(0, 0.27)))
        moon = _style(moon, YEL).stretch(1.15, 0).rotate(PI / 12).move_to(ORIGIN)
        tip = Line(pt(-0.5, 0.14), pt(-0.6, 0.26), stroke_color=GREEN, stroke_width=6)
        return [moon, tip]
    if kind == "grapes":
        r = 0.135
        pos = [(-0.27, 0.22), (0, 0.22), (0.27, 0.22), (-0.135, -0.02), (0.135, -0.02), (0, -0.26)]
        grapes = [_style(Circle(radius=r).move_to(pt(x, y)), PURP) for x, y in pos]
        stem = Line(pt(0, 0.36), pt(0.06, 0.52), stroke_color=GREEN, stroke_width=5)
        return grapes + [stem]
    raise ValueError(kind)


def fruit(kind, size=0.6, half=False):
    """A fruit picture `size` wide. half=True keeps only the left half (half a picture)."""
    parts = _fruit_parts(kind)
    if half:
        cut = Rectangle(width=1.0, height=2.0).move_to(pt(-0.5, 0))
        halves = []
        for p in parts:
            if p.get_fill_opacity() < 0.5:
                continue
            h = Intersection(p, cut)
            if len(h.points) == 0:
                continue
            h.set_fill(p.get_fill_color(), 1).set_stroke(p.get_stroke_color(), 3)
            halves.append(h)
        # a faint dashed edge shows where the missing half would be
        edge = DashedLine(pt(0, 0.45), pt(0, -0.45), stroke_color=MUTED, stroke_width=2, dash_length=0.06)
        g = VGroup(*halves, edge)
    else:
        g = VGroup(*parts)
    return g.scale(size, about_point=ORIGIN)


# ------------------------------------------------------------------ tally marks

def tally(n, h=0.6, gap=0.2, bundle_gap=0.4, color=FG, width=7):
    """Tally marks for n: bundles of four vertical lines crossed by a diagonal fifth, then extra lines.

    Returns VGroup of groups: each full bundle is VGroup(4 lines, slash); the extra lines form the last group.
    The left end of the first line sits at x = 0, the lines go from y = -h/2 to h/2.
    """
    groups, x = VGroup(), 0.0
    for b in range(n // 5):
        ls = [Line(pt(x + i * gap, -h / 2), pt(x + i * gap, h / 2), stroke_color=color, stroke_width=width) for i in range(4)]
        slash = Line(pt(x - 0.14, -h * 0.32), pt(x + 3 * gap + 0.14, h * 0.32), stroke_color=color, stroke_width=width)
        groups.add(VGroup(*ls, slash))
        x += 3 * gap + bundle_gap
    rest = n % 5
    if rest:
        groups.add(VGroup(*[Line(pt(x + i * gap, -h / 2), pt(x + i * gap, h / 2), stroke_color=color, stroke_width=width)
                            for i in range(rest)]))
    for g in groups:
        for ln in g:
            ln.cap_style = CapStyleType.ROUND
    return groups


# ------------------------------------------------------------------ tally table (s06, s07)

TABLE_ROWS = [1.45, 0.45, -0.55, -1.55]  # row centres, mango .. grapes
TABLE_HEAD_Y = 2.45
TABLE_X = (-6.4, -3.2, 0.6, 2.6)  # left edge, fruit|tally, tally|votes, right edge


def tally_table():
    """Table frame with header and fruit names. Returns (table, tallies, highlight positions)."""
    x0, x1, x2, x3 = TABLE_X
    top, bottom = TABLE_HEAD_Y + 0.5, TABLE_ROWS[-1] - 0.5
    frame = RoundedRectangle(corner_radius=0.2, width=x3 - x0, height=top - bottom, stroke_color=MUTED, stroke_width=4)
    frame.move_to(pt((x0 + x3) / 2, (top + bottom) / 2))
    grid = VGroup(
        Line(pt(x1, top), pt(x1, bottom)), Line(pt(x2, top), pt(x2, bottom)),
        *[Line(pt(x0, y + 0.5), pt(x3, y + 0.5)) for y in TABLE_ROWS],
    ).set_stroke(MUTED, 3)
    heads = VGroup(txt("Fruit", 34, CYAN, bold=True).move_to(pt((x0 + x1) / 2, TABLE_HEAD_Y)),
                   txt("Tally", 34, CYAN, bold=True).move_to(pt((x1 + x2) / 2, TABLE_HEAD_Y)),
                   txt("Votes", 34, CYAN, bold=True).move_to(pt((x2 + x3) / 2, TABLE_HEAD_Y)))
    names = VGroup()
    for f, y in zip(FRUITS, TABLE_ROWS):
        icon = fruit(f, 0.55).move_to(pt(x0 + 0.55, y))
        name = txt(f.capitalize(), 32, FRUIT_COLOR[f], bold=True).next_to(icon, RIGHT, buff=0.25)
        names.add(VGroup(icon, name))
    table = VGroup(frame, grid, heads, names)
    tallies = VGroup()
    for f, y in zip(FRUITS, TABLE_ROWS):
        t = tally(VOTES[f])
        t.move_to(pt(x1 + 0.45, y), aligned_edge=LEFT)
        tallies.add(t)
    return table, tallies


def table_count(fruit_name, value=None):
    v = VOTES[fruit_name] if value is None else value
    y = TABLE_ROWS[FRUITS.index(fruit_name)]
    return txt(str(v), 44, YEL, bold=True).move_to(pt((TABLE_X[2] + TABLE_X[3]) / 2, y))


def row_highlight(fruit_name, color=YEL):
    y = TABLE_ROWS[FRUITS.index(fruit_name)]
    x0, x3 = TABLE_X[0], TABLE_X[3]
    return Rectangle(width=x3 - x0 - 0.12, height=0.9, fill_color=color, fill_opacity=0.18, stroke_width=0).move_to(pt((x0 + x3) / 2, y))


# ------------------------------------------------------------------ pictographs (s08, s09, s10)

PICTO_ROWS = [1.75, 0.75, -0.25, -1.25]
PICTO_NAME_X = -5.4
PICTO_START_X = -3.4


def picto_rows(per_picture=1, size=0.5, step=0.66):
    """Rows of fruit pictures for the votes. per_picture=2 uses half pictures for odd counts.

    Returns VGroup of rows; each row is VGroup(name, divider, pictures VGroup).
    """
    rows = VGroup()
    for f, y in zip(FRUITS, PICTO_ROWS):
        name = txt(f.capitalize(), 32, FRUIT_COLOR[f], bold=True).move_to(pt(PICTO_NAME_X, y))
        full, half = divmod(VOTES[f], per_picture)
        pics = VGroup(*[fruit(f, size).shift(pt(PICTO_START_X + i * step, y)) for i in range(full)])
        if half:  # the left half of a picture, standing where a whole one would
            pics.add(fruit(f, size, half=True).shift(pt(PICTO_START_X + full * step, y)))
        rows.add(VGroup(name, pics))
    divider = Line(pt(-4.12, PICTO_ROWS[0] + 0.55), pt(-4.08, PICTO_ROWS[-1] - 0.55), stroke_color=MUTED, stroke_width=4)
    return rows, divider


def key_box(per_picture, at, kind="mango", size=0.6):
    """Key 'one picture = N vote(s)' in a rounded box."""
    s = "1 vote" if per_picture == 1 else f"{per_picture} votes"
    t = txt(f"one picture = {s}", 30, FG, bold=True)
    icon = fruit(kind, size)
    inner = VGroup(icon, t).arrange(RIGHT, buff=0.3)
    box = SurroundingRectangle(inner, buff=0.25, corner_radius=0.18, stroke_color=YEL, stroke_width=4)
    return VGroup(box, inner).move_to(at)


# ------------------------------------------------------------------ bar graph (s11-s14)

BAR_ORIGIN = pt(-5.4, -1.8)
BAR_UNIT = 0.55         # height of one vote
BAR_X = {"mango": -4.35, "apple": -2.45, "banana": -0.55, "grapes": 1.35}
BAR_W = 1.2


def bar_axes():
    """Axis lines, side numbers 0..8 and fruit names. Returns VGroup(lines, numbers, names, ticks)."""
    ox, oy = BAR_ORIGIN[0], BAR_ORIGIN[1]
    lines_ = VGroup(Line(pt(ox, oy), pt(ox, oy + 8 * BAR_UNIT + 0.35)), Line(pt(ox, oy), pt(2.3, oy))).set_stroke(FG, 5)
    ticks = VGroup(*[Line(pt(ox - 0.1, oy + k * BAR_UNIT), pt(ox, oy + k * BAR_UNIT)) for k in range(9)]).set_stroke(FG, 4)
    nums = VGroup(*[txt(str(k), 28, FG).move_to(pt(ox - 0.4, oy + k * BAR_UNIT)) for k in range(9)])
    names = VGroup(*[txt(f.capitalize(), 28, FRUIT_COLOR[f], bold=True).move_to(pt(BAR_X[f], oy - 0.36)) for f in FRUITS])
    return VGroup(lines_, nums, names, ticks)


def bar(fruit_name, value=None):
    v = VOTES[fruit_name] if value is None else value
    r = Rectangle(width=BAR_W, height=v * BAR_UNIT, fill_color=FRUIT_COLOR[fruit_name], fill_opacity=0.9,
                  stroke_color=ManimColor(FRUIT_COLOR[fruit_name]).lighter(0.35), stroke_width=4)
    return r.move_to(pt(BAR_X[fruit_name], BAR_ORIGIN[1]), aligned_edge=DOWN)


def bar_top_y(fruit_name):
    return BAR_ORIGIN[1] + VOTES[fruit_name] * BAR_UNIT


def bar_number(fruit_name):
    return txt(str(VOTES[fruit_name]), 38, FG, bold=True).move_to(pt(BAR_X[fruit_name], bar_top_y(fruit_name) + 0.3))


def full_bar_graph():
    """Everything s12 ends with: (axes, bars, numbers)."""
    return (bar_axes(), VGroup(*[bar(f) for f in FRUITS]), VGroup(*[bar_number(f) for f in FRUITS]))


RIGHT_COL_X = 4.75


# ------------------------------------------------------------------ pie chart (s15-s18)

PIE_A = pt(-3.8, 0.4)   # where the empty circle sits in s15
PIE_B = pt(-1.2, 0.3)   # where the pie sits in s16-s18
PIE_R = 2.1
# quarter start angles: car top-right, walk top-left + bottom-left, bus bottom-right
Q_START = {"car": 0, "walk1": PI / 2, "walk2": PI, "bus": 3 * PI / 2}
PIE_COLOR = {"walk": GREEN, "bus": YEL, "car": PINK}


def quarter(name, center=PIE_B, color=PANEL):
    return AnnularSector(inner_radius=0, outer_radius=PIE_R, angle=PI / 2, start_angle=Q_START[name],
                         fill_color=color, fill_opacity=1, stroke_color=BG, stroke_width=8).shift(center)


def pie_parts(colored=False, center=PIE_B):
    """dict name -> sector. colored=True paints walk green, bus yellow, car pink."""
    out = {}
    for name in ("car", "walk1", "walk2", "bus"):
        c = PIE_COLOR[name.rstrip("12")] if colored else MUTED
        out[name] = quarter(name, center, c)
    return out


def pie_rim(center=PIE_B):
    return Circle(radius=PIE_R, stroke_color=FG, stroke_width=6).move_to(center)


WALK_LABEL_AT = pt(-5.4, 0.3)
CAR_LABEL_AT = pt(3.2, 1.5)
BUS_LABEL_AT = pt(3.2, -0.9)


def walk_label():
    return big_label("WALK", "half", GREEN, size=52, sub_size=36).move_to(WALK_LABEL_AT)


def bus_label():
    return big_label("BUS", "one quarter", YEL, size=52, sub_size=36).move_to(BUS_LABEL_AT)


def car_label():
    return big_label("CAR", "one quarter", PINK, size=52, sub_size=36).move_to(CAR_LABEL_AT)


PIE_TITLE_AT = pt(-3.8, 3.25)


def pie_title():
    return txt("PIE CHART", 56, YEL, bold=True).move_to(PIE_TITLE_AT)


def pie_friends(center=PIE_B):
    """One small dark stickman inside each quarter: dict name -> stickman."""
    out = {}
    for name, ang in (("car", PI / 4), ("walk1", 3 * PI / 4), ("walk2", 5 * PI / 4), ("bus", 7 * PI / 4)):
        spot = center + 1.2 * np.array([np.cos(ang), np.sin(ang), 0])
        out[name] = stickman("stand", feet=spot + DOWN * 0.45, height=0.9, color=BG, width=5)
    return out


def pie_group(colored, center=PIE_B):
    """(sectors dict, friends dict) for the pie as s16-s18 show it."""
    return pie_parts(colored, center), pie_friends(center)
