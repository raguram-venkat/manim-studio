"""Shared geometry for the green-theorem scenes.

Seamless scenes rebuild the previous scene's last picture from these functions,
so a picture used in two scenes MUST come from here. Scene files import this as
`import common as G` (the linter only resolves explicit names).
Colors: BLUE = boundary / circulation, ORANGE = inside / spin (whole video).
"""

from pathlib import Path

import numpy as np
import yaml
from manim import *
from studio.lib import *

BLUE, ORANGE = THEME["accent"], THEME["accent2"]
FG, MUTED, GOOD, BAD, PANEL = THEME["fg"], THEME["muted"], THEME["good"], THEME["bad"], THEME["panel"]
E, N, W, S = np.array([1, 0, 0]), np.array([0, 1, 0]), np.array([-1, 0, 0]), np.array([0, -1, 0])


def lines(scene_id):
    """Narration lines of a scene, straight from the storyboard (so they are always verbatim)."""
    sb = yaml.safe_load((Path(__file__).parent.parent / "storyboard.yaml").read_text())
    return next(s["narration"] for s in sb["scenes"] if s["id"] == scene_id)


def txt(s, size=30, color=FG, **kw):
    return Text(s, font=THEME["font"], font_size=size, color=color, **kw)


def pt(x, y):
    return np.array([x, y, 0.0])


# ------------------------------------------------------------------ Part 1: the formula

def title():
    return tag(title_text("Green's Theorem: why it works", font_size=42).to_edge(UP, buff=0.6), "title")


def theorem(colored=False, size=52, at=(0, 0.2)):
    f = MathTex(r"\oint_C P\,dx + Q\,dy", "=",
                r"\iint_D \left( \frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y} \right) dA",
                font_size=size, color=FG)
    if colored:
        f[0].set_color(BLUE)
        f[2].set_color(ORANGE)
    fit(f, max_width=12.4).move_to(pt(*at))
    return tag(f, "formula")


# ------------------------------------------------------------------ Parts 2-3: field, blob, wheels

C0 = pt(0, 0.2)
STEP = 0.8
HEAD_T = (0.5, 2.6, 4.6)
LABEL_C_T = 0.75


def blob_r(t):
    return 1.9 + 0.25 * np.cos(3 * t) + 0.13 * np.sin(2 * t)


def blob_pt(t, c=C0, k=1.0):
    return c + k * blob_r(t) * pt(np.cos(t), np.sin(t))


def blob_tangent(t, c=C0, k=1.0):
    d = blob_pt(t + 1e-3, c, k) - blob_pt(t - 1e-3, c, k)
    return d / np.linalg.norm(d)


def heads(points_dirs, color=BLUE, size=0.16):
    g = VGroup()
    for p, d in points_dirs:
        tri = Triangle(color=color, fill_opacity=1, stroke_width=0).scale(size)
        g.add(tri.rotate(np.arctan2(d[1], d[0]) - PI / 2).move_to(p))
    return g


def build_curve(c=C0, k=1.0, opacity=1.0, with_heads=True):
    path = ParametricFunction(lambda t: blob_pt(t, c, k), t_range=[0, TAU, TAU / 120], color=BLUE, stroke_width=5)
    path.set_stroke(opacity=opacity)
    g = VGroup(path)
    if with_heads:
        g.add(heads([(blob_pt(t, c, k), blob_tangent(t, c, k)) for t in HEAD_T]))
    g.path = path
    g.set_z_index(2)
    return tag(g, "curve_c")


def build_region(c=C0, k=1.0, opacity=0.14):
    pts = [blob_pt(t, c, k) for t in np.linspace(0, TAU, 160, endpoint=False)]
    r = VMobject().set_points_as_corners(pts + [pts[0]])
    r.set_fill(ORANGE, opacity).set_stroke(width=0).set_z_index(0)
    return tag(r, "region_d")


def label_c_pos():
    t = LABEL_C_T
    return blob_pt(t) + 0.5 * pt(np.cos(t), np.sin(t))


