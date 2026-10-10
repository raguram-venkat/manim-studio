"""Render one scene in a child process and record what happened.

Usage (normally called by `studio check` / `studio render` / `studio preview`):
    python -m studio.runner SCENE_FILE CLASS QUALITY MEDIA_DIR REPORT_JSON

Optional env: STUDIO_ANIM_RANGE="3,6" renders only animations 3..6 (for previews).

After every play()/wait() it snapshots the scene and records:
  - a numbered timeline of animations with start/end seconds
  - which storyboard element ids (via studio.lib.tag) were on screen
  - where tagged elements sit at the start and end (for seamless handoffs)
  - text past the frame edge, text overlapping text, text crossed by lines,
    objects mostly off-screen
  - narration lines spoken via StudioScene.narrate()
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import traceback
from pathlib import Path

import numpy as np
from manim import (MarkupText, MathTex, Paragraph, Scene, SingleStringMathTex, Tex, Text, config,
                   tempconfig)

TEXT_TYPES = (Text, MarkupText, Paragraph, MathTex, Tex, SingleStringMathTex)
QUALITY = {"l": "low_quality", "m": "medium_quality", "h": "high_quality", "k": "fourk_quality"}
EDGE_TOL = 0.05          # scene units of slack before we call something "off frame"
OVERLAP_MIN_AREA = 0.02  # ignore hairline touches


def _visible(m) -> bool:
    for sm in m.family_members_with_points():
        try:
            if sm.get_fill_opacity() > 0.05 or (sm.get_stroke_width() > 0 and sm.get_stroke_opacity() > 0.05):
                return True
        except Exception:
            return True
    return False


def _bbox(m):
    dl, ur = m.get_corner([-1, -1, 0]), m.get_corner([1, 1, 0])
    return float(dl[0]), float(dl[1]), float(ur[0]), float(ur[1])


def _curve_samples(m, per_curve: int = 12):
    """Points along every cubic Bezier segment of a VMobject (not just its control points)."""
    pts = getattr(m, "points", None)
    if pts is None or len(pts) < 4:
        return np.zeros((0, 3))
    n = len(pts) // 4
    seg = pts[: n * 4].reshape(n, 4, 3)
    t = np.linspace(0, 1, per_curve)[:, None]
    a, b, c, d = seg[:, 0], seg[:, 1], seg[:, 2], seg[:, 3]
    out = ((1 - t) ** 3)[None] * a[:, None] + (3 * (1 - t) ** 2 * t)[None] * b[:, None] \
        + (3 * (1 - t) * t ** 2)[None] * c[:, None] + (t ** 3)[None] * d[:, None]
    return out.reshape(-1, 3)


def _label(m) -> str:
    sid = getattr(m, "studio_id", None)
    if sid:
        return sid
    if isinstance(m, (Text, MarkupText)):
        txt = getattr(m, "original_text", None) or getattr(m, "text", "")
        return f'{type(m).__name__}("{str(txt)[:30]}")'
    if isinstance(m, (MathTex, Tex, SingleStringMathTex)):
        return f'{type(m).__name__}("{getattr(m, "tex_string", "")[:30]}")'
    return type(m).__name__


def _tagged():
    try:
        from studio.lib.core import TAGGED
        return TAGGED
    except Exception:
        return []


class Recorder:
    def __init__(self):
        self.seen_ids: set[str] = set()
        self.issues: dict[str, dict] = {}
        self.timeline: list[dict] = []
        self.boxes_start: dict[str, list[float]] | None = None
        self.boxes_end: dict[str, list[float]] = {}

    def _issue(self, kind: str, msg: str, t: float):
        key = f"{kind}:{msg}"
        if key not in self.issues:
            self.issues[key] = {"kind": kind, "message": msg, "first_at": round(t, 2)}

    def element_boxes(self, scene: Scene) -> dict[str, list[float]]:
        on_screen = {id(m) for top in scene.mobjects for m in top.get_family()}
        boxes = {}
        for mob in _tagged():  # later tags win, so the newest on-screen version of an id is used
            if not any(id(m) in on_screen for m in mob.get_family()):
                continue
            if not mob.family_members_with_points() or not _visible(mob):
                continue
            boxes[mob.studio_id] = [round(v, 3) for v in _bbox(mob)]
        return boxes

    def before(self, scene: Scene):
        if self.boxes_start is None:
            self.boxes_start = self.element_boxes(scene)

    def snapshot(self, scene: Scene, kind: str, start: float):
        t = float(scene.renderer.time)
        self.timeline.append({"n": len(self.timeline), "kind": kind, "start": round(start, 2), "end": round(t, 2)})
        hw, hh = config.frame_width / 2, config.frame_height / 2
        on_screen = {id(m) for top in scene.mobjects for m in top.get_family()}
        for mob in _tagged():
            if mob.studio_id not in self.seen_ids and any(id(m) in on_screen for m in mob.get_family()):
                self.seen_ids.add(mob.studio_id)
        self.boxes_end = self.element_boxes(scene)

        texts = []
        for top in scene.mobjects:
            if not _visible(top) or not top.has_points() and not top.submobjects:
                continue
            x0, y0, x1, y1 = _bbox(top)
            w, h = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
            ix = max(0.0, min(x1, hw) - max(x0, -hw))
            iy = max(0.0, min(y1, hh) - max(y0, -hh))
            if (ix * iy) / (w * h) < 0.5:
                self._issue("off_frame", f"{_label(top)} is mostly outside the frame", t)
            stack = [top]  # collect top-most text units (a Text inside another Text is part of it)
            while stack:
                m = stack.pop()
                if isinstance(m, TEXT_TYPES):
                    if _visible(m):
                        texts.append(m)
                    continue
                stack.extend(m.submobjects)

        owner = {}
        for top in scene.mobjects:
            for m in top.get_family():
                owner[id(m)] = id(top)
        text_parts = {id(fm) for top in scene.mobjects for m in top.get_family()
                      if isinstance(m, TEXT_TYPES) for fm in m.get_family()}
        strokes = []
        for top in scene.mobjects:
            for m in top.family_members_with_points():
                if id(m) in text_parts:
                    continue
                try:
                    if m.get_stroke_width() <= 0 or m.get_stroke_opacity() < 0.05:
                        continue
                except Exception:
                    continue
                strokes.append((owner[id(top)], m, _curve_samples(m)))
        for txt in texts:
            x0, y0, x1, y1 = _bbox(txt)
            pad = 0.04
            for own, shape, pts in strokes:
                if own == owner.get(id(txt)) or len(pts) == 0:
                    continue
                inside = (pts[:, 0] > x0 + pad) & (pts[:, 0] < x1 - pad) & (pts[:, 1] > y0 + pad) & (pts[:, 1] < y1 - pad)
                if inside.any():
                    self._issue("text_crossed", f"{_label(txt)} is crossed by {_label(shape)}", t)
                    break
        for m in texts:
            x0, y0, x1, y1 = _bbox(m)
            if x0 < -hw - EDGE_TOL or x1 > hw + EDGE_TOL or y0 < -hh - EDGE_TOL or y1 > hh + EDGE_TOL:
                self._issue("text_cut_off", f"{_label(m)} runs past the frame edge", t)
        for i in range(len(texts)):
            a = _bbox(texts[i])
            for j in range(i + 1, len(texts)):
                b = _bbox(texts[j])
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > 0 and oy > 0 and ox * oy > OVERLAP_MIN_AREA:
                    self._issue("text_overlap", f"{_label(texts[i])} overlaps {_label(texts[j])}", t)


def _install(rec: Recorder):
    """Hook Scene.play. Manim implements wait() as play(Wait()), so one hook sees every
    animation exactly once and our numbering matches manim's own animation counter
    (which `studio preview --anims` uses)."""
    from manim import Wait

    orig_play = Scene.play

    def play(self, *args, **kwargs):
        rec.before(self)
        start = float(self.renderer.time)
        out = orig_play(self, *args, **kwargs)
        kind = "wait" if args and all(isinstance(a, Wait) for a in args) else "play"
        rec.snapshot(self, kind, start)
        return out

    Scene.play = play


def run(scene_file: str, class_name: str, quality: str, media_dir: str, report_path: str) -> int:
    scene_path = Path(scene_file).resolve()
    report: dict = {"scene_file": str(scene_path), "class": class_name, "quality": quality, "ok": False}
    rec = Recorder()
    _install(rec)
    cfg = {"quality": QUALITY[quality], "media_dir": media_dir, "disable_caching": True,
           "verbosity": "WARNING", "progress_bar": "none", "output_file": class_name}
    anim_range = os.environ.get("STUDIO_ANIM_RANGE")
    if anim_range:
        a, b = (int(x) for x in anim_range.split(","))
        cfg.update(from_animation_number=a, upto_animation_number=b)
        report["anim_range"] = [a, b]
    try:
        spec = importlib.util.spec_from_file_location(scene_path.stem, scene_path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[scene_path.stem] = mod
        spec.loader.exec_module(mod)
        cls = getattr(mod, class_name)
        with tempconfig(cfg):
            scene = cls()
            scene.render()
            report["duration"] = round(float(scene.renderer.time), 2)
            report["movie"] = str(scene.renderer.file_writer.movie_file_path)
        report["ok"] = True
    except Exception as e:  # report, don't crash: the agent needs a readable error
        tb = traceback.extract_tb(e.__traceback__)
        own = [f"{Path(f.filename).name}:{f.lineno}: {f.line}" for f in tb if Path(f.filename).resolve() == scene_path]
        report["error"] = f"{type(e).__name__}: {e}"
        report["error_in_scene_file"] = own[-5:]
        report["traceback_tail"] = traceback.format_exception(e)[-3:]
    try:
        from studio.lib.core import NARRATION_LOG
        report["narration"] = NARRATION_LOG
    except Exception:
        report["narration"] = []
    report["seen_element_ids"] = sorted(rec.seen_ids)
    report["layout_issues"] = list(rec.issues.values())
    report["timeline"] = rec.timeline
    report["element_boxes_start"] = rec.boxes_start or {}
    report["element_boxes_end"] = rec.boxes_end
    Path(report_path).write_text(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    if len(sys.argv) != 6:
        print(__doc__)
        sys.exit(2)
    sys.exit(run(*sys.argv[1:]))
