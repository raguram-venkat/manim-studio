import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s01_hook")


class S01Hook(StudioScene):
    def construct(self):
        title = tag(title_text("Surface integrals:\nadding things up on a curved surface", font_size=44)
                    .to_edge(UP, buff=0.6), "title")
        flat = tag(Rectangle(width=3.2, height=1.8, color=G.BLUE, stroke_width=3, fill_color=G.BLUE,
                             fill_opacity=0.25).move_to(G.pt(-3.8, -0.7)), "flat_icon")
        dome = tag(G.dome_outline(1.5, G.pt(3.8, -1.1), 4), "dome_icon")
        self.play(Write(title), run_time=2)
        with self.narrate(L[0]) as n:
            self.play(FadeIn(flat, shift=UP * 0.2), run_time=min(1.5, n.duration))
        # easter egg (review note n_0001): a tiny stick figure appears at 7 s and waves from the top-left corner
        man = tag(G.stickman().move_to(G.pt(-6.75, 3.5)), "stickman")
        with self.narrate(L[1]) as n:
            self.play(Create(dome), run_time=1.5)
            self.wait(0.5)
            self.play(FadeIn(man), run_time=0.4)
        self.play(G.wave(man, 3), run_time=1.6)
        self.wait(0.5)
