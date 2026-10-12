import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s17_pie_quarters"
L = G.lines(SID)


class S17PieQuarters(StudioScene):
    def construct(self):
        title = G.pie_title()
        parts, friends = G.pie_group(False)
        parts["walk1"].set_fill(G.GREEN); parts["walk2"].set_fill(G.GREEN)
        tag(VGroup(*parts.values()), "pie")
        tag(VGroup(parts["walk1"], parts["walk2"]), "walk_part")
        walk_label = tag(G.walk_label(), "walk_label")
        self.add(title, *parts.values(), G.pie_rim(), *friends.values(), walk_label)  # s16's last picture
        bus = tag(parts["bus"], "bus_part")
        car = tag(parts["car"], "car_part")
        bus_label = tag(G.bus_label(), "bus_label")
        car_label = tag(G.car_label(), "car_label")

        with self.narrate(L[0], caption=True) as n:
            self.play(bus.animate.set_fill(G.YEL), run_time=0.8)
            self.play(FadeIn(bus_label, shift=LEFT * 0.3), run_time=0.8)
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(car.animate.set_fill(G.PINK), run_time=0.8)
            self.play(FadeIn(car_label, shift=LEFT * 0.3), run_time=0.8)
        G.finish(self, SID)
