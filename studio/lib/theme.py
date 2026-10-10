"""One place for colors and fonts so every scene looks like the same video."""

from __future__ import annotations

import os

THEME = {
    "bg": "#0f1117",
    "fg": "#e8e6e3",
    "muted": "#8a8f98",
    "accent": "#4cc9f0",   # primary highlight
    "accent2": "#f7b267",  # secondary highlight
    "good": "#7bd389",
    "bad": "#f25f5c",
    "panel": "#1b1f2a",
    "font": "DejaVu Sans",
    "mono": "DejaVu Sans Mono",
    "title_size": 48,
    "body_size": 32,
    "caption_size": 26,
    "small_size": 22,
}


def apply_theme(scene) -> None:
    """Set the background from the storyboard (STUDIO_BG env) or the theme."""
    scene.camera.background_color = os.environ.get("STUDIO_BG", THEME["bg"])
