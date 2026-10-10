import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
from common import TARGET, VALUES, setup_state

LINES = [
    "Check the middle. Twenty three is too small, so throw away the left half.",
    "The new middle is fifty six. Still too small.",
    "Now the middle is seventy two. Found it, in three checks instead of ten.",
]


class S03Trace(StudioScene):
    def construct(self):
        arr, target, low, high = setup_state()
        self.add(arr, target, low, high)  # seamless: identical to the last frame of s02

        mid_ptr = compare = None
        lo, hi, step = 0, len(VALUES) - 1, 0
        while lo <= hi:
            mid = (lo + hi) // 2
            v = VALUES[mid]
            with self.narrate(LINES[step]) as n:
                if mid_ptr is None:
                    mid_ptr = tag(Pointer("mid", THEME["accent2"], side="down").point_at(arr, mid), "mid_ptr")
                    self.play(FadeIn(mid_ptr, shift=UP * 0.3), arr.highlight(mid, THEME["accent2"]), run_time=0.8)
                else:
                    self.play(mid_ptr.animate.point_at(arr, mid), arr.highlight(mid, THEME["accent2"]), run_time=0.8)

                text, color = ((f"{v} = {TARGET}  ->  found", THEME["good"]) if v == TARGET else
                               (f"{v} < {TARGET}  ->  go right", THEME["accent"]) if v < TARGET else
                               (f"{v} > {TARGET}  ->  go left", THEME["accent"]))
                new_compare = tag(Text(text, font=THEME["mono"], font_size=THEME["body_size"], color=color),
                                  "compare").to_edge(UP, buff=0.8)
                self.play(FadeIn(new_compare) if compare is None else ReplacementTransform(compare, new_compare),
                          run_time=0.6)
                compare = new_compare

                if v == TARGET:
                    self.play(arr.highlight(mid, THEME["good"], indicate=True), run_time=1)
                    found = tag(Text("Found at index 9", font=THEME["font"], font_size=THEME["body_size"],
                                     color=THEME["good"]), "found").next_to(arr, DOWN, buff=1.6)
                    self.play(FadeIn(found, shift=UP * 0.2), run_time=0.8)
                    break
                if v < TARGET:
                    self.play(arr.grey_out(range(lo, mid + 1)), run_time=0.6)
                    lo = mid + 1
                    self.play(low.animate.point_at(arr, lo), run_time=0.6)
                else:
                    self.play(arr.grey_out(range(mid, hi + 1)), run_time=0.6)
                    hi = mid - 1
                    self.play(high.animate.point_at(arr, hi), run_time=0.6)
            self.wait(0.4)
            step += 1
        self.wait(2.5)
