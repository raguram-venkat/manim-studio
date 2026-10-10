import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
from common import setup_state


class S02Setup(StudioScene):
    def construct(self):
        arr, target, low, high = setup_state()

        with self.narrate("Here is our array, and we are looking for seventy two.") as n:
            self.play(LaggedStart(*[FadeIn(VGroup(c, l, i), shift=DOWN * 0.2)
                                    for c, l, i in zip(arr.cells, arr.labels, arr.indices)], lag_ratio=0.12),
                      run_time=2)
            self.play(FadeIn(target), run_time=0.8)

        with self.narrate("Low starts at the first index, and high at the last.") as n:
            self.play(FadeIn(low, shift=DOWN * 0.3), FadeIn(high, shift=DOWN * 0.3), run_time=1.2)
        self.wait(1)  # end on a clean frame: s03 continues from exactly this picture
