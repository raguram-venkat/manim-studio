"""Array visualisation for algorithm walkthroughs (search, sort, two pointers...)."""

from __future__ import annotations

from manim import DOWN, RIGHT, UP, AnimationGroup, Arrow, Indicate, Square, Text, VGroup

from .theme import THEME
from .core import fit, SAFE_W


class ArrayRow(VGroup):
    """A row of boxed values with optional index labels underneath.

    arr = ArrayRow([1, 3, 5, 7])
    arr.cell(2)                         -> the Square of index 2
    self.play(arr.highlight(2))         -> outline + tint box 2
    self.play(arr.grey_out(range(0, 2))) -> grey out a range (eliminated half)
    self.play(arr.reset())              -> back to the default look
    """

    def __init__(self, values, cell_size: float = 0.9, show_index: bool = True,
                 font_size: int | None = None, **kwargs):
        super().__init__(**kwargs)
        self.values = list(values)
        font_size = font_size or THEME["body_size"]
        self.cells = VGroup()
        self.labels = VGroup()
        for v in self.values:
            sq = Square(side_length=cell_size, stroke_color=THEME["fg"], stroke_width=3)
            lab = Text(str(v), font=THEME["mono"], font_size=font_size, color=THEME["fg"])
            fit(lab, max_width=cell_size * 0.8, max_height=cell_size * 0.6)
            self.cells.add(sq)
            self.labels.add(lab)
        self.cells.arrange(RIGHT, buff=0)
        for sq, lab in zip(self.cells, self.labels):
            lab.move_to(sq)
        self.add(self.cells, self.labels)
        self.indices = VGroup()
        if show_index:
            for i, sq in enumerate(self.cells):
                idx = Text(str(i), font=THEME["mono"], font_size=THEME["small_size"], color=THEME["muted"])
                idx.next_to(sq, DOWN, buff=0.15)
                self.indices.add(idx)
            self.add(self.indices)
        fit(self, max_width=SAFE_W)

    def cell(self, i: int) -> Square:
        return self.cells[i]

    def label(self, i: int) -> Text:
        return self.labels[i]

    def highlight(self, i: int, color: str | None = None, indicate: bool = False):
        color = color or THEME["accent"]
        anims = [self.cells[i].animate.set_stroke(color, width=6).set_fill(color, opacity=0.18)]
        if indicate:
            anims.append(Indicate(self.labels[i], color=color))
        return AnimationGroup(*anims)

    def grey_out(self, idxs, color: str | None = None):
        color = color or THEME["muted"]
        anims = []
        for i in idxs:
            anims.append(self.cells[i].animate.set_stroke(color, width=2).set_fill(opacity=0))
            anims.append(self.labels[i].animate.set_opacity(0.35))
        return AnimationGroup(*anims)

    def reset(self, idxs=None):
        idxs = range(len(self.values)) if idxs is None else idxs
        anims = []
        for i in idxs:
            anims.append(self.cells[i].animate.set_stroke(THEME["fg"], width=3).set_fill(opacity=0))
            anims.append(self.labels[i].animate.set_opacity(1))
        return AnimationGroup(*anims)

    def anchor(self, i: int, side: str = "up"):
        """Point just outside cell i: above the box ("up") or below its index label ("down")."""
        if side == "up":
            return self.cells[i].get_top()
        below = self.indices[i] if len(self.indices) else self.cells[i]
        return below.get_bottom()



class Pointer(VGroup):
    """An arrow plus a short label that points at one cell of an ArrayRow.

    lo = Pointer("low", THEME["accent"]).point_at(arr, 0)    # above cell 0
    self.play(FadeIn(lo))
    self.play(lo.animate.point_at(arr, 3))                     # slide to cell 3
    side="down" puts the pointer below the index labels (use for a second pointer
    that would otherwise collide with the first).
    """

    def __init__(self, label: str, color: str | None = None, side: str = "up", length: float = 0.7, **kwargs):
        super().__init__(**kwargs)
        if side not in ("up", "down"):
            raise ValueError("side must be 'up' or 'down'")
        self.side = side
        color = color or THEME["accent"]
        start_y = length if side == "up" else -length  # tip always ends at y=0, pointing at the array
        self.arrow = Arrow(start=[0, start_y, 0], end=[0, 0, 0], buff=0, color=color,
                           stroke_width=5, max_tip_length_to_length_ratio=0.35)
        self.text = Text(label, font=THEME["font"], font_size=THEME["small_size"], color=color)
        self.text.next_to(self.arrow, UP if side == "up" else DOWN, buff=0.1)
        self.add(self.arrow, self.text)

    def point_at(self, arr: ArrayRow, i: int, gap: float = 0.08):
        tip = self.arrow.get_end()
        target = arr.anchor(i, self.side)
        offset = gap if self.side == "up" else -gap
        self.shift(target - tip + [0, offset, 0])
        return self
