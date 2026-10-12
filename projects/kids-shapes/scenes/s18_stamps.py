import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as K

L = K.lines("s18_stamps")

XS = [-5.8, -3.3, -0.9, 1.3, 3.5]
TOP_Y, PRINT_Y = 1.1, -1.25


class S18Stamps(StudioScene):
    def construct(self):
        solids = VGroup(K.cube(1.1, K.CYAN), K.cuboid(1.6, 0.9, K.ORG), K.cylinder(0.6, 1.3, K.GRN),
                        K.cone(0.7, 1.6, K.ORG, stripes=False), K.sphere(0.75, K.PINK))
        solids[3].rotate(PI)  # cone flat face down, ready to stamp
        for m, x in zip(solids, XS):
            m.move_to(K.pt(x, TOP_Y))
        tag(solids, "solids_row")
        prints = VGroup(K.stamp_print("square", K.CYAN, 0.55), K.stamp_print("rectangle", K.ORG, 0.55),
                        K.stamp_print("circle", K.GRN, 0.55), K.stamp_print("circle", K.ORG, 0.55),
                        K.txt("nothing!", 34, K.PINK, bold=True))
        for m, x in zip(prints, XS):
            m.move_to(K.pt(x, PRINT_Y))
        tag(prints, "stamps_row")
        names = VGroup(*[K.txt(t, 30, K.FG).move_to(K.pt(x, -2.15))
                         for t, x in zip(["squares", "rectangles", "circles", "a circle"], XS)])
        man = tag(K.Stickman("stand", scale=0.75), "stickman")
        man.shift(K.pt(5.9, -2.35) - man.feet())

        def stamp(i):
            m = solids[i]
            return Succession(m.animate(run_time=0.35).shift(DOWN * 0.7), m.animate(run_time=0.35).shift(UP * 0.7))

        self.play(LaggedStart(*[FadeIn(m, shift=DOWN * 0.3) for m in solids], lag_ratio=0.15), FadeIn(man),
                  run_time=1.0)
        with self.narrate(L[0], caption=True):
            self.play(Indicate(solids, scale_factor=1.05, color=None), run_time=0.8)
        self.wait(0.5)
        with self.narrate(L[1], caption=True):
            for i in (0, 1):
                self.play(stamp(i))
                self.play(GrowFromCenter(prints[i]), FadeIn(names[i]), run_time=0.5)
        self.wait(0.5)
        with self.narrate(L[2], caption=True):
            for i in (2, 3):
                self.play(stamp(i))
                self.play(GrowFromCenter(prints[i]), FadeIn(names[i]), run_time=0.5)
        self.wait(0.5)
        with self.narrate(L[3], caption=True):
            self.play(man.pose("puzzled"), run_time=0.5)
            q = K.question_mark(man)
            self.play(FadeIn(q, scale=1.5), stamp(4))
            self.play(FadeIn(prints[4], scale=1.3), run_time=0.5)
        self.wait(1.0)
