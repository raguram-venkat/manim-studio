"""Shared geometry for the surface-integrals scenes.

Seamless scenes rebuild the previous scene's last picture from these functions,
so a picture used in two scenes MUST come from here. Scene files import this as `import common as G`.
Colors: BLUE = flat (u, v) side, ORANGE = curved side (dome, patches, dS, stretch factor), GOOD = answers.
The dome is a flat 2D drawing (orthographic view from a raised camera), never a 3D scene.
"""

from pathlib import Path

import numpy as np
import yaml
from manim import *
from studio.lib import *

BLUE, ORANGE = THEME["accent"], THEME["accent2"]
FG, MUTED, GOOD, BAD, PANEL = THEME["fg"], THEME["muted"], THEME["good"], THEME["bad"], THEME["panel"]


def lines(scene_id):
    """Narration lines of a scene, straight from the storyboard (so they are always verbatim)."""
    sb = yaml.safe_load((Path(__file__).parent.parent / "storyboard.yaml").read_text())
    return next(s["narration"] for s in sb["scenes"] if s["id"] == scene_id)


def pt(x, y):
    return np.array([x, y, 0.0])


def M(*parts, size=40, color=FG):
    return MathTex(*parts, font_size=size, color=color)


def place(m, x_left, y):
    """Left-align `m` at x_left and put its vertical center at y."""
    return m.shift(pt(x_left - m.get_left()[0], y - m.get_center()[1]))


def stickman(h=0.42, color=None):
    """Tiny stick figure; submobject 0 is the raised arm (see wave)."""
    color = color or MUTED
    kw = dict(color=color, stroke_width=2)
    arm = Line(pt(0, 0.05), pt(0.14, 0.2), **kw)
    parts = [arm, Circle(radius=0.07, **kw).move_to(pt(0, 0.3)), Line(pt(0, 0.23), pt(0, -0.1), **kw),
             Line(pt(0, 0.05), pt(-0.13, -0.05), **kw), Line(pt(0, -0.1), pt(-0.1, -0.3), **kw),
             Line(pt(0, -0.1), pt(0.1, -0.3), **kw)]
    return VGroup(*parts).scale_to_fit_height(h)


def wave(man, n=3):
    """Swing the raised arm down and up n times. Animates the whole figure so it stays one mobject."""
    arm = man[0]
    base, pivot = arm.copy(), arm.get_start()

    def f(_, alpha):
        arm.become(base).rotate(-0.8 * abs(np.sin(n * PI * alpha)), about_point=pivot)
    return UpdateFromAlphaFunc(man, f)


# ------------------------------------------------------------------ the dome (2D projection)

TILT = 0.5            # camera elevation (radians)
R0 = 2.0              # dome radius on screen
NU, NV = 12, 5        # grid: NU cells around (u -> theta), NV cells down from the top (v -> phi)
CELL = 0.42
GRID_C = pt(-4.0, 0.3)
DOME_C = pt(3.7, -0.2)


def sph(phi, th, R=R0, c=DOME_C):
    y, z = np.sin(phi) * np.sin(th), np.cos(phi)
    return c + R * pt(np.sin(phi) * np.cos(th), y * np.sin(TILT) + z * np.cos(TILT))


def visible(phi, th):
    y, z = np.sin(phi) * np.sin(th), np.cos(phi)
    return -y * np.cos(TILT) + z * np.sin(TILT) > -1e-9


def curve_runs(f, ts, R, c, color, width, opacity=1.0):
    """Polylines of the visible parts of the curve t -> (phi, theta)."""
    out, cur = [], []
    for t in ts:
        phi, th = f(t)
        if visible(phi, th):
            cur.append(sph(phi, th, R, c))
        else:
            if len(cur) > 1:
                out.append(cur)
            cur = []
    if len(cur) > 1:
        out.append(cur)
    return [VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity).set_points_as_corners(p)
            for p in out]


def dome_outline(R=R0, c=DOME_C, width=3.5):
    arc = Arc(radius=R, start_angle=0, angle=PI, arc_center=c, color=ORANGE, stroke_width=width)
    rim = curve_runs(lambda t: (PI / 2, t), np.linspace(PI, 2 * PI, 60), R, c, ORANGE, width)
    return VGroup(arc, *rim)


