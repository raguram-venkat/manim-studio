import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

from s15_pie_intro import empty_pie

SID = "s16_pie_parts"
L = G.lines(SID)


class S16PieParts(StudioScene):
    def construct(self):
        title = G.pie_title()
        start = empty_pie()
        self.add(title, start)  # the circle as s15 showed it
        grey, friends = G.pie_group(False)
        quarters = tag(VGroup(*grey.values()), "pie")
        colored, _ = G.pie_group(True)
        walk = tag(VGroup(grey["walk1"], grey["walk2"]), "walk_part")
        label = tag(G.walk_label(), "walk_label")
        rim = G.pie_rim()

        with self.narrate(L[0], caption=True) as n:
            self.play(start.animate.move_to(G.PIE_B), run_time=0.8)
            self.play(FadeOut(start), FadeIn(quarters), FadeIn(rim), run_time=0.6)
            self.play(*[q.animate.shift(0.25 * normalize(q.get_center() - G.PIE_B)) for q in quarters], run_time=0.6)
            self.play(*[q.animate.shift(-0.25 * normalize(q.get_center() - G.PIE_B)) for q in quarters], run_time=0.6)
            self.play(LaggedStart(*[FadeIn(f, scale=0.5) for f in friends.values()], lag_ratio=0.3), run_time=1.2)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(grey["walk1"].animate.set_fill(G.GREEN), grey["walk2"].animate.set_fill(G.GREEN), run_time=1.0)
            self.play(FadeIn(label, shift=RIGHT * 0.3), run_time=0.8)
            self.play(Indicate(label, color=G.YEL), run_time=0.8)
        G.finish(self, SID)
