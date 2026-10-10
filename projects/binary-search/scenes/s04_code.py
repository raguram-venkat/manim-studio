from manim import *
from studio.lib import *

CODE = [
    "def binary_search(a, target):",
    "    low, high = 0, len(a) - 1",
    "    while low <= high:",
    "        mid = (low + high) // 2",
    "        if a[mid] == target:",
    "            return mid",
    "        if a[mid] < target:",
    "            low = mid + 1",
    "        else:",
    "            high = mid - 1",
    "    return -1",
]


class S04Code(StudioScene):
    def construct(self):
        code = tag(CodeBlock(CODE, font_size=24, max_width=8), "code").shift(UP * 0.5)
        complexity = tag(Text("Each step halves the range: O(log n)", font=THEME["font"],
                              font_size=THEME["body_size"], color=THEME["accent"]), "complexity")
        fit(complexity).next_to(code, DOWN, buff=0.4)

        with self.narrate("In code, every pass of the loop halves the range.") as n:
            self.play(FadeIn(code, shift=UP * 0.2), run_time=1)
            for line in (3, 6, 7):  # mid, compare, move low
                self.play(code.highlight_line(line), run_time=n.duration / 6)
        with self.narrate("So binary search takes logarithmic time.") as n:
            self.play(Write(complexity), run_time=1.5)
        self.wait(1.5)