def dome_grid(R=R0, c=DOME_C, rings=NV - 1, meridians=NU):
    g = VGroup()
    for j in range(1, rings + 1):
        phi = (PI / 2) * j / (rings + 1)
        g.add(*curve_runs(lambda t, p=phi: (p, t), np.linspace(0, 2 * PI, 100), R, c, ORANGE, 1.2, 0.75))
    for i in range(meridians):
        th = 2 * PI * i / meridians
        g.add(*curve_runs(lambda t, h=th: (t, h), np.linspace(0, PI / 2, 30), R, c, ORANGE, 1.2, 0.75))
    return g


def patch_poly(iu, iv, fill=0.55):
    """The dome patch that grid cell (iu, iv) maps to."""
    p0, p1 = (PI / 2) * (1 - (iv + 1) / NV), (PI / 2) * (1 - iv / NV)
    t0, t1 = 2 * PI * iu / NU, 2 * PI * (iu + 1) / NU
    ts, ps = np.linspace(t0, t1, 8), np.linspace(p0, p1, 8)
    pts = ([sph(p0, t) for t in ts] + [sph(p, t1) for p in ps]
           + [sph(p1, t) for t in ts[::-1]] + [sph(p, t0) for p in ps[::-1]])
    return Polygon(*pts, color=ORANGE, stroke_width=2, fill_color=ORANGE, fill_opacity=fill)


def cell_sq(iu, iv, fill=0.0, stroke=1.5):
    c = GRID_C + pt((iu + 0.5 - NU / 2) * CELL, (iv + 0.5 - NV / 2) * CELL)
    return Square(CELL, color=BLUE, stroke_width=stroke, fill_color=BLUE, fill_opacity=fill).move_to(c)


# ------------------------------------------------------------------ Part 2: the s02-s05 picture

SC = 0.55
OFF = pt(-2.945, 1.935)
PAIR = (8, 1)         # the grid cell zoomed on in s03-s05


def xf(m):
    return m.scale(SC, about_point=ORIGIN).shift(OFF)


def xf_anim(m):
    return m.animate.scale(SC, about_point=ORIGIN).shift(OFF)


TOP_IDS = ["flat_grid", "label_d", "map_arrow", "dome", "dome_grid", "label_s"]


def top_mobs(shrunk=False, extras=False):
    grid = VGroup(*[cell_sq(i, j) for j in range(NV) for i in range(NU)])
    grid.add(M("u", size=32, color=BLUE).move_to(GRID_C + pt(NU * CELL / 2 - 0.3, -NV * CELL / 2 - 0.3)),
             M("v", size=32, color=BLUE).move_to(GRID_C + pt(-NU * CELL / 2 - 0.3, NV * CELL / 2 - 0.3)))
    label_d = M("D", size=44, color=BLUE).move_to(GRID_C + pt(0, -NV * CELL / 2 - 0.7))
    arrow = VGroup(Arrow(pt(-1.1, 0.4), pt(1.2, 0.4), color=FG, buff=0, stroke_width=5),
                   M(r"\mathbf{r}(u,v)", size=34).move_to(pt(0.05, 0.95)))
    m = {
        "flat_grid": grid, "label_d": label_d, "map_arrow": arrow,
        "dome": dome_outline(), "dome_grid": dome_grid(),
        "label_s": M("S", size=44, color=ORANGE).move_to(DOME_C + pt(0, -1.6)),
    }
    if extras:
        m["cell"] = cell_sq(*PAIR, fill=0.6, stroke=2.5)
        m["patch"] = patch_poly(*PAIR)
    for k, v in m.items():
        tag(v, k)
        if shrunk:
            xf(v)
    return m


BIG_CELL_C = pt(-4.0, -1.3)
P0 = pt(2.6, -2.0)
EDGE_U, EDGE_V = pt(2.3, 0.35), pt(0.5, 1.5)


def zoom_state():
    """Everything on screen at the end of s03 (and the start of s04)."""
    m = top_mobs(shrunk=True, extras=True)
    m["big_cell"] = Rectangle(width=2.0, height=1.4, color=BLUE, stroke_width=3,
                              fill_color=BLUE, fill_opacity=0.35).move_to(BIG_CELL_C)
    m["du_label"] = M("du", size=34, color=BLUE).move_to(BIG_CELL_C + pt(0, -1.0))
    m["dv_label"] = M("dv", size=34, color=BLUE).move_to(BIG_CELL_C + pt(-1.4, 0))
    m["big_patch"] = Polygon(P0, P0 + EDGE_U, P0 + EDGE_U + EDGE_V, P0 + EDGE_V, color=ORANGE, stroke_width=3,
                             fill_color=ORANGE, fill_opacity=0.35)
    m["zoom_arrow"] = VGroup(Arrow(pt(-2.6, -1.3), pt(1.0, -1.3), color=FG, buff=0, stroke_width=5),
                             M(r"\mathbf{r}", size=34).move_to(pt(-0.8, -0.95)))
    for k in ("big_cell", "du_label", "dv_label", "big_patch", "zoom_arrow"):
        tag(m[k], k)
    return m


