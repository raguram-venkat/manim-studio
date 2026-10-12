import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s01_hello")


class S01Hello(StudioScene):
    def construct(self):
        man = tag(G.stickman("wave", at=(0, -0.9), s=1.25), "stickman")
        pen = tag(G.pencil(3.4).move_to(G.pt(-4.8, 2.3)), "pencil")
        rice = tag(G.rice_bag(1.5, 1.8).move_to(G.pt(-4.8, -0.45)), "rice_bag")
        bot = tag(G.bottle(2.3).move_to(G.pt(4.8, 1.85)), "bottle")
        cn = tag(G.coin(5, r=0.75).move_to(G.pt(4.8, -0.95)), "coin")
        q_len = G.txt("How long?", 32, G.YEL).next_to(pen, DOWN, buff=0.4)
        q_wt = G.txt("How heavy?", 32, G.PINK_).next_to(rice, DOWN, buff=0.3)
        q_cap = G.txt("How much water?", 32, G.CYAN).next_to(bot, DOWN, buff=0.3)
        q_mon = G.txt("How much money?", 32, G.GRN).next_to(cn, DOWN, buff=0.3)
        title = tag(G.txt("Let's Measure!", 64, G.YEL).move_to(G.pt(0, 3.2)), "title")

        self.play(FadeIn(man, shift=UP * 0.3), run_time=0.8)
        with self.narrate(L[0], caption=True) as n:
            G.wave(self, man, times=1)
        G.pause(self, 0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(Transform(man, G.repose(man, "point")), run_time=0.5)
            self.play(FadeIn(pen, scale=0.6), FadeIn(q_len), run_time=0.9)
            self.play(FadeIn(rice, scale=0.6), FadeIn(q_wt), run_time=0.9)
        G.pause(self, 0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(FadeIn(bot, scale=0.6), FadeIn(q_cap), run_time=0.9)
            self.play(FadeIn(cn, scale=0.6), FadeIn(q_mon), run_time=0.9)
        G.pause(self, 0.5)
        with self.narrate(L[3], caption=True) as n:
            self.play(Transform(man, G.repose(man, "cheer")), Write(title), run_time=1.0)
        G.pad_to(self, 12)
