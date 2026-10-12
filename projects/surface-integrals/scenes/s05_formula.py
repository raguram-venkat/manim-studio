import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s05_formula")


class S05Formula(StudioScene):
    def construct(self):
        z = G.zoom_state()
        e = G.edges_state()
        ds = G.ds_formula()
        self.add(*z.values(), *e.values(), ds)  # seamless: identical to the last frame of s04
        sf = G.surface_formula()
        braces = {}
        for key, part, text, color in (("brace_f", sf[3], "value of f", G.FG),
                                       ("brace_area", VGroup(sf[4], sf[5]), "patch area", G.ORANGE),
                                       ("brace_sum", sf[2], "add up over D", G.BLUE)):
            b = Brace(part, DOWN, color=color, buff=0.15)
            braces[key] = tag(VGroup(b, G.M(r"\text{" + text + "}", size=30, color=color).next_to(b, DOWN, buff=0.1)), key)
        with self.narrate(L[0]) as n:
            low = [z[k] for k in ("big_cell", "du_label", "dv_label", "big_patch", "zoom_arrow")] + list(e.values())
            dim = [leaf.animate.set_opacity(0.25) if leaf.get_fill_opacity() > 0 else leaf.animate.set_stroke(opacity=0.25)
                   for m in list(z.values()) + list(e.values()) for leaf in m.family_members_with_points()]
            self.play(*dim, ds.animate.move_to(sf.get_center()), run_time=1.5)
            self.play(ReplacementTransform(ds[2], sf[4]), ReplacementTransform(ds[3], sf[5]),
                      FadeOut(ds[0]), FadeOut(ds[1]), run_time=1.5)
            self.play(Write(sf[0]), Write(sf[1]), Write(sf[2]), Write(sf[3]), *[FadeOut(m) for m in low],
                      run_time=min(4, n.duration - 3))
        with self.narrate(L[1]) as n:
            for key in ("brace_f", "brace_area", "brace_sum"):
                self.play(FadeIn(braces[key], shift=UP * 0.1), run_time=0.8)
                self.wait(0.6)
        self.wait(1)
