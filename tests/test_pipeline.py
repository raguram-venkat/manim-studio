"""Tests for the deterministic checks. Run: pytest -q

The render tests take a few seconds each (low quality). They prove the checker
catches each defect class, so you can tweak thresholds without silently
breaking it.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from studio.lint import lint_scene  # noqa: E402
from studio.schema import StoryboardError, load_storyboard  # noqa: E402


def write(tmp: Path, name: str, body: str) -> Path:
    p = tmp / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(body))
    return p


# ---------------------------------------------------------------- schema

def test_template_storyboard_is_valid(tmp_path):
    proj = tmp_path / "demo"
    proj.mkdir()
    (proj / "storyboard.yaml").write_text((REPO / "templates/storyboard.yaml").read_text().replace("PROJECT_SLUG", "demo"))
    sb = load_storyboard(proj)
    assert sb.status == "draft" and len(sb.scenes) == 1


def test_schema_reports_precise_errors(tmp_path):
    write(tmp_path, "demo/storyboard.yaml", """
        project: wrong-name
        title: t
        status: done
        scenes:
          - id: Bad-Id
            class: lower
            goal: g
            duration: 500
            beats: []
            elements:
              - {id: eq, kind: math}
              - {id: eq, kind: banana}
    """)
    with pytest.raises(StoryboardError) as e:
        load_storyboard(tmp_path / "demo")
    msg = "\n".join(e.value.errors)
    for needle in ["folder name", "status", "snake_case", "CamelCase", "between 2 and 90",
                   "beats", "format.latex", "duplicate element id", "banana"]:
        assert needle in msg, needle


# ---------------------------------------------------------------- lint

def test_lint_catches_old_api_and_typos(tmp_path):
    p = write(tmp_path, "s.py", """
        from manim import *
        from studio.lib import *
        class S(Scene):
            def construct(self):
                self.play(ShowCreation(Circle()))
                t = TextMobject("hi")
                c = Cirle()
                m = MathTex("x")
    """)
    errs = "\n".join(lint_scene(p, "S", latex_allowed=False))
    assert "ShowCreation" in errs and "Create" in errs
    assert "TextMobject" in errs
    assert "Cirle" in errs and "Circle" in errs
    assert "needs LaTeX" in errs


def test_lint_requires_class_and_imports(tmp_path):
    p = write(tmp_path, "s.py", "class Other: pass\n")
    errs = "\n".join(lint_scene(p, "S", latex_allowed=True))
    assert "from manim import *" in errs and "studio.lib" in errs and "'S'" in errs


def test_lint_accepts_good_scene():
    p = REPO / "projects/binary-search/scenes/s03_trace.py"
    assert lint_scene(p, "S03Trace", latex_allowed=False) == []


# ---------------------------------------------------------------- runner (renders)

def run_scene(tmp: Path, body: str, cls: str = "S") -> dict:
    scene = write(tmp, "scene.py", body)
    report = tmp / "report.json"
    subprocess.run([sys.executable, "-m", "studio.runner", str(scene), cls, "l", str(tmp / "media"), str(report)],
                   cwd=REPO, capture_output=True, text=True, timeout=300)
    return json.loads(report.read_text())


def kinds(report: dict) -> set[str]:
    return {i["kind"] for i in report["layout_issues"]}


def test_runner_clean_scene(tmp_path):
    r = run_scene(tmp_path, """
        from manim import *
        from studio.lib import *
        class S(StudioScene):
            def construct(self):
                t = tag(Text("hello"), "greeting")
                self.play(FadeIn(t)); self.wait(0.5)
    """)
    assert r["ok"] and r["layout_issues"] == [] and r["seen_element_ids"] == ["greeting"]
    assert 1.4 <= r["duration"] <= 1.6


def test_runner_detects_overlap_offframe_and_crossing(tmp_path):
    r = run_scene(tmp_path, """
        from manim import *
        from studio.lib import *
        class S(StudioScene):
            def construct(self):
                a = Text("first label"); b = Text("second label").shift(RIGHT * 0.5)
                far = Text("way out").shift(RIGHT * 9)
                line = Line(LEFT * 3 + DOWN * 2, RIGHT * 3 + DOWN * 2)
                c = Text("crossed").move_to(DOWN * 2)
                self.add(a, b, far, line, c)
                self.wait(0.2)
    """)
    assert r["ok"]
    assert {"text_overlap", "off_frame", "text_cut_off", "text_crossed"} <= kinds(r)


def test_runner_sees_parts_of_tagged_group(tmp_path):
    r = run_scene(tmp_path, """
        from manim import *
        from studio.lib import *
        class S(StudioScene):
            def construct(self):
                arr = tag(ArrayRow([1, 2, 3]), "arr")
                self.play(FadeIn(arr.cells[0]))
    """)
    assert "arr" in r["seen_element_ids"]


def test_runner_reports_error_location(tmp_path):
    r = run_scene(tmp_path, """
        from manim import *
        from studio.lib import *
        class S(StudioScene):
            def construct(self):
                self.play(FadeIn(Circle()))
                raise ValueError("boom")
    """)
    assert not r["ok"] and "boom" in r["error"]
    assert any("scene.py:7" in line for line in r["error_in_scene_file"])


# ---------------------------------------------------------------- transitions, narration, voice

def test_schema_transition_rules(tmp_path):
    write(tmp_path, "demo/storyboard.yaml", """
        project: demo
        title: t
        format: {voice: {engine: robot}}
        scenes:
          - id: s01
            class: S01
            goal: g
            duration: 5
            transition_in: seamless
            beats: [b]
            elements: [{id: a, kind: text}]
          - id: s02
            class: S02
            goal: g
            duration: 5
            transition_in: seamless
            handoff: [a, zz]
            beats: [b]
            elements: [{id: a, kind: text}]
          - id: s03
            class: S03
            goal: g
            duration: 5
            handoff: [a]
            beats: [b]
            elements: [{id: a, kind: text}]
    """)
    with pytest.raises(StoryboardError) as e:
        load_storyboard(tmp_path / "demo")
    msg = "\n".join(e.value.errors)
    for needle in ["voice.engine", "first scene can't be 'seamless'", "'zz' is not one of this scene's elements",
                   "only used with transition_in: seamless"]:
        assert needle in msg, needle


def test_narration_string_or_list(tmp_path):
    write(tmp_path, "demo/storyboard.yaml", """
        project: demo
        title: t
        scenes:
          - {id: s01, class: S01, goal: g, duration: 5, narration: "One line.", beats: [b], elements: []}
          - {id: s02, class: S02, goal: g, duration: 5, narration: ["A.", "  B  is   here. "], beats: [b], elements: []}
    """)
    sb = load_storyboard(tmp_path / "demo")
    assert sb.scenes[0].narration == ["One line."]
    assert sb.scenes[1].narration == ["A.", "B is here."]


def test_voice_none_estimates_and_espeak_makes_audio(tmp_path):
    from studio.voice import get_clip

    clip = get_clip("one two three four five six", {"engine": "none", "voice": "x", "speed": 1.0, "cache": tmp_path})
    assert clip.path is None and 2.0 < clip.duration < 3.0
    if shutil.which("espeak-ng"):
        c = get_clip("Hello there.", {"engine": "espeak", "voice": "x", "speed": 1.0, "cache": tmp_path})
        assert Path(c.path).exists() and 0.3 < c.duration < 3
        again = get_clip("Hello   there.", {"engine": "espeak", "voice": "x", "speed": 1.0, "cache": tmp_path})
        assert again.path == c.path  # cached by normalized text


def test_runner_timeline_and_narration(tmp_path):
    r = run_scene(tmp_path, """
        from manim import *
        from studio.lib import *
        class S(StudioScene):
            def construct(self):
                with self.narrate("one two three four five six seven eight") as n:
                    self.play(FadeIn(Circle()), run_time=0.5)
                self.wait(0.5)
    """)
    assert r["ok"]
    kinds = [e["kind"] for e in r["timeline"]]
    assert kinds == ["play", "wait", "wait"]          # narrate waits for the speech, then our wait; each counted once
    assert len(r["narration"]) == 1 and r["narration"][0]["end"] > 3
    assert r["duration"] >= r["narration"][0]["end"]


# ---------------------------------------------------------------- end to end through the CLI

E2E = "pytest-e2e"


@pytest.fixture
def e2e_project(tmp_path):
    """A two-scene project in tmp_path/projects, with work and out dirs elsewhere (exercises the folder settings)."""
    global DIRS
    DIRS = {"projects": tmp_path / "projects", "work": tmp_path / "work", "videos": tmp_path / "videos"}
    root = DIRS["projects"] / E2E
    (root / "scenes").mkdir(parents=True)
    (root / "storyboard.yaml").write_text(textwrap.dedent(f"""
        project: {E2E}
        title: e2e
        status: approved
        format: {{quality_final: l, voice: {{engine: none}}}}
        scenes:
          - id: s01
            class: S01
            goal: g
            duration: 3
            transition_in: fade
            narration: ["A dot appears on the left."]
            elements: [{{id: dot, kind: shape}}]
            beats: [appear]
          - id: s02
            class: S02
            goal: g
            duration: 3
            transition_in: seamless
            handoff: [dot]
            narration: ["Then it moves."]
            elements: [{{id: dot, kind: shape}}]
            beats: [move]
          - id: s03
            class: S03
            goal: g
            duration: 3
            transition_in: fade
            elements: [{{id: box, kind: shape}}]
            beats: [silent end]
    """))
    (root / "scenes" / "common.py").write_text("from manim import *\nfrom studio.lib import *\n"
                                               "def make_dot():\n    return tag(Dot(LEFT * 3, radius=0.3), 'dot')\n")
    head = "import sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).parent))\n" \
           "from manim import *\nfrom studio.lib import *\nfrom common import make_dot\n"
    (root / "scenes" / "s01.py").write_text(head + textwrap.dedent("""
        class S01(StudioScene):
            def construct(self):
                d = make_dot()
                with self.narrate("A dot appears on the left."):
                    self.play(FadeIn(d), run_time=0.8)
                self.wait(0.5)
    """))
    (root / "scenes" / "s02.py").write_text(head + textwrap.dedent("""
        class S02(StudioScene):
            def construct(self):
                d = make_dot()
                self.add(d)
                with self.narrate("Then it moves."):
                    self.play(d.animate.shift(RIGHT * 6), run_time=1)
                self.wait(1)
    """))
    (root / "scenes" / "s03.py").write_text(head + textwrap.dedent("""
        class S03(StudioScene):
            def construct(self):
                self.play(FadeIn(tag(Square(), 'box')), run_time=1)
                self.wait(2)
    """))
    yield root


DIRS: dict = {}


def studio(cmd, *args) -> subprocess.CompletedProcess:
    flags = ["--projects-dir", str(DIRS["projects"]), "--work-dir", str(DIRS["work"]), "--out-dir", str(DIRS["videos"])]
    env = dict(os.environ, STUDIO_CONFIG=str(DIRS["projects"] / "no-global-config.env"))
    return subprocess.run([sys.executable, "-m", "studio", cmd, *args, *flags], cwd=REPO, capture_output=True,
                          text=True, timeout=600, env=env)


def test_e2e_seamless_render_stitch(e2e_project):
    r = studio("check", E2E)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "seamless from s01" in r.stdout

    # break continuity: the dot starts somewhere else
    s02 = e2e_project / "scenes" / "s02.py"
    s02.write_text(s02.read_text().replace("self.add(d)", "d.shift(UP * 2)\n        self.add(d)"))
    r = studio("check", E2E, "--stale")
    assert r.returncode == 1 and "'dot' jumps across the cut" in r.stdout and "s01" not in r.stdout.split("FAIL")[0]
    s02.write_text(s02.read_text().replace("d.shift(UP * 2)\n        ", ""))

    # editing s01 must mark s02 stale too (its continuity depends on s01's last frame)
    assert studio("check", E2E, "--stale").returncode == 0
    s01 = e2e_project / "scenes" / "s01.py"
    s01.write_text(s01.read_text() + "\n# touched\n")
    st = studio("status", E2E).stdout
    assert st.count("CHANGED since last check") == 2, st
    assert studio("check", E2E, "--stale").returncode == 0

    assert studio("render", E2E).returncode == 0
    r = studio("stitch", E2E)
    assert r.returncode == 0, r.stdout + r.stderr
    out = DIRS["videos"] / f"{E2E}.mp4"

    # length: every final, minus one crossfade (s02 -> s03); s01 -> s02 is a seamless hard cut
    def seconds(path, entry="format=duration"):
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", entry, "-of", "csv=p=0", str(path)],
                                    capture_output=True, text=True).stdout.split()[0])
    finals = DIRS["work"] / E2E / "final"
    expected = sum(seconds(finals / f"s0{i}.mp4") for i in (1, 2, 3)) - 0.5
    assert abs(seconds(out) - expected) < 0.1, (seconds(out), expected)
    tl = json.loads((DIRS["videos"] / f"{E2E}.timeline.json").read_text())
    assert [t["scene"] for t in tl] == ["s01", "s02", "s03"] and [t["fade_in"] for t in tl] == [False, False, True]
    assert tl[0]["start"] == 0 and tl[0]["start"] < tl[1]["start"] < tl[2]["start"]
    assert abs(tl[1]["start"] - tl[0]["end"]) < 1e-3 and abs(tl[2]["start"] - (tl[1]["end"] - 0.5)) < 0.05

    # cached: a second stitch encodes nothing; any speed level writes the same bytes
    first = out.read_bytes()
    r = studio("stitch", E2E, "--speed", "max")
    assert "0 to encode" in r.stdout and out.read_bytes() == first, r.stdout
    shutil.rmtree(DIRS["work"] / E2E / "build" / "_stitch")
    r = studio("stitch", E2E, "--speed", "low")
    assert r.returncode == 0 and out.read_bytes() == first, r.stdout + r.stderr
    # a changed scene re-encodes only its own pieces: s03's body and the s02 -> s03 crossfade
    os.utime(finals / "s03.mp4")
    r = studio("stitch", E2E)
    assert "2 to encode" in r.stdout and out.read_bytes() == first, r.stdout
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(out)],
                           capture_output=True, text=True).stdout.split()
    assert "video" in probe and "audio" in probe
    srt = (DIRS["videos"] / f"{E2E}.srt").read_text()
    assert "A dot appears on the left." in srt and "Then it moves." in srt
    assert studio("review", E2E).returncode == 0 and (DIRS["work"] / E2E / "review" / "index.html").exists()
    # sources stay clean: everything generated went to the work and out dirs
    assert sorted(p.name for p in e2e_project.iterdir()) == ["scenes", "storyboard.yaml"]
    assert {p.name for p in (DIRS["work"] / E2E).iterdir()} >= {"build", "final", "review"}
    # a re-render keeps the previous final for the review page's before/after view
    assert not (finals / "s01.prev.mp4").exists()
    assert studio("render", E2E, "--scene", "s01").returncode == 0
    assert (finals / "s01.prev.mp4").exists() and (finals / "s01.mp4").exists()
