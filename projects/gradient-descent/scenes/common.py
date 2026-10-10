"""Shared setup for scenes in this project (axes + loss curve), so s02 and s03 match exactly."""

from manim import *
from studio.lib import *


def loss(w):
    return (w - 2) ** 2 + 0.5


def grad(w):
    return 2 * (w - 2)


def make_axes():
    axes = Axes(x_range=[-2, 6, 1], y_range=[0, 14, 2], x_length=9, y_length=5,
                axis_config={"color": THEME["muted"], "include_numbers": True, "font_size": 24},
                tips=False)
    axes.shift(UP * 0.4)
    curve = axes.plot(loss, x_range=[-1.6, 5.6], color=THEME["accent"], stroke_width=4)
    return axes, curve
