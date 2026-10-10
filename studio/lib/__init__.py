"""Primitives library: the small, tested vocabulary scenes are built from.

Composing these is far less error-prone for an LLM than writing raw Manim
layout code. Add your own components here as you notice repeated patterns,
and add a test for each in tests/ so they stay tested.
"""

from .theme import THEME, apply_theme
from .core import StudioScene, Narration, tag, fit, title_text, caption_text, SAFE_W, SAFE_H
from .array import ArrayRow, Pointer
from .code import CodeBlock

__all__ = [
    "THEME",
    "apply_theme",
    "StudioScene",
    "Narration",
    "tag",
    "fit",
    "title_text",
    "caption_text",
    "SAFE_W",
    "SAFE_H",
    "ArrayRow",
    "Pointer",
    "CodeBlock",
]
