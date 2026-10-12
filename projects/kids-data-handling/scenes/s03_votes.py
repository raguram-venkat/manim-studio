import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

SID = "s03_votes"
L = G.lines(SID)


class S03Votes(StudioScene):
    def construct(self):
        rng = np.random.default_rng(7)
        kinds = [f for f in G.FRUITS for _ in range(G.VOTES[f])]
        rng.shuffle(kinds)
        # scattered spots on a loose grid so pictures don't pile on top of each other
        spots = [(x, y) for y in (2.1, 1.0, -0.1, -1.2, -2.0) for x in (-6.0, -4.9, -3.8, -2.7, -1.6, -0.5)]
        idx = rng.permutation(len(spots))[:len(kinds)]
        pics = VGroup()
        for k, i in zip(kinds, idx):
            x, y = spots[i]
            p = G.fruit(k, 0.7).rotate(rng.uniform(-0.6, 0.6)).shift(G.pt(x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.2, 0.2)))
            pics.add(p)
        votes = tag(pics, "votes")

        names = VGroup()
        for f in G.FRUITS:
            row = VGroup(G.fruit(f, 0.6), G.txt(f.upper(), 40, G.FRUIT_COLOR[f], bold=True)).arrange(RIGHT, buff=0.3)
            names.add(row)
        names.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(G.pt(2.9, 1.75))
        tag(names, "fruit_names")
        messy = tag(G.txt("TOO MESSY!", 60, G.PINK, bold=True).move_to(G.pt(-3.0, 3.3)), "messy_label")
        kw = dict(feet=G.pt(5.8, -2.35), height=2.2)
        man = tag(G.stickman("stand", **kw), "stickman")
        self.add(man)

        with self.narrate(L[0], caption=True) as n:
            self.play(LaggedStart(*[FadeIn(p, shift=(p.get_center() - G.pt(7, 4)) * -0.25, scale=1.6) for p in pics],
                                  lag_ratio=0.12), run_time=min(3.0, n.duration - 0.4))
        self.wait(0.6)
        with self.narrate(L[1], caption=True) as n:
            self.play(LaggedStart(*[FadeIn(r, shift=LEFT * 0.3) for r in names], lag_ratio=0.45), run_time=min(2.4, n.duration - 0.4))
        self.wait(0.6)
        with self.narrate(L[2], caption=True) as n:
            self.play(Transform(man, G.stickman("puzzled", **kw)), FadeIn(messy, scale=1.4), run_time=0.8)
            qm = G.qmark(man, size=64)
            self.play(FadeIn(qm, scale=0.5), Wiggle(pics, scale_value=1.05), run_time=1.2)
        G.finish(self, SID)
