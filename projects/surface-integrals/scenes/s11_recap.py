import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s11_recap")


class S11Recap(StudioScene):
    def construct(self):
        title = tag(title_text("Recipe", font_size=44).to_edge(UP, buff=0.7), "recap_title")
        s1 = G.M(r"\text{1. Parametrize: } \mathbf{r}(u,v) \text{ for } (u,v) \text{ in } ", "D", size=38)
        s1[1].set_color(G.BLUE)
        s2 = G.M(r"\text{2. Stretch factor: }", r"\left| \mathbf{r}_u \times \mathbf{r}_v \right|", size=38)
        s2[1].set_color(G.ORANGE)
        s3 = G.M(r"\text{3. Integrate: } \iint_D f(\mathbf{r}(u,v)) \, \left| \mathbf{r}_u \times \mathbf{r}_v \right| \, du \, dv", size=38)
        steps = [tag(fit(G.place(s, -6.0, y), max_width=12), k)
                 for s, y, k in ((s1, 1.4, "step1"), (s2, 0.0, "step2"), (s3, -1.4, "step3"))]
        with self.narrate(L[0]) as n:
            self.play(FadeIn(title), run_time=0.8)
            for s in steps:
                self.play(Write(s), run_time=2)
                self.wait(0.6)
        with self.narrate(L[1]) as n:
            for s in steps:
                self.play(Indicate(s, color=G.ORANGE, scale_factor=1.05), run_time=0.8)
        self.wait(1)
