"""A simple code panel with a moving line highlight (no LaTeX, no Pygments needed)."""

from __future__ import annotations

from manim import LEFT, RoundedRectangle, Rectangle, Text, VGroup

from .theme import THEME
from .core import fit


class CodeBlock(VGroup):
    """code = CodeBlock(["def f(x):", "    return x"], font_size=24)
    self.play(code.highlight_line(1))   # 0-based line index
    """

    def __init__(self, lines: list[str], font_size: int = 24, max_width: float = 6.5, **kwargs):
        super().__init__(**kwargs)
        self.lines = VGroup(*[
            Text(line if line.strip() else " ", font=THEME["mono"], font_size=font_size, color=THEME["fg"])
            for line in lines
        ])
        self.lines.arrange(direction=[0, -1, 0], aligned_edge=LEFT, buff=0.12)
        # Preserve indentation: Text strips leading spaces, so shift by space count.
        char_w = Text("M", font=THEME["mono"], font_size=font_size).width
        left = self.lines.get_left()[0]
        for t, raw in zip(self.lines, lines):
            indent = len(raw) - len(raw.lstrip(" "))
            t.shift([left + indent * char_w - t.get_left()[0], 0, 0])
        self.panel = RoundedRectangle(corner_radius=0.15, width=self.lines.width + 0.6,
                                      height=self.lines.height + 0.5, fill_color=THEME["panel"],
                                      fill_opacity=1, stroke_color=THEME["muted"], stroke_width=1)
        self.panel.move_to(self.lines)
        self.bar = Rectangle(width=self.panel.width - 0.2, height=self.lines[0].height + 0.12,
                             fill_color=THEME["accent"], fill_opacity=0.18, stroke_width=0)
        self.bar.move_to([self.panel.get_center()[0], self.lines[0].get_center()[1], 0])
        self.bar.set_opacity(0)
        self.add(self.panel, self.bar, self.lines)
        fit(self, max_width=max_width)

    def highlight_line(self, i: int):
        y = self.lines[i].get_center()[1]
        return self.bar.animate.set_fill(opacity=0.18).move_to([self.bar.get_center()[0], y, 0])
