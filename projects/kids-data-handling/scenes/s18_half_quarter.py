import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s18_half_quarter"
L = G.lines(SID)


class S18HalfQuarter(StudioScene):
    def construct(self):
        title = G.pie_title()
        parts, friends = G.pie_group(True)
        rim = G.pie_rim()
        pie = tag(VGroup(*parts.values()), "pie")
        labels = VGroup(G.walk_label(), G.bus_label(), G.car_label())
        self.add(title, pie, rim, *friends.values(), labels)  # s17's last picture
        half = VGroup(parts["walk1"], parts["walk2"], friends["walk1"], friends["walk2"])
        quarter = VGroup(parts["bus"], friends["bus"])
        half_label = tag(G.big_label("HALF", "= 2 friends", G.GREEN, size=56, sub_size=36).move_to(G.WALK_LABEL_AT), "half_label")
        quarter_label = tag(G.big_label("QUARTER", "= 1 friend", G.YEL, size=52, sub_size=36).move_to(G.BUS_LABEL_AT + RIGHT * 0.35), "quarter_label")
        most = tag(G.txt("Most friends walk!", 52, G.GREEN, bold=True).move_to(G.pt(3.0, 3.2)), "most_label")
        kw = dict(feet=G.pt(-5.5, -2.45), height=1.5)
        man = tag(G.stickman("stand", **kw), "stickman")

        with self.narrate(L[0], caption=True) as n:
            self.play(FadeOut(rim), half.animate.shift(LEFT * 0.35), ReplacementTransform(labels[0], half_label), run_time=1.0)
            self.play(quarter.animate.shift(G.pt(0.15, -0.15)), ReplacementTransform(labels[1], quarter_label), run_time=1.0)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(FadeIn(man), run_time=0.6)
            self.play(Transform(man, G.stickman("point", **kw)), Indicate(half_label, color=G.YEL), run_time=1.0)
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(Write(most), run_time=1.2)
            self.play(Indicate(half, scale_factor=1.05, color=G.GREEN), run_time=1.0)
        G.finish(self, SID)
