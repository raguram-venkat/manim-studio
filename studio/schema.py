"""Storyboard + review contracts: load and validate the YAML files in projects/<slug>/.

storyboard.yaml  the human-reviewable contract between script and scenes
review.yaml      your change requests after watching a render (optional)

Validation is deliberately strict and boring so weak models get precise,
actionable errors instead of vague failures.
"""

from __future__ import annotations

import hashlib
import json
import keyword
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

STATUSES = ("draft", "approved")
QUALITIES = ("l", "m", "h", "k")  # manim -ql / -qm / -qh / -qk
TRANSITIONS = ("cut", "fade", "seamless")
VOICE_ENGINES = ("none", "espeak", "kokoro")
NOTE_STATUSES = ("open", "done", "accepted", "wontfix")
NOTE_TYPES = ("timing", "visual", "text", "narration", "layout", "other")
NOTE_PRIORITIES = ("must", "nice")
BOX_KINDS = ("rect", "arrow")
ELEMENT_KINDS = (
    "text",      # Text / caption / title
    "math",      # MathTex (needs LaTeX)
    "array",     # studio.lib.ArrayRow
    "pointer",   # studio.lib.Pointer
    "code",      # studio.lib.CodeBlock
    "graph",     # manim Graph / nodes + edges
    "axes",      # Axes / NumberPlane and plotted curves
    "shape",     # any geometric mobject
    "group",     # VGroup of other things
    "other",
)
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


@dataclass
class Element:
    id: str
    kind: str
    content: object = None
    notes: str = ""


@dataclass
class SceneSpec:
    id: str
    cls: str
    goal: str
    duration: float
    narration: list[str]
    beats: list[str]
    elements: list[Element]
    constraints: list[str] = field(default_factory=list)
    transition_in: str = "cut"
    handoff: list[str] = field(default_factory=list)
    raw: dict = field(default_factory=dict)

    @property
    def file_name(self) -> str:
        return f"{self.id}.py"

    @property
    def narration_text(self) -> str:
        return " ".join(self.narration)


@dataclass
class Voice:
    engine: str = "kokoro"
    voice: str = "af_heart"
    speed: float = 1.0


@dataclass
class Storyboard:
    project: str
    title: str
    status: str
    quality_final: str
    latex: bool
    background: str
    fade_seconds: float
    voice: Voice
    scenes: list[SceneSpec]
    path: Path
    raw_format: dict = field(default_factory=dict)

    @property
    def root(self) -> Path:
        return self.path.parent

    def scene(self, scene_id: str) -> SceneSpec:
        for s in self.scenes:
            if s.id == scene_id:
                return s
        raise KeyError(f"no scene with id '{scene_id}' in {self.path} (ids: {', '.join(s.id for s in self.scenes)})")

    def previous(self, scene_id: str) -> SceneSpec | None:
        ids = [s.id for s in self.scenes]
        i = ids.index(scene_id)
        return self.scenes[i - 1] if i > 0 else None

    def spec_hash(self, scene: SceneSpec) -> str:
        """Changes when this scene's storyboard entry or the shared format changes."""
        blob = json.dumps({"scene": scene.raw, "format": self.raw_format}, sort_keys=True, default=str)
        return hashlib.sha1(blob.encode()).hexdigest()[:12]


class StoryboardError(Exception):
    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("\n".join(errors))


def _req(d: dict, key: str, where: str, errors: list[str], typ=None):
    if key not in d or d[key] in (None, ""):
        errors.append(f"{where}: missing required key '{key}'")
        return None
    val = d[key]
    if typ is not None and not isinstance(val, typ):
        name = getattr(typ, "__name__", None) or "/".join(t.__name__ for t in typ)
        errors.append(f"{where}.{key}: expected {name}, got {type(val).__name__}")
        return None
    return val