def build_field():
    g = VGroup()
    for i in range(-6, 7):
        for j in range(-3, 4):
            if i == 0 and j == 0:
                continue
            rel = pt(i * STEP, j * STEP)
            p = C0 + rel
            if np.linalg.norm(p - label_c_pos()) < 0.8:   # keep the C label clear of arrows
                continue
            F = pt(rel[0] - rel[1], rel[0] + rel[1])      # F = (x - y, x + y) around the blob center
            u = F / np.linalg.norm(F)
            L = float(np.clip(0.12 * np.linalg.norm(F) + 0.2, 0.2, 0.62))
            a = Arrow(p - u * L / 2, p + u * L / 2, buff=0, color=MUTED, stroke_width=3,
                      tip_length=min(0.14, L * 0.45), max_tip_length_to_length_ratio=0.5,
                      max_stroke_width_to_length_ratio=20)
            a.mid, a.unit = p, u
            g.add(a)
    g.set_z_index(1)
    return tag(g, "field")


def picture():
    """(field, curve_c, region_d, label_c, label_d): the swirling-field picture of s03-s06."""
    lc = tag(MathTex("C", color=BLUE, font_size=44).move_to(label_c_pos()).set_z_index(3), "label_c")
    ld = tag(MathTex("D", color=ORANGE, font_size=44).move_to(C0).set_z_index(3), "label_d")
    return build_field(), build_curve(), build_region(), lc, ld


SMALL_K, SMALL_SHIFT = 0.62, LEFT * 3.2


def to_small(m):
    """Shrink the picture into the left half (s05 on)."""
    return m.scale(SMALL_K, about_point=ORIGIN).shift(SMALL_SHIFT)


def small_pt(p):
    return p * SMALL_K + SMALL_SHIFT


WHEEL_POS = {"wheel_a": C0 + pt(0.8, -0.8), "wheel_b": C0 + pt(-0.8, 0.8), "wheel_c": C0 + pt(0.8, 0.8)}


def paddle(name, r=0.32):
    center = small_pt(WHEEL_POS[name])
    parts = [Circle(radius=r, fill_color=PANEL, fill_opacity=1, stroke_color=ORANGE, stroke_width=2)]
    for k in range(4):
        b = Rectangle(width=0.7 * r, height=0.22 * r, fill_color=FG if k == 0 else ORANGE, fill_opacity=1,
                      stroke_width=0)
        parts.append(b.shift(0.55 * r * E).rotate(k * PI / 2, about_point=ORIGIN))
    parts.append(Dot(radius=0.1 * r, color=FG))
    return tag(VGroup(*parts).shift(center).set_z_index(4), name)


RIGHT_X = 3.5


def curl_expr():
    f = MathTex(r"\frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y}", font_size=52, color=ORANGE)
    return tag(f.move_to(pt(RIGHT_X, 1.2)), "curl_expr")


def curl_word():
    return tag(txt("spin per unit area (curl)", 30, ORANGE).move_to(pt(RIGHT_X, 0.0)), "curl_word")


# ------------------------------------------------------------------ Parts 4-5: tiny squares

SQ_C, SQ_S = pt(-3.6, 0.6), 2.6


def make_sq(c=SQ_C, s=SQ_S, tag_id="square"):
    h = s / 2
    bl, br, tr, tl = c + pt(-h, -h), c + pt(h, -h), c + pt(h, h), c + pt(-h, h)
    fill = Polygon(bl, br, tr, tl, fill_color=ORANGE, fill_opacity=0, stroke_width=0)
    edges = [Line(bl, br), Line(br, tr), Line(tr, tl), Line(tl, bl)]  # bottom, right, top, left (ccw)
    for e in edges:
        e.set_stroke(BLUE, 6)
    g = VGroup(fill, *edges)
    g.fill, g.edges = fill, edges
    return tag(g, tag_id)


