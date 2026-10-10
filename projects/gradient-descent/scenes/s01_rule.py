from manim import *
from studio.lib import *


class S01Rule(StudioScene):
    def construct(self):
        title = tag(title_text("Gradient Descent"), "title").to_edge(UP, buff=0.8)
        self.play(Write(title), run_time=1.5)

        rule = tag(MathTex(r"w \leftarrow w - \eta \, \frac{dL}{dw}", font_size=72, color=THEME["fg"]), "rule")
        with self.narrate("Gradient descent repeats one rule: step against the slope."):
            self.play(Write(rule), run_time=2)

        gloss = tag(Text("step against the slope", font=THEME["font"], font_size=THEME["body_size"],
                         color=THEME["accent"]), "gloss")
        gloss.next_to(rule, DOWN, buff=0.6)
        self.play(FadeIn(gloss, shift=UP * 0.2), run_time=1)
        self.wait(2.5)