def load_storyboard(path: str | Path) -> Storyboard:
    path = Path(path)
    if path.is_dir():
        path = path / "storyboard.yaml"
    if not path.exists():
        raise StoryboardError([f"{path} does not exist"])
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise StoryboardError([f"{path}: YAML syntax error: {e}"])
    if not isinstance(raw, dict):
        raise StoryboardError([f"{path}: top level must be a mapping"])

    errors: list[str] = []
    project = _req(raw, "project", "storyboard", errors, str)
    if project and not SLUG_RE.match(project):
        errors.append("storyboard.project: use lowercase letters, digits and dashes (it must match the folder name)")
    if project and project != path.parent.name:
        errors.append(f"storyboard.project '{project}' must equal the folder name '{path.parent.name}'")
    title = _req(raw, "title", "storyboard", errors, str)
    status = raw.get("status", "draft")
    if status not in STATUSES:
        errors.append(f"storyboard.status: must be one of {STATUSES}")

    fmt = raw.get("format") or {}
    if not isinstance(fmt, dict):
        errors.append("storyboard.format: must be a mapping")
        fmt = {}
    quality_final = str(fmt.get("quality_final", "h"))
    if quality_final not in QUALITIES:
        errors.append(f"format.quality_final: must be one of {QUALITIES}")
    latex = bool(fmt.get("latex", False))
    background = str(fmt.get("background", "#0f1117"))
    fade_seconds = fmt.get("fade_seconds", 0.5)
    if not isinstance(fade_seconds, (int, float)) or not (0.1 <= fade_seconds <= 2):
        errors.append("format.fade_seconds: number between 0.1 and 2")
        fade_seconds = 0.5
    v = fmt.get("voice") or {}
    if not isinstance(v, dict):
        errors.append("format.voice: must be a mapping like {engine: kokoro, voice: af_heart, speed: 1.0}")
        v = {}
    voice = Voice(str(v.get("engine", "kokoro")), str(v.get("voice", "af_heart")), float(v.get("speed", 1.0)))
    if voice.engine not in VOICE_ENGINES:
        errors.append(f"format.voice.engine: must be one of {VOICE_ENGINES}")
    if not (0.5 <= voice.speed <= 2.0):
        errors.append("format.voice.speed: between 0.5 and 2.0")

    scenes_raw = _req(raw, "scenes", "storyboard", errors, list) or []
    scenes: list[SceneSpec] = []
    seen_ids: set[str] = set()
    seen_cls: set[str] = set()
    prev_elements: set[str] | None = None
    for i, s in enumerate(scenes_raw):
        where = f"scenes[{i}]"
        if not isinstance(s, dict):
            errors.append(f"{where}: must be a mapping")
            prev_elements = None
            continue
        sid = _req(s, "id", where, errors, str)
        if sid:
            where = f"scene '{sid}'"
            if not ID_RE.match(sid):
                errors.append(f"{where}.id: use snake_case starting with a letter, e.g. s01_intro")
            if sid in seen_ids:
                errors.append(f"{where}.id: duplicate scene id")
            seen_ids.add(sid)
        cls = _req(s, "class", where, errors, str)
        if cls:
            if not cls.isidentifier() or keyword.iskeyword(cls) or not cls[0].isupper():
                errors.append(f"{where}.class: must be a CamelCase Python class name")
            if cls in seen_cls:
                errors.append(f"{where}.class: duplicate class name")
            seen_cls.add(cls)
        goal = _req(s, "goal", where, errors, str)
        duration = _req(s, "duration", where, errors, (int, float))
        if isinstance(duration, (int, float)) and not (2 <= duration <= 90):
            errors.append(f"{where}.duration: keep scenes between 2 and 90 seconds (split longer ideas into more scenes)")

        narr = s.get("narration", []) or []
        if isinstance(narr, str):
            narr = [narr]
        if not isinstance(narr, list) or not all(isinstance(x, str) for x in narr):
            errors.append(f"{where}.narration: a string, or a list of strings (one per spoken line)")
            narr = []
        narr = [" ".join(x.split()) for x in narr if x.strip()]

        beats = _req(s, "beats", where, errors, list) or []
        if "beats" in s and isinstance(s.get("beats"), list) and not beats:
            errors.append(f"{where}.beats: list at least one beat (what happens, with rough timing)")
        if beats and not all(isinstance(b, str) and b.strip() for b in beats):
            errors.append(f"{where}.beats: every beat must be a non-empty string")
        constraints = s.get("constraints", []) or []
        if not isinstance(constraints, list):
            errors.append(f"{where}.constraints: must be a list of strings")
            constraints = []

        elements: list[Element] = []
        el_ids: set[str] = set()
        for j, e in enumerate(_req(s, "elements", where, errors, list) or []):
            ew = f"{where}.elements[{j}]"
            if not isinstance(e, dict):
                errors.append(f"{ew}: must be a mapping")
                continue
            eid = _req(e, "id", ew, errors, str)
            kind = _req(e, "kind", ew, errors, str)
            if eid:
                if not ID_RE.match(eid):
                    errors.append(f"{ew}.id: use snake_case, e.g. arr or low_ptr")
                if eid in el_ids:
                    errors.append(f"{ew}.id: duplicate element id '{eid}' in this scene")
                el_ids.add(eid)
            if kind and kind not in ELEMENT_KINDS:
                errors.append(f"{ew}.kind: '{kind}' not in {ELEMENT_KINDS}")
            if kind == "math" and not latex:
                errors.append(f"{ew}: kind 'math' needs format.latex: true (and a LaTeX install)")
            if eid and kind:
                elements.append(Element(eid, kind, e.get("content"), str(e.get("notes", ""))))

        transition = s.get("transition_in", "cut")
        if transition not in TRANSITIONS:
            errors.append(f"{where}.transition_in: one of {TRANSITIONS}")
        handoff = s.get("handoff", []) or []
        if not isinstance(handoff, list) or not all(isinstance(h, str) for h in handoff):
            errors.append(f"{where}.handoff: list of element ids")
            handoff = []
        if transition == "seamless":
            if i == 0:
                errors.append(f"{where}: the first scene can't be 'seamless' (nothing before it)")
            if not handoff:
                errors.append(f"{where}.handoff: 'seamless' needs the element ids that carry over from the previous scene")
            for h in handoff:
                if h not in el_ids:
                    errors.append(f"{where}.handoff: '{h}' is not one of this scene's elements")
                elif prev_elements is not None and h not in prev_elements:
                    errors.append(f"{where}.handoff: '{h}' is not an element of the previous scene")
        elif handoff:
            errors.append(f"{where}.handoff: only used with transition_in: seamless")

        if sid and cls and goal and isinstance(duration, (int, float)):
            scenes.append(SceneSpec(sid, cls, goal, float(duration), narr, list(beats), elements,
                                    list(constraints), transition, list(handoff), raw=s))
        prev_elements = el_ids

    if not scenes_raw:
        errors.append("storyboard.scenes: needs at least one scene")
    if errors:
        raise StoryboardError(errors)
    return Storyboard(project, title, status, quality_final, latex, background, float(fade_seconds), voice,
                      scenes, path, raw_format=fmt)