def sq_heads(c=SQ_C, s=SQ_S, skip=()):
    h = s / 2
    spots = [(c + pt(0, -h), E), (c + pt(h, 0), N), (c + pt(0, h), W), (c + pt(-h, 0), S)]
    return heads([sp for i, sp in enumerate(spots) if i not in skip], BLUE, 0.18)


def edge_names():
    h = SQ_S / 2
    spots = {"bottom": pt(0, -h + 0.45), "right": pt(h - 0.62, 0), "top": pt(0, h - 0.45), "left": pt(-h + 0.5, 0)}
    g = VGroup(*[txt(n, 24, MUTED).move_to(SQ_C + p) for n, p in spots.items()])
    return tag(g, "edge_names")


def sq_labels():
    h = SQ_S / 2
    corner = tag(MathTex("(x, y)", font_size=34, color=FG).move_to(SQ_C + pt(-h - 0.65, -h - 0.35)), "corner_label")
    dx = tag(MathTex(r"\Delta x", font_size=38, color=FG).move_to(SQ_C + pt(0, -h - 0.5)), "dx_label")
    dy = tag(MathTex(r"\Delta y", font_size=38, color=FG).move_to(SQ_C + pt(-h - 0.5, 0)), "dy_label")
    return corner, dx, dy


TERM_X = 3.2
TERM_TEX = {
    "bottom": (r"P(x, y)\,\Delta x", 2.7),
    "right": (r"+\,Q(x + \Delta x, y)\,\Delta y", 1.6),
    "top": (r"-\,P(x, y + \Delta y)\,\Delta x", 0.5),
    "left": (r"-\,Q(x, y)\,\Delta y", -0.6),
}


def term(name):
    s, y = TERM_TEX[name]
    return tag(MathTex(s, font_size=38, color=BLUE).move_to(pt(TERM_X, y)), "term_" + name)


def pair_q():
    f = MathTex(r"\approx \frac{\partial Q}{\partial x}\,\Delta x\,\Delta y", font_size=38, color=ORANGE)
    return tag(f.move_to(pt(TERM_X, 1.6)), "pair_q")


def pair_p():
    f = MathTex(r"\approx -\frac{\partial P}{\partial y}\,\Delta x\,\Delta y", font_size=38, color=ORANGE)
    return tag(f.move_to(pt(TERM_X, 0.5)), "pair_p")


def square_result():
    f = MathTex(r"\text{circulation}", r"\approx",
                r"\left( \frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y} \right) \Delta A",
                font_size=40, color=FG)
    f[0].set_color(BLUE)
    f[2].set_color(ORANGE)
    return tag(fit(f, max_width=6.6).move_to(pt(3.4, 1.1)), "square_result")


PAIR_Y = 0.6
LEFT_C, RIGHT_C = pt(-1.3, PAIR_Y), pt(1.3, PAIR_Y)


def two_squares():
    """State at the end of s13: (sq_left, sq_right, heads, shared_edge, up_arrow, down_arrow)."""
    left = make_sq(LEFT_C, tag_id="square")
    right = make_sq(RIGHT_C, tag_id="square_right")
    for q in (left, right):
        q.fill.set_fill(ORANGE, 0.25)
    hd = VGroup(sq_heads(LEFT_C, skip=(1,)), sq_heads(RIGHT_C, skip=(3,)))
    h = SQ_S / 2
    shared = tag(Rectangle(width=0.1, height=SQ_S, fill_color=FG, fill_opacity=0.5, stroke_width=0).move_to(pt(0, PAIR_Y)),
                 "shared_edge")
    up = tag(Arrow(pt(-0.4, PAIR_Y - 0.9), pt(-0.4, PAIR_Y + 0.9), buff=0, color=BLUE, stroke_width=5), "up_arrow")
    down = tag(Arrow(pt(0.4, PAIR_Y + 0.9), pt(0.4, PAIR_Y - 0.9), buff=0, color=BLUE, stroke_width=5), "down_arrow")
    return left, right, hd, shared, up, down