def edges_state():
    m = {
        "edge_u": Arrow(P0, P0 + EDGE_U, color=FG, buff=0, stroke_width=5),
        "edge_u_label": M(r"\mathbf{r}_u \, du", size=30).move_to(P0 + EDGE_U / 2 + pt(0, -0.4)),
        "edge_v": Arrow(P0, P0 + EDGE_V, color=FG, buff=0, stroke_width=5),
        "edge_v_label": M(r"\mathbf{r}_v \, dv", size=30).move_to(P0 + EDGE_V / 2 + pt(-0.75, 0)),
    }
    for k, v in m.items():
        tag(v, k)
    return m


def ds_formula():
    f = M(r"dS", "=", r"\left| \mathbf{r}_u \times \mathbf{r}_v \right|", r"\, du \, dv", size=38)
    f[0].set_color(ORANGE)
    f[2].set_color(ORANGE)
    f[3].set_color(BLUE)
    return tag(f.move_to(pt(3.8, 2.4)), "ds_formula")


def surface_formula():
    f = M(r"\iint_S f \, dS", "=", r"\iint_D", r"f(\mathbf{r}(u,v))",
          r"\left| \mathbf{r}_u \times \mathbf{r}_v \right|", r"\, du \, dv", size=44)
    f[0].set_color(ORANGE)
    f[2].set_color(BLUE)
    f[4].set_color(ORANGE)
    f[5].set_color(BLUE)
    fit(f, max_width=12.4)
    return tag(f.move_to(pt(0, 0.2)), "surface_formula")


# ------------------------------------------------------------------ Part 3: the s06-s09 picture

LEFT = -6.6
Y_PROBLEM, Y_PARAM, Y_RANGES, Y_STRETCH, Y_INTEGRAL = 3.0, 1.9, 0.9, -0.1, -1.6


def problem():
    return tag(place(M(r"\iint_S z \, dS", size=46), LEFT, Y_PROBLEM), "problem")


def problem_text(problem_mob):
    t = M(r"S = \text{upper unit hemisphere}", size=34, color=ORANGE)
    return tag(t.next_to(problem_mob, RIGHT, buff=0.7), "problem_text")


def small_dome():
    c = pt(4.9, 1.2)
    axis = VGroup(Arrow(c, c + pt(0, 2.4), color=MUTED, buff=0, stroke_width=3),
                  M("z", size=30, color=MUTED).move_to(c + pt(0.3, 2.35)))
    g = VGroup(dome_outline(1.5, c, 3), dome_grid(1.5, c, rings=2, meridians=8), axis)
    return tag(g, "small_dome")


def param():
    f = M(r"\mathbf{r}(\varphi, \theta) = (", r"\sin\varphi\cos\theta", ",", r"\sin\varphi\sin\theta", ",",
          r"\cos\varphi", ")", size=36)
    fit(f, max_width=9.4)
    return tag(place(f, LEFT, Y_PARAM), "param")


def ranges():
    f = M(r"0 \le \varphi \le \tfrac{\pi}{2}, \quad 0 \le \theta \le 2\pi", size=36, color=BLUE)
    return tag(place(f, LEFT, Y_RANGES), "ranges")


def stretch():
    f = M(r"\left| \mathbf{r}_\varphi \times \mathbf{r}_\theta \right|", "=", r"\sin\varphi", size=40)
    f[0].set_color(ORANGE)
    f[2].set_color(ORANGE)
    return tag(place(f, LEFT, Y_STRETCH), "stretch")


def integral():
    f = M(r"\iint_S z \, dS", "=", r"\int_0^{2\pi} \int_0^{\pi/2}", r"\cos\varphi", r"\sin\varphi",
          r"\, d\varphi \, d\theta", size=42)
    f[2].set_color(BLUE)
    f[4].set_color(ORANGE)
    return tag(place(f, LEFT, Y_INTEGRAL), "integral")


def step_line(rhs, id_, color=FG):
    """One-line version of the working: 'lhs = rhs', left-aligned where `integral` sits."""
    f = M(r"\iint_S z \, dS", "=", rhs, size=42, color=color)
    f[2].set_color(color)
    return tag(place(f, LEFT, Y_INTEGRAL), id_)
