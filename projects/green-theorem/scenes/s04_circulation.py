import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from manim import *
from studio.lib import *
import common as G

L = G.lines("s04_circulation")
RADIUS = 1.3


class S04Circulation(StudioScene):
    def construct(self):
        field, curve, region, lc, ld = G.picture()
        self.add(region, field, curve, lc, ld)  # seamless: identical to the last frame of s03

        walker = tag(Dot(G.blob_pt(0), radius=0.13, color=G.FG).set_z_index(5), "walker")
        ts = np.linspace(0, TAU, 400)
        pts = np.array([G.blob_pt(t) for t in ts])
        tans = np.array([G.blob_tangent(t) for t in ts])

        for a in field:
            a.orig = [(m, m.get_stroke_width()) for m in a.get_family() if m.has_points()]

        def flash(mob):
            i = int(np.argmin(np.linalg.norm(pts - walker.get_center(), axis=1)))
            for a in mob:
                d = np.linalg.norm(a.mid - walker.get_center())
                w = max(0.0, 1 - d / RADIUS) * walker.get_fill_opacity()  # the walker fading out also fades the flashes
                target = G.GOOD if float(np.dot(a.unit, tans[i])) > 0 else G.BAD
                a.set_color(interpolate_color(ManimColor(G.MUTED), ManimColor(target), min(1.0, 1.6 * w)))
                for m, w0 in a.orig:
                    m.set_stroke(width=w0 * (1 + 1.5 * w), family=False)

        field.add_updater(flash)
        with self.narrate(L[0]):
            self.play(FadeIn(walker), run_time=0.5)
            self.play(MoveAlongPath(walker, curve.path), run_time=6, rate_func=linear)
        li = tag(MathTex(r"\oint_C P\,dx + Q\,dy", font_size=40, color=G.BLUE).move_to(G.pt(-3.4, 3.4)), "line_integral")
        cw = tag(G.txt("= circulation", 34, G.BLUE).next_to(li, RIGHT, buff=0.3), "circulation_word")
        with self.narrate(L[1]) as n:
            self.play(Write(li), run_time=min(2.5, n.duration))
        with self.narrate(L[2]) as n:
            self.play(FadeIn(cw, shift=RIGHT * 0.2), run_time=min(1.5, n.duration))
        self.play(FadeOut(walker), FadeOut(li), FadeOut(cw), run_time=1)
        field.remove_updater(flash)