def pair_end():
    """State at the end of s14: (fill_left, fill_right, outer_rect) -- the two squares merged into one rectangle."""
    h = SQ_S / 2
    fills = []
    for c in (LEFT_C, RIGHT_C):
        f = Polygon(c + pt(-h, -h), c + pt(h, -h), c + pt(h, h), c + pt(-h, h), fill_color=ORANGE, fill_opacity=0.25,
                    stroke_width=0)
        fills.append(f)
    rect = Rectangle(width=2 * SQ_S, height=SQ_S, color=BLUE, stroke_width=6).move_to(pt(0, PAIR_Y))
    hs = heads([(pt(0, PAIR_Y - h), E), (pt(SQ_S, PAIR_Y), N), (pt(0, PAIR_Y + h), W), (pt(-SQ_S, PAIR_Y), S)],
               BLUE, 0.18)
    return fills[0], fills[1], tag(VGroup(rect, hs), "outer_rect")


# ------------------------------------------------------------------ Part 6: tiling the blob

C1 = pt(0, 0.3)
H0 = 0.55


def _inside(i, j, h):
    p = pt((i + 0.5) * h, (j + 0.5) * h)
    return np.linalg.norm(p) < blob_r(np.arctan2(p[1], p[0]))


def cells(h):
    n = int(3.0 / h) + 1
    return {(i, j) for i in range(-n, n) for j in range(-n, n) if _inside(i, j, h)}


def _v(v, h):
    return C1 + pt(v[0] * h, v[1] * h)


def staircase(h):
    """Outer boundary of the tiled region as closed polylines (a VGroup), blue."""
    ins = cells(h)
    nxt = {}
    for (i, j) in ins:
        if (i, j - 1) not in ins:
            nxt.setdefault((i, j), []).append((i + 1, j))
        if (i + 1, j) not in ins:
            nxt.setdefault((i + 1, j), []).append((i + 1, j + 1))
        if (i, j + 1) not in ins:
            nxt.setdefault((i + 1, j + 1), []).append((i, j + 1))
        if (i - 1, j) not in ins:
            nxt.setdefault((i, j + 1), []).append((i, j))
    g = VGroup()
    while nxt:
        start = cur = min(nxt)
        loop = [start]
        while cur in nxt:
            outs = nxt[cur]
            n = outs.pop()
            if not outs:
                del nxt[cur]
            loop.append(n)
            cur = n
            if cur == start:
                break
        g.add(VMobject().set_points_as_corners([_v(v, h) for v in loop]).set_stroke(BLUE, 5).set_fill(opacity=0))
    return g


def inner_edges(h):
    ins = cells(h)
    m = VMobject().set_stroke(MUTED, 1.5)
    for (i, j) in sorted(ins):
        if (i + 1, j) in ins:
            m.start_new_path(_v((i + 1, j), h))
            m.add_line_to(_v((i + 1, j + 1), h))
        if (i, j + 1) in ins:
            m.start_new_path(_v((i, j + 1), h))
            m.add_line_to(_v((i + 1, j + 1), h))
    return m


def cell_arrows(h):
    g = VGroup()
    for (i, j) in sorted(cells(h)):
        a = Arc(radius=0.13, start_angle=PI / 2 + 0.4, angle=1.6 * PI, color=BLUE, stroke_width=2.5)
        a.add_tip(tip_length=0.08, tip_width=0.08)
        g.add(a.move_to(_v((i + 0.5, j + 0.5), h)))
    return g


def tiled_state():
    """(region_d, curve_c, outer_edge) at the end of s15."""
    region = build_region(C1)
    curve = build_curve(C1, opacity=0.35, with_heads=False)
    return region, curve, tag(staircase(H0).set_z_index(3), "outer_edge")


REFINE_K = 0.85


def shrink(m):
    return m.scale(REFINE_K, about_point=C1)


def sum_circ_labels():
    s = tag(txt("sum of (spin × area)\nover all squares", 26, ORANGE).move_to(pt(-4.7, 0.3)), "sum_label")
    c = tag(txt("circulation around\nthe outside", 26, BLUE).move_to(pt(4.7, 0.3)), "circ_label")
    return s, c


