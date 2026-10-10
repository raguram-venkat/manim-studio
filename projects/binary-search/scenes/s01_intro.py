from manim import *
from studio.lib import *


class S01Intro(StudioScene):
    def construct(self):
        title = tag(title_text("Binary Search"), "title")
        question = tag(Text("Find 72 in a sorted array of 11 numbers", font=THEME["font"],
                            font_size=THEME["body_size"], color=THEME["fg"]), "question")
        fit(question)

        with self.narrate("Binary search finds a value in a sorted array without checking every number.") as n:
            self.play(Write(title), run_time=1.5)
            self.play(title.animate.shift(UP * 1.2), FadeIn(question, shift=UP * 0.3), run_time=1.5)
        self.wait(1.5)
