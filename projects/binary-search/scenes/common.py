"""Shared state for this project. s02 animates these in; s03 starts from them
(transition_in: seamless), so both scenes MUST build them with the same function."""

from manim import *
from studio.lib import *

VALUES = [2, 5, 8, 12, 16, 23, 38, 45, 56, 72, 91]
TARGET = 72


def setup_state():
    arr = tag(ArrayRow(VALUES), "arr")
    target = tag(Text(f"target = {TARGET}", font=THEME["mono"], font_size=THEME["body_size"],
                      color=THEME["accent2"]), "target").to_corner(UL, buff=0.6)
    low = tag(Pointer("low", THEME["accent"]).point_at(arr, 0), "low_ptr")
    high = tag(Pointer("high", THEME["accent"]).point_at(arr, len(VALUES) - 1), "high_ptr")
    return arr, target, low, high