def refined_state():
    """(region_d, curve_c, sum_label, circ_label) at the end of s16."""
    region = shrink(build_region(C1))
    curve = shrink(build_curve(C1, opacity=1.0, with_heads=False))
    s, c = sum_circ_labels()
    return region, curve, s, c


# ------------------------------------------------------------------ Parts 7-8: checklist and worked example

LEFT_X = -6.4


def left_at(m, y):
    return m.move_to(pt(0, y)).align_to(pt(LEFT_X, 0), LEFT)


def checklist_title():
    return tag(title_text("The recipe", font_size=44).move_to(pt(0, 3.2)), "checklist_title")


def step(n):
    if n == 3:
        m = VGroup(txt("3. Compute", 30), MathTex(r"\frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y}",
                                                  font_size=40, color=ORANGE)).arrange(RIGHT, buff=0.25)
    else:
        s = {1: "1. Is C closed, and does it go counterclockwise\n    (region on your left)?",
             2: "2. Read off P (the thing next to dx)\n    and Q (the thing next to dy).",
             4: "4. Integrate that over the region D."}[n]
        m = txt(s, 30)
    return tag(left_at(m, {1: 1.8, 2: 0.4, 3: -0.8, 4: -1.9}[n]), f"step{n}")


def problem():
    f = MathTex(r"\oint_C (x - y)\,dx + (x + y)\,dy", font_size=46, color=BLUE)
    return tag(f.move_to(pt(0, 3.3)), "problem")


def problem_c():
    return tag(txt("C = unit circle, counterclockwise", 28, MUTED).move_to(pt(0, 2.45)), "problem_c")


UC = pt(3.8, 0.2)


def unit_circle():
    c = Circle(radius=1.5, color=BLUE, stroke_width=6).move_to(UC)
    hs = heads([(UC + 1.5 * pt(np.cos(t), np.sin(t)), pt(-np.sin(t), np.cos(t))) for t in (0.5, 2.6, 4.6)], BLUE, 0.18)
    g = VGroup(c, hs)
    g.circle, g.heads = c, hs
    return tag(g, "unit_circle")


def check1():
    return tag(left_at(txt("1. closed, counterclockwise ✓", 30, GOOD), 1.4), "check1")


def step2_pq():
    return tag(left_at(MathTex(r"P = x - y, \quad Q = x + y", font_size=40, color=FG), 0.3), "step2_pq")


def step3_curl():
    f = MathTex(r"\frac{\partial Q}{\partial x} - \frac{\partial P}{\partial y}", r"= 1 - (-1) = 2", font_size=40,
                color=ORANGE)
    return tag(left_at(fit(f, max_width=8.0), -0.8), "step3_curl")


# ------------------------------------------------------------------ Parts 9-10: direct computation, traps

def direct_title():
    return tag(title_text("The long way", font_size=44).move_to(pt(0, 3.4)), "direct_title")


def param():
    return tag(MathTex(r"x = \cos t, \quad y = \sin t, \quad 0 \le t \le 2\pi", font_size=40).move_to(pt(0, 2.0)), "param")


def differentials():
    return tag(MathTex(r"dx = -\sin t\,dt, \quad dy = \cos t\,dt", font_size=40).move_to(pt(0, 1.0)), "differentials")


def traps_title():
    return tag(title_text("Three traps", font_size=44).move_to(pt(0, 3.3)), "traps_title")


def trap(n):
    s = {1: "1. Clockwise curve: the answer flips sign.",
         2: "2. Curve not closed: Green's theorem does not apply directly.\n    Close the curve first, then subtract the piece you added.",
         3: "3. Don't swap P and Q: it is dQ/dx minus dP/dy, in that order."}[n]
    return tag(left_at(txt(s, 30), {1: 2.0, 2: 0.5, 3: -1.0}[n]), f"trap{n}")
