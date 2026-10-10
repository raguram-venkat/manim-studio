"""Base scene, element tagging, narration and text helpers."""

from __future__ import annotations

from contextlib import contextmanager

from manim import DOWN, UP, FadeIn, FadeOut, ReplacementTransform, Scene, Text, VMobject, config

from .theme import THEME, apply_theme

# Every tagged mobject, so the checker can tell when any part of it is on screen.
TAGGED: list = []
# Every narration line spoken, with start/end times (read by the checker for captions + timing).
NARRATION_LOG: list[dict] = []

# Keep content inside a safe area so nothing touches the frame edge.
SAFE_W = config.frame_width - 1.0
SAFE_H = config.frame_height - 0.8


def tag(mob, element_id: str):
    """Mark a mobject as the storyboard element `element_id`.

    `studio check` verifies every element id listed in the storyboard was
    tagged somewhere in the scene, so the scene can't silently drop content.
    For `transition_in: seamless`, it also compares where handoff elements end
    in the previous scene with where they start in this one.
    """
    mob.studio_id = element_id
    TAGGED.append(mob)
    return mob


def fit(mob, max_width: float | None = None, max_height: float | None = None):
    """Scale `mob` down (never up) to fit inside the given box (defaults: safe area)."""
    max_width = SAFE_W if max_width is None else max_width
    max_height = SAFE_H if max_height is None else max_height
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    if mob.height > max_height:
        mob.scale_to_fit_height(max_height)
    return mob


def title_text(text: str, **kw) -> Text:
    t = Text(text, font=THEME["font"], font_size=kw.pop("font_size", THEME["title_size"]),
             color=kw.pop("color", THEME["fg"]), weight=kw.pop("weight", "BOLD"), **kw)
    return fit(t)


def caption_text(text: str, **kw) -> Text:
    t = Text(text, font=THEME["font"], font_size=kw.pop("font_size", THEME["caption_size"]),
             color=kw.pop("color", THEME["muted"]), **kw)
    return fit(t, max_height=1.0)


class Narration:
    """Handle yielded by StudioScene.narrate(); `duration` is the spoken length in seconds."""

    def __init__(self, text: str, duration: float, start: float):
        self.text, self.duration, self.start = text, duration, start


class StudioScene(Scene):
    """Scene with the project theme, a managed caption band and synced narration.

    self.say("caption")                      show/replace the bottom caption
    with self.narrate("Spoken line") as n:   play the line's audio and fit animations to it
        self.play(..., run_time=n.duration)  (if animations finish early, the scene waits
                                              for the speech; if they run long, speech ends first)
    Keep main content above y = -2.6 so it never collides with the caption band.
    """

    caption_y = -config.frame_height / 2 + 0.55

    def setup(self):
        super().setup()
        apply_theme(self)
        self._caption: VMobject | None = None

    def say(self, text: str, run_time: float = 0.6):
        new = caption_text(text).move_to([0, self.caption_y, 0])
        tag(new, "caption")
        if self._caption is None:
            self.play(FadeIn(new, shift=0.2 * UP), run_time=run_time)
        else:
            self.play(ReplacementTransform(self._caption, new), run_time=run_time)
        self._caption = new
        return new

    def clear_caption(self, run_time: float = 0.4):
        if self._caption is not None:
            self.play(FadeOut(self._caption, shift=0.2 * DOWN), run_time=run_time)
            self._caption = None

    @contextmanager
    def narrate(self, text: str, caption: bool = False):
        """Speak `text` (engine from storyboard format.voice) while the block's animations play."""
        from studio.voice import get_clip

        clip = get_clip(text)
        start = float(self.renderer.time)
        if clip.path:
            self.add_sound(clip.path)
        if caption:
            self.say(clip.text, run_time=0.3)
        handle = Narration(clip.text, clip.duration, start)
        yield handle
        elapsed = float(self.renderer.time) - start
        if clip.duration - elapsed > 0.05:
            self.wait(clip.duration - elapsed)
        NARRATION_LOG.append({"text": clip.text, "start": round(start, 3),
                              "end": round(start + clip.duration, 3), "audio": clip.path})