# ---------------------------------------------------------------- review notes

@dataclass
class Note:
    index: int
    scene: str
    note: str
    at: str = ""
    status: str = "open"
    reply: str = ""
    id: str = ""          # n_0001..., assigned by the review server on its first write
    anim: str = ""        # animation numbers the `at` range overlaps, e.g. "7-9"
    type: str = ""        # one of NOTE_TYPES
    priority: str = ""    # one of NOTE_PRIORITIES
    frame: str = ""       # snapshot, relative to the work review/ folder
    boxes: list = field(default_factory=list)  # [{kind: rect|arrow, x0, y0, x1, y1}] in 0..1 frame coordinates


def note_field_errors(n: dict, where: str) -> list[str]:
    """Errors in a note's optional fields (shared by load_review and the review server)."""
    errors = []
    for key in ("at", "anim", "id", "frame", "reply"):
        if n.get(key) not in (None, "") and not isinstance(n[key], (str, int, float)):
            errors.append(f"{where}.{key}: must be a string")
    if n.get("type") not in (None, "") and n["type"] not in NOTE_TYPES:
        errors.append(f"{where}.type: one of {NOTE_TYPES}")
    if n.get("priority") not in (None, "") and n["priority"] not in NOTE_PRIORITIES:
        errors.append(f"{where}.priority: one of {NOTE_PRIORITIES}")
    if n.get("status", "open") not in NOTE_STATUSES:
        errors.append(f"{where}.status: one of {NOTE_STATUSES}")
    boxes = n.get("boxes")
    if boxes not in (None, ""):
        ok = isinstance(boxes, list) and all(
            isinstance(b, dict) and b.get("kind") in BOX_KINDS
            and all(isinstance(b.get(c), (int, float)) and not isinstance(b.get(c), bool) for c in ("x0", "y0", "x1", "y1"))
            for b in boxes)
        if not ok:
            errors.append(f"{where}.boxes: list of {{kind: rect|arrow, x0, y0, x1, y1}} (numbers 0..1)")
    return errors


def load_review(project_dir: Path, sb: Storyboard | None = None) -> list[Note]:
    path = Path(project_dir) / "review.yaml"
    if not path.exists():
        return []
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise StoryboardError([f"{path}: YAML syntax error: {e}"])
    errors, notes = [], []
    signed = raw.get("signed_off") or []
    if not isinstance(signed, list) or not all(isinstance(x, str) for x in signed):
        errors.append("review.signed_off: list of scene ids")
    for i, n in enumerate(raw.get("notes") or []):
        where = f"review.notes[{i}]"
        if not isinstance(n, dict):
            errors.append(f"{where}: must be a mapping")
            continue
        scene = _req(n, "scene", where, errors, str)
        text = _req(n, "note", where, errors, str)
        status = n.get("status", "open")
        errors += note_field_errors(n, where)
        if sb and scene and scene not in {s.id for s in sb.scenes} and scene != "all":
            errors.append(f"{where}.scene: '{scene}' is not a scene id (or use 'all')")
        if scene and text:
            s = {k: str(n.get(k) or "") for k in ("at", "reply", "id", "anim", "type", "priority", "frame")}
            notes.append(Note(i, scene, text, s["at"], status, s["reply"], s["id"], s["anim"], s["type"],
                              s["priority"], s["frame"], list(n.get("boxes") or [])))
    if errors:
        raise StoryboardError(errors)
    return notes
