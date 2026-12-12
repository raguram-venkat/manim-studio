"""studio: the one command an agent (or you) runs at every pipeline stage.

  studio doctor                         check manim, ffmpeg, LaTeX, fonts, voice engines
  studio config [slug]                  where files go (projects, work, out, cache) and which setting decided it
  studio new <slug>                     create projects/<slug>/ with script + storyboard templates
  studio validate <slug>                check storyboard.yaml (and review.yaml) against the contract
  studio fetch-voice                    download Kokoro TTS model files (~120 MB, once)
  studio narrate <slug>                 synthesize narration audio; compare speech length to scene durations
  studio check <slug> [--scene ID] [--stale]
                                        lint + low-quality render + contract/continuity checks + contact sheet
  studio preview <slug> --scene ID --anims 3-6
                                        render only animations 3..6 of one scene (fast iteration)
  studio timeline <slug> --scene ID     numbered animations with times (use in review notes)
  studio render <slug> [--scene ID] [--all]
                                        final-quality render of passing scenes that changed since last render
  studio stitch <slug>                  join scenes with transitions + audio -> <slug>.mp4 and .srt
  studio status <slug>                  per scene: written / checked / stale / rendered; open notes
  studio notes <slug>                   open review notes (what the agent should change)
  studio review <slug> [--serve]        build review/index.html: videos, contact sheets, timelines, note form;
                                        --serve: interactive review page (notes pinned to moments) on 127.0.0.1

Every command prints short, actionable lines and exits non-zero on failure,
so any agent harness can loop on it. Folder locations: .env.example (or `studio config`);
every project command also takes --projects-dir, --work-dir and --out-dir.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

from .config import REPO, STITCH_SPEEDS, Config, ProjectPaths, global_config_path
from . import stitch
from .lint import lint_scene
from .schema import SceneSpec, Storyboard, StoryboardError, load_review, load_storyboard

TEMPLATES = REPO / "templates"
LIB_DIR = Path(__file__).resolve().parent / "lib"
MAX_SHEET_FRAMES = 6
HANDOFF_TOL = 0.08          # scene units a handoff element may move across the cut
FRAME_DIFF_MAX = 0.012      # mean abs pixel difference (0..1) allowed across a seamless cut


# ---------------------------------------------------------------- helpers

CFG = Config()  # replaced in main() with the command's CLI flags applied
_PATHS: dict[str, ProjectPaths] = {}


def _paths(sb_or_slug: Storyboard | str) -> ProjectPaths:
    slug = sb_or_slug if isinstance(sb_or_slug, str) else sb_or_slug.project
    if slug not in _PATHS:
        seen = len(CFG.warnings)
        _PATHS[slug] = CFG.project(slug)
        for w in CFG.warnings[seen:]:  # problems in the project's studio.env
            print(f"warn {w}", file=sys.stderr)
    return _PATHS[slug]


def _project_dir(slug: str) -> Path:
    p = _paths(slug).src
    if not p.exists():
        sys.exit(f"ERROR: {_rel(p)} not found. Create it with: studio new {slug}  (see: studio config)")
    return p


def _load(slug: str) -> Storyboard:
    try:
        return load_storyboard(_project_dir(slug) / "storyboard.yaml")
    except StoryboardError as e:
        print("STORYBOARD INVALID:")
        for err in e.errors:
            print(f"  - {err}")
        sys.exit(1)


def _require_approved(sb: Storyboard, allow_draft: bool):
    if sb.status != "approved" and not allow_draft:
        sys.exit(
            f"STOP: storyboard status is 'draft'. The human must review {_rel(sb.path)} "
            "and set status: approved before scenes are built.\n"
            "(Humans can bypass with --allow-draft.)"
        )


def _scenes(sb: Storyboard, scene_id: str | None) -> list[SceneSpec]:
    if scene_id:
        try:
            return [sb.scene(scene_id)]
        except KeyError as e:
            sys.exit(f"ERROR: {e}")
    return sb.scenes


def _rel(p) -> str:
    try:
        return str(Path(p).resolve().relative_to(REPO))
    except ValueError:
        return str(p)


def _code_hash(sb: Storyboard, scene: SceneSpec) -> str:
    """Changes when the scene file, the project's scenes/common.py or studio/lib changes."""
    h = hashlib.sha1()
    for p in [sb.root / "scenes" / scene.file_name, sb.root / "scenes" / "common.py", *sorted(LIB_DIR.glob("*.py"))]:
        if p.exists():
            h.update(p.read_bytes())
    return h.hexdigest()[:12]


def _hashes(sb: Storyboard, scene: SceneSpec) -> dict:
    h = {"spec": sb.spec_hash(scene), "code": _code_hash(sb, scene)}
    if scene.transition_in == "seamless":  # editing the previous scene can break this scene's continuity
        prev = _hashes(sb, sb.previous(scene.id))
        h["prev"] = hashlib.sha1(json.dumps(prev, sort_keys=True).encode()).hexdigest()[:12]
    return h


def _read_json(p: Path) -> dict | None:
    return json.loads(p.read_text()) if p.exists() else None


def _check_state(sb: Storyboard, scene: SceneSpec) -> str:
    """'missing' | 'unchecked' | 'failed' | 'stale' | 'passed'"""
    if not (sb.root / "scenes" / scene.file_name).exists():
        return "missing"
    chk = _read_json(_paths(sb).build / scene.id / "check.json")
    if not chk:
        return "unchecked"
    if chk.get("hashes") != _hashes(sb, scene):
        return "stale"
    return "passed" if chk.get("passed") else "failed"


def _final_state(sb: Storyboard, scene: SceneSpec) -> str:
    """'none' | 'stale' | 'fresh'"""
    meta = _read_json(_paths(sb).final / f"{scene.id}.json")
    if not meta or not (_paths(sb).final / f"{scene.id}.mp4").exists():
        return "none"
    return "fresh" if meta.get("hashes") == _hashes(sb, scene) else "stale"


def _env(sb: Storyboard) -> dict:
    return dict(
        os.environ,
        STUDIO_BG=sb.background,
        STUDIO_VOICE_ENGINE=sb.voice.engine,
        STUDIO_VOICE_NAME=sb.voice.voice,
        STUDIO_VOICE_SPEED=str(sb.voice.speed),
        STUDIO_AUDIO_DIR=str(_paths(sb).audio),
        STUDIO_KOKORO_DIR=str(CFG.kokoro_dir),
        PYTHONPATH=f"{REPO}{os.pathsep}{os.environ.get('PYTHONPATH', '')}",
    )


def _render(sb: Storyboard, scene: SceneSpec, quality: str, out_dir: Path, anim_range: str | None = None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / "report.json"
    if report_path.exists():
        report_path.unlink()
    env = _env(sb)
    if anim_range:
        env["STUDIO_ANIM_RANGE"] = anim_range
    proc = subprocess.run(
        [sys.executable, "-m", "studio.runner", str(sb.root / "scenes" / scene.file_name), scene.cls,
         quality, str(out_dir / "media"), str(report_path)],
        capture_output=True, text=True, env=env, cwd=str(REPO), timeout=1800,
    )
    if not report_path.exists():
        return {"ok": False, "error": "runner crashed", "stderr_tail": proc.stderr.splitlines()[-15:]}
    return json.loads(report_path.read_text())


def _ffmpeg(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], capture_output=True, text=True)


def _contact_sheet(movie: str, duration: float, dest: Path) -> str | None:
    if not shutil.which("ffmpeg") or not movie or duration <= 0:
        return None
    fps = MAX_SHEET_FRAMES / max(duration, 0.1)
    _ffmpeg("-i", movie, "-vf", f"fps={fps:.4f},scale=480:-1,tile=3x2:padding=6:margin=6", "-frames:v", "1", str(dest))
    return str(dest) if dest.exists() else None


def _edge_frame(movie: str, which: str, dest: Path) -> Path | None:
    if which == "first":
        _ffmpeg("-i", movie, "-frames:v", "1", str(dest))
    else:
        _ffmpeg("-sseof", "-0.5", "-i", movie, "-update", "1", str(dest))
    return dest if dest.exists() else None


def _frame_diff(a: Path, b: Path) -> float | None:
    try:
        import numpy as np
        from PIL import Image

        x = np.asarray(Image.open(a).convert("RGB"), dtype=np.float32) / 255
        y = np.asarray(Image.open(b).convert("RGB"), dtype=np.float32) / 255
        if x.shape != y.shape:
            return None
        return float(abs(x - y).mean())
    except Exception:
        return None


# ---------------------------------------------------------------- contract checks

def _contract(sb: Storyboard, scene: SceneSpec, report: dict) -> list[str]:
    problems = []
    seen = set(report.get("seen_element_ids", []))
    missing = [e.id for e in scene.elements if e.id not in seen]
    if missing:
        problems.append(f"elements never tagged on screen: {', '.join(missing)} (use tag(mob, 'id'))")
    dur, target = report.get("duration", 0.0), scene.duration
    tol = max(2.0, 0.3 * target)
    if abs(dur - target) > tol:
        problems.append(f"duration {dur:.1f}s vs storyboard {target:.1f}s (allowed +/-{tol:.1f}s); adjust run_time/wait")
    spoken = [" ".join(n["text"].split()) for n in report.get("narration", [])]
    for line in scene.narration:
        if line not in spoken:
            problems.append(f'narration line never spoken: "{line[:60]}" (use: with self.narrate("...") as n:)')
    for issue in report.get("layout_issues", []):
        problems.append(f"layout {issue['kind']} at {issue['first_at']}s: {issue['message']}")
    return problems


def _continuity(sb: Storyboard, scene: SceneSpec, report: dict, build: Path) -> list[str]:
    if scene.transition_in != "seamless":
        return []
    prev = sb.previous(scene.id)
    pchk = _read_json(_paths(sb).build / prev.id / "check.json")
    if not pchk or not pchk.get("passed"):
        return [f"continuity: previous scene '{prev.id}' must pass `studio check` first"]
    problems = []
    end = pchk["render"].get("element_boxes_end", {})
    start = report.get("element_boxes_start", {})
    for h in scene.handoff:
        if h not in end:
            problems.append(f"continuity: '{h}' is not on screen at the end of {prev.id}")
        elif h not in start:
            problems.append(f"continuity: '{h}' must already be on screen before this scene's first animation "
                            f"(self.add it at the same position {prev.id} left it)")
        else:
            a, b = end[h], start[h]
            ca, cb = ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            moved = max(abs(ca[0] - cb[0]), abs(ca[1] - cb[1]))
            resized = max(abs((a[2] - a[0]) - (b[2] - b[0])), abs((a[3] - a[1]) - (b[3] - b[1])))
            if moved > HANDOFF_TOL or resized > HANDOFF_TOL:
                problems.append(f"continuity: '{h}' jumps across the cut: ends at center ({ca[0]:.2f}, {ca[1]:.2f}) "
                                f"in {prev.id}, starts at ({cb[0]:.2f}, {cb[1]:.2f}) here")
    last = _edge_frame(pchk["render"]["movie"], "last", build / "prev_last.png")
    first = _edge_frame(report["movie"], "first", build / "first.png")
    if last and first:
        d = _frame_diff(last, first)
        if d is not None and d > FRAME_DIFF_MAX:
            problems.append(f"continuity: visible jump at the cut (frame difference {d:.3f} > {FRAME_DIFF_MAX}); "
                            f"compare {_rel(last)} with {_rel(first)}: something other than the handoff elements "
                            "appears or disappears (captions? titles?)")
    return problems


# ---------------------------------------------------------------- commands

def cmd_doctor(_args) -> int:
    ok = True
    try:
        import manim

        print(f"ok   manim {manim.__version__}")
    except Exception as e:  # pragma: no cover
        ok = False
        print(f"FAIL manim not importable: {e}")
    for tool, why in [("ffmpeg", "stitching, contact sheets, continuity"), ("ffprobe", "stitching and review"),
                      ("latex", "MathTex/Tex (format.latex: true)"),
                      ("dvisvgm", "MathTex/Tex (format.latex: true)"), ("espeak-ng", "voice engine 'espeak'")]:
        path = shutil.which(tool)
        required = tool in {"ffmpeg", "ffprobe"}
        status = "ok" if path else ("FAIL" if required else "warn")
        print(f"{status:4s} {tool:9s} {path or 'missing'}  ({why})")
        ok &= bool(path) or not required
    if "manim" in sys.modules:
        from manimpango import list_fonts

        missing_fonts = {"DejaVu Sans", "DejaVu Sans Mono"} - set(list_fonts())
        print("ok   DejaVu fonts" if not missing_fonts
              else f"warn missing fonts: {', '.join(sorted(missing_fonts))} (see docs/QUICKSTART.md)")
    try:
        import kokoro_onnx  # noqa: F401
        has_pkg = True
    except (ImportError, OSError):
        has_pkg = False
    has_model = all((CFG.kokoro_dir / name).is_file()
                    for name in ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin"))
    print(f"{'ok  ' if has_pkg and has_model else 'warn'} kokoro    package={'yes' if has_pkg else 'no (pip install kokoro-onnx)'} "
          f"models={'yes' if has_model else 'no (studio fetch-voice)'}  (voice engine 'kokoro')")
    return 0 if ok else 1


def cmd_config(args) -> int:
    rows = [("projects", CFG.projects_dir, CFG.settings["projects_dir"]),
            ("cache", CFG.cache_dir, CFG.settings["cache_dir"]),
            ("stitch", f"speed {CFG.stitch_speed}", CFG.settings["stitch_speed"])]
    if args.slug:
        pp = _paths(args.slug)
        rows += [("source", pp.src, None),
                 ("work", pp.work, pp.settings["work_dir"]),
                 ("video", pp.video, pp.settings["out_dir"])]
        if pp.src.exists() and not (pp.src / "storyboard.yaml").exists():
            print(f"warn {_rel(pp.src)} has no storyboard.yaml")
    for name, path, setting in rows:
        src = setting.source if setting else "projects dir + slug"
        print(f"     {name:9s} {path}  ({src})")
    print(f"     files read, lowest priority first: {global_config_path()}, {REPO / '.env'}, STUDIO_* env vars, "
          f"<project>/studio.env, CLI flags")
    if not args.slug:
        print("     add a slug for project folders: studio config <slug>")
    return 0


def cmd_new(args) -> int:
    dest = _paths(args.slug).src
    if dest.exists():
        sys.exit(f"ERROR: {_rel(dest)} already exists")
    (dest / "scenes").mkdir(parents=True)
    shutil.copy(TEMPLATES / "script.md", dest / "script.md")
    shutil.copy(TEMPLATES / "review.yaml", dest / "review.yaml")
    sb = (TEMPLATES / "storyboard.yaml").read_text(encoding="utf-8").replace("PROJECT_SLUG", args.slug)
    (dest / "storyboard.yaml").write_text(sb, encoding="utf-8")
    print(f"created {_rel(dest)}/ (script.md, storyboard.yaml, review.yaml, scenes/)")
    print("next: write script.md, then ask your agent to run the storyboard stage")
    return 0


def cmd_validate(args) -> int:
    sb = _load(args.slug)
    try:
        notes = load_review(sb.root, sb)
    except StoryboardError as e:
        print("REVIEW INVALID:")
        for err in e.errors:
            print(f"  - {err}")
        return 1
    total = sum(s.duration for s in sb.scenes)
    print(f"ok   storyboard valid: {len(sb.scenes)} scenes, ~{total:.0f}s, status={sb.status}, "
          f"latex={sb.latex}, voice={sb.voice.engine}")
    for s in sb.scenes:
        extra = f"  [{s.transition_in}{' <- ' + ','.join(s.handoff) if s.handoff else ''}]" if s.transition_in != "cut" else ""
        print(f"     {s.id:18s} {s.cls:22s} {s.duration:5.1f}s  elements: {', '.join(e.id for e in s.elements)}{extra}")
    open_notes = [n for n in notes if n.status == "open"]
    if open_notes:
        print(f"     {len(open_notes)} open review note(s): studio notes {sb.project}")
    if sb.status == "draft":
        print("next: human reviews storyboard.yaml and sets status: approved")
    return 0


def cmd_fetch_voice(_args) -> int:
    from .voice import fetch_kokoro

    for p in fetch_kokoro(CFG.kokoro_dir):
        print(f"ok   {p} ({p.stat().st_size // 1_000_000} MB)")
    return 0


def cmd_narrate(args) -> int:
    from .voice import VoiceError, get_clip

    sb = _load(args.slug)
    env = _env(sb)
    settings = {"engine": sb.voice.engine, "voice": sb.voice.voice, "speed": sb.voice.speed,
                "cache": Path(env["STUDIO_AUDIO_DIR"])}
    warn = 0
    for scene in _scenes(sb, args.scene):
        if not scene.narration:
            print(f"     {scene.id:18s} no narration")
            continue
        try:
            clips = [get_clip(line, settings) for line in scene.narration]
        except VoiceError as e:
            print(f"FAIL {e}")
            return 1
        speech = sum(c.duration for c in clips)
        flag = "ok  "
        if speech > scene.duration - 0.3:
            flag, warn = "warn", warn + 1
        print(f"{flag} {scene.id:18s} speech {speech:5.1f}s / scene {scene.duration:4.1f}s  ({len(clips)} line(s), engine {sb.voice.engine})")
    if warn:
        print("note: speech longer than the scene means the scene will run long; raise `duration` or shorten lines")
    return 0


def cmd_check(args) -> int:
    sb = _load(args.slug)
    _require_approved(sb, args.allow_draft)
    failed = 0
    targets = _scenes(sb, args.scene)
    if args.stale:
        targets = [s for s in targets if _check_state(sb, s) != "passed"]
        if not targets:
            print("nothing to do: every scene passed and nothing changed since")
            return 0
    for scene in targets:
        build = _paths(sb).build / scene.id
        build.mkdir(parents=True, exist_ok=True)
        hashes = _hashes(sb, scene)
        lint = lint_scene(sb.root / "scenes" / scene.file_name, scene.cls, sb.latex)
        result = {"scene": scene.id, "lint": lint, "passed": False, "hashes": hashes}
        if lint:
            print(f"FAIL {scene.id}: lint")
            for e in lint:
                print(f"     - {e}")
            failed += 1
            (build / "check.json").write_text(json.dumps(result, indent=2))
            continue
        report = _render(sb, scene, "l", build)
        if not report.get("ok"):
            print(f"FAIL {scene.id}: render error: {report.get('error')}")
            for line in report.get("error_in_scene_file", []) or report.get("stderr_tail", []):
                print(f"     at {line}")
            failed += 1
            result["render"] = report
            (build / "check.json").write_text(json.dumps(result, indent=2))
            continue
        sheet = _contact_sheet(report.get("movie"), report.get("duration", 0), build / "sheet.png")
        problems = _contract(sb, scene, report) + _continuity(sb, scene, report, build)
        result.update(render=report, contract=problems, sheet=sheet, passed=not problems)
        (build / "check.json").write_text(json.dumps(result, indent=2))
        if problems:
            failed += 1
            print(f"FAIL {scene.id}: {len(problems)} problem(s)")
            for p in problems:
                print(f"     - {p}")
        else:
            seam = f", seamless from {sb.previous(scene.id).id}" if scene.transition_in == "seamless" else ""
            print(f"PASS {scene.id}: {report['duration']:.1f}s (target {scene.duration:.0f}s{seam})")
        if sheet:
            print(f"     contact sheet: {_rel(sheet)}  (look at it if you can read images)")
    return 1 if failed else 0


def _parse_range(s: str) -> str:
    try:
        a, b = (int(x) for x in s.replace(",", "-").split("-"))
    except ValueError:
        sys.exit("ERROR: --anims takes a range like 3-6 (numbers from `studio timeline`)")
    return f"{a},{b + 1}"  # manim's upto is exclusive


def cmd_preview(args) -> int:
    sb = _load(args.slug)
    scene = sb.scene(args.scene)
    out = _paths(sb).build / scene.id / "preview"
    report = _render(sb, scene, args.quality, out, _parse_range(args.anims) if args.anims else None)
    if not report.get("ok"):
        print(f"FAIL {scene.id}: {report.get('error')}")
        for line in report.get("error_in_scene_file", []):
            print(f"     at {line}")
        return 1
    dest = out / f"{scene.id}_preview.mp4"
    shutil.copy(report["movie"], dest)
    print(f"DONE {_rel(dest)}  (animations {args.anims or 'all'}, -q{args.quality})")
    return 0


def cmd_timeline(args) -> int:
    sb = _load(args.slug)
    scene = sb.scene(args.scene)
    chk = _read_json(_paths(sb).build / scene.id / "check.json")
    if not chk or "render" not in chk:
        sys.exit(f"ERROR: run `studio check {sb.project} --scene {scene.id}` first")
    print(f"{scene.id}  ({chk['render'].get('duration', 0):.1f}s)   n  kind  start-end")
    for ev in chk["render"].get("timeline", []):
        print(f"     {ev['n']:>3}  {ev['kind']:4s}  {ev['start']:5.1f}-{ev['end']:5.1f}s")
    for n in chk["render"].get("narration", []):
        print(f'     voice {n["start"]:5.1f}-{n["end"]:5.1f}s  "{n["text"][:60]}"')
    return 0


def cmd_render(args) -> int:
    sb = _load(args.slug)
    _require_approved(sb, args.allow_draft)
    final = _paths(sb).final
    final.mkdir(parents=True, exist_ok=True)
    failed = done = 0
    for scene in _scenes(sb, args.scene):
        state = _check_state(sb, scene)
        if state != "passed":
            print(f"SKIP {scene.id}: check is {state}; run studio check {sb.project} --scene {scene.id}")
            failed += 1
            continue
        if not args.all and not args.scene and _final_state(sb, scene) == "fresh":
            continue
        q = args.quality or sb.quality_final
        report = _render(sb, scene, q, _paths(sb).build / scene.id / f"final_{q}")
        if not report.get("ok"):
            print(f"FAIL {scene.id}: {report.get('error')}")
            failed += 1
            continue
        if (final / f"{scene.id}.mp4").exists():  # kept for the review page's before/after view
            shutil.copy(final / f"{scene.id}.mp4", final / f"{scene.id}.prev.mp4")
        shutil.copy(report["movie"], final / f"{scene.id}.mp4")
        meta = {"duration": report["duration"], "quality": q, "hashes": _hashes(sb, scene),
                "narration": report.get("narration", [])}
        (final / f"{scene.id}.json").write_text(json.dumps(meta, indent=2))
        done += 1
        print(f"DONE {scene.id}: final/{scene.id}.mp4 ({report['duration']:.1f}s, -q{q})")
    if not done and not failed:
        print("nothing to render: every final is up to date (use --all to force)")
    return 1 if failed else 0


def _ts(sec: float) -> str:
    ms = int(round(max(sec, 0) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _write_timeline(sb: Storyboard, pl: stitch.Plan, probes: list[dict]) -> None:
    """out/<slug>.timeline.json: where each scene sits in the full video (the review page maps times with it)."""
    frames = [max(1, p.get("frames") or round(p["duration"] * pl.fps)) for p in probes]  # as stitch.plan counts them
    entries, prev_end = [], None
    for s, start, n in zip(sb.scenes, pl.starts, frames):
        end = start + float(n / pl.fps)
        fade_in = prev_end is not None and start < prev_end - 1e-6  # crossfades in: overlaps the previous scene
        entries.append({"scene": s.id, "start": round(start, 3), "end": round(end, 3), "fade_in": fade_in})
        prev_end = end
    (_paths(sb).out / f"{sb.project}.timeline.json").write_text(json.dumps(entries, indent=2))


def cmd_stitch(args) -> int:
    sb = _load(args.slug)
    final = _paths(sb).final
    problems = [f"{s.id}: {_final_state(sb, s)}" for s in sb.scenes if _final_state(sb, s) != "fresh"]
    if problems:
        sys.exit(f"ERROR: final renders missing or stale ({'; '.join(problems)}). Run: studio render {sb.project}")
    out = _paths(sb).out
    out.mkdir(parents=True, exist_ok=True)
    finals = [final / f"{s.id}.mp4" for s in sb.scenes]
    probes = [stitch.probe(f) for f in finals]
    pl = stitch.plan(finals, probes, [s.transition_in == "fade" for s in sb.scenes], sb.fade_seconds)
    speed = stitch.choose_speed(CFG.stitch_speed, pl.width, pl.height, pl.fps, len(pl.pieces))
    target = _paths(sb).video
    ok, err = stitch.stitch(pl, target, _paths(sb).build / "_stitch", speed, log=lambda m: print(m, flush=True))
    if not ok:
        print(f"FAIL stitch: {err}")
        return 1
    starts, cur_len = pl.starts, pl.total

    cues = []
    for s, st in zip(sb.scenes, starts):
        meta = _read_json(final / f"{s.id}.json") or {}
        lines = meta.get("narration") or []
        if lines:
            cues += [(st + n["start"], st + n["end"], n["text"]) for n in lines]
        elif s.narration_text:
            cues.append((st, st + meta.get("duration", s.duration), s.narration_text))
    cues.sort(key=lambda c: c[0])
    for k in range(1, len(cues)):  # frame rounding can overlap cues by a few ms
        if cues[k][0] < cues[k - 1][1]:
            cues[k - 1] = (cues[k - 1][0], cues[k][0], cues[k - 1][2])
    srt = "\n".join(f"{k}\n{_ts(a)} --> {_ts(b)}\n{t}\n" for k, (a, b, t) in enumerate(cues, 1))
    _paths(sb).srt.write_text(srt, encoding="utf-8")
    _write_timeline(sb, pl, probes)
    print(f"DONE {_rel(target)} ({cur_len:.1f}s, {len(sb.scenes)} scenes) + {_rel(_paths(sb).srt)}")
    return 0


def _signed_off(sb: Storyboard) -> set[str]:
    from .notes import load as load_notes_file

    path = sb.root / "review.yaml"
    try:
        return {str(s) for s in (load_notes_file(path)[1].get("signed_off") or [])} if path.exists() else set()
    except Exception:  # an invalid file is reported by load_review below
        return set()


def cmd_status(args) -> int:
    sb = _load(args.slug)
    print(f"{sb.title}  [{sb.status}]  voice={sb.voice.engine}")
    labels = {"missing": "no scene file", "unchecked": "written, not checked", "failed": "check FAILED",
              "stale": "CHANGED since last check", "passed": "check passed"}
    signed = _signed_off(sb)
    for s in sb.scenes:
        st = _check_state(sb, s)
        fin = _final_state(sb, s)
        fin_txt = {"none": "", "stale": " | final outdated", "fresh": " | final ok"}[fin]
        print(f"  {s.id:18s} {labels[st]}{fin_txt}{' | signed off' if s.id in signed else ''}")
    try:
        notes = [n for n in load_review(sb.root, sb) if n.status == "open"]
    except StoryboardError:
        notes = []
        print("  review.yaml is invalid: studio validate", sb.project)
    if notes:
        print(f"  {len(notes)} open review note(s): studio notes {sb.project}")
    print(f"  review: {len(signed & {s.id for s in sb.scenes})}/{len(sb.scenes)} scenes signed off "
          f"(studio review {sb.project} --serve)")
    out = _paths(sb).video
    print(f"  video: {_rel(out) if out.exists() else 'not stitched yet'}")
    return 0


def cmd_notes(args) -> int:
    sb = _load(args.slug)
    try:
        notes = load_review(sb.root, sb)
    except StoryboardError as e:
        print("REVIEW INVALID:")
        for err in e.errors:
            print(f"  - {err}")
        return 1
    open_notes = [n for n in notes if n.status == "open"]
    if not open_notes:
        print("no open notes")
        return 0
    open_notes.sort(key=lambda n: n.priority != "must")  # must-fix first, then file order
    for n in open_notes:
        at = f" @ {n.at}" if n.at else ""
        anim = f" (anim {n.anim})" if n.anim else ""
        tags = "".join(f" [{x}]" for x in (n.priority, n.type) if x)
        frame = f"\n       frame: {_rel(_paths(sb).review / n.frame)}" if n.frame else ""
        print(f"  [{n.id or n.index}] {n.scene}{at}{anim}{tags}: {n.note}{frame}")
    print(f"After applying a note: set its status: done and add a one-line reply: in {_rel(sb.root / 'review.yaml')}")
    return 0


REVIEW_CSS = """
:root{--bg:#0f1117;--panel:#171a23;--fg:#e8e6e3;--muted:#8a8f98;--accent:#4cc9f0;--good:#7bd389;--bad:#f25f5c;--warn:#f7b267}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 80px}h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:0}
.muted{color:var(--muted)}.scene{background:var(--panel);border-radius:10px;padding:16px;margin:18px 0}
.head{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;margin-bottom:10px}
.pill{font-size:12px;padding:2px 8px;border-radius:99px;border:1px solid var(--muted);color:var(--muted)}
.pill.passed{border-color:var(--good);color:var(--good)}.pill.failed,.pill.stale{border-color:var(--warn);color:var(--warn)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}@media(max-width:800px){.grid{grid-template-columns:1fr}}
video,img{width:100%;border-radius:6px;background:#000}ul{margin:4px 0 8px;padding-left:18px}
table{border-collapse:collapse;font:12px ui-monospace,monospace}td{padding:1px 8px 1px 0;color:var(--muted)}
details summary{cursor:pointer;color:var(--accent)}.notes li{color:var(--warn)}
form{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}input,textarea{background:#0b0d12;color:var(--fg);border:1px solid #2a2f3a;border-radius:6px;padding:6px 8px;font:inherit}
input.at{width:110px}input.note{flex:1;min-width:220px}button{background:var(--accent);color:#000;border:0;border-radius:6px;padding:6px 12px;font-weight:600;cursor:pointer}
#out{width:100%;height:160px;font:13px ui-monospace,monospace}.bar{position:sticky;bottom:0;background:var(--bg);padding:10px 0;border-top:1px solid #2a2f3a}
"""

REVIEW_JS = """
const out=document.getElementById('out');
function add(e,scene){e.preventDefault();const f=e.target;const note=f.note.value.trim();if(!note)return;
 const at=f.at.value.trim();let y=`  - scene: ${scene}\\n`;if(at)y+=`    at: "${at.replace(/"/g,'\\\\"')}"\\n`;
 y+=`    note: "${note.replace(/"/g,'\\\\"')}"\\n    status: open\\n`;out.value+=y;f.note.value='';f.at.value='';}
function copyNotes(){out.select();navigator.clipboard&&navigator.clipboard.writeText(out.value);}
"""


def cmd_review(args) -> int:
    sb = _load(args.slug)
    if getattr(args, "serve", False):
        from .review_server import serve

        return serve(sb, _paths(sb), args.port, open_browser=not args.no_open)
    rdir = _paths(sb).review
    rdir.mkdir(parents=True, exist_ok=True)
    try:
        notes = load_review(sb.root, sb)
    except StoryboardError:
        notes = []

    def rel(p) -> str:
        target = Path(p).resolve()
        try:
            url = quote(Path(os.path.relpath(target, rdir.resolve())).as_posix())
        except ValueError:  # Windows paths on different drives
            url = target.as_uri()
        return html.escape(url)

    parts = [f"<h1>{html.escape(sb.title)}</h1><p class='muted'>{sb.project} · status {sb.status} · "
             f"voice {sb.voice.engine} · generated by <code>studio review</code></p>"]
    full = _paths(sb).video
    if full.exists():
        parts.append(f"<div class='scene'><h2>Full video</h2><p class='muted'>Captions: {html.escape(str(_paths(sb).srt))}</p>"
                     f"<video controls preload='metadata' src='{rel(full)}'></video></div>")
    for s in sb.scenes:
        state = _check_state(sb, s)
        chk = _read_json(_paths(sb).build / s.id / "check.json") or {}
        r = chk.get("render") or {}
        fin = _paths(sb).final / f"{s.id}.mp4"
        movie = fin if _final_state(sb, s) == "fresh" else (Path(r["movie"]) if r.get("movie") else None)
        sheet = chk.get("sheet")
        tl = "".join(f"<tr><td>{e['n']}</td><td>{e['kind']}</td><td>{e['start']:.1f}–{e['end']:.1f}s</td></tr>"
                     for e in r.get("timeline", []))
        problems = "".join(f"<li>{html.escape(p)}</li>" for p in chk.get("contract", []) + chk.get("lint", []))
        snotes = "".join(f"<li>[{n.status}] {html.escape((n.at + ': ') if n.at else '')}{html.escape(n.note)}"
                         f"{(' — ' + html.escape(n.reply)) if n.reply else ''}</li>" for n in notes if n.scene == s.id)
        parts.append(f"""
<div class='scene' id='{s.id}'>
 <div class='head'><h2>{s.id}</h2><span class='muted'>{s.cls} · {s.duration:.0f}s · in: {s.transition_in}</span>
  <span class='pill {state}'>{state}</span></div>
 <div class='grid'>
  <div>{f"<video controls preload='metadata' src='{rel(movie)}'></video>" if movie and movie.exists() else "<p class='muted'>not rendered yet</p>"}
   {f"<img src='{rel(sheet)}' alt='contact sheet'>" if sheet and Path(sheet).exists() else ""}</div>
  <div><b>Goal</b><p>{html.escape(s.goal)}</p>
   {"<b>Narration</b><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in s.narration) + "</ul>" if s.narration else ""}
   <b>Beats</b><ul>{"".join(f"<li>{html.escape(b)}</li>" for b in s.beats)}</ul>
   {f"<b>Check problems</b><ul class='notes'>{problems}</ul>" if problems else ""}
   {f"<b>Notes</b><ul class='notes'>{snotes}</ul>" if snotes else ""}
   {f"<details><summary>Animation timeline</summary><table>{tl}</table></details>" if tl else ""}
  </div>
 </div>
 <form onsubmit="add(event,'{s.id}')"><input class='at' name='at' placeholder='at (e.g. 5-9s or anim 7)'>
  <input class='note' name='note' placeholder='What should change in {s.id}?'><button>Add note</button></form>
</div>""")
    parts.append("<div class='bar'><b>New notes</b> <span class='muted'>— paste under <code>notes:</code> in "
                 f"{html.escape(_rel(sb.root / 'review.yaml'))}, then ask the agent to /revise {sb.project}</span>"
                 "<textarea id='out'></textarea><button onclick='copyNotes()'>Copy</button></div>")
    page = (f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>Review · {html.escape(sb.project)}</title><style>{REVIEW_CSS}</style></head><body><main>"
            + "".join(parts) + f"</main><script>{REVIEW_JS}</script></body></html>")
    (rdir / "index.html").write_text(page, encoding="utf-8")
    print(f"DONE {_rel(rdir / 'index.html')}  (open in a browser or use studio review --serve)")
    return 0


def main(argv=None) -> int:
    import signal

    if hasattr(signal, "SIGPIPE"):  # `studio ... | head` should not print a traceback
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    ap = argparse.ArgumentParser(prog="studio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    paths = argparse.ArgumentParser(add_help=False)
    g = paths.add_argument_group("folders (override .env files and STUDIO_* variables; see `studio config`)")
    g.add_argument("--projects-dir", help="folder holding the project folders")
    g.add_argument("--work-dir", help="where build/ final/ audio/ review/ go ('project' = inside the project)")
    g.add_argument("--out-dir", help="where <slug>.mp4 + .srt go ('project' = <project>/out)")
    subparsers = ap.add_subparsers(dest="cmd", required=True)
    sub = argparse.Namespace(add_parser=lambda name: subparsers.add_parser(name, parents=[paths]))  # + folder flags
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)
    sub.add_parser("fetch-voice").set_defaults(fn=cmd_fetch_voice)
    p = sub.add_parser("config"); p.add_argument("slug", nargs="?"); p.set_defaults(fn=cmd_config)
    for name, fn in (("new", cmd_new), ("validate", cmd_validate), ("status", cmd_status),
                     ("notes", cmd_notes)):
        p = sub.add_parser(name)
        p.add_argument("slug")
        p.set_defaults(fn=fn)
    p = sub.add_parser("review"); p.add_argument("slug")
    p.add_argument("--serve", action="store_true", help="interactive review page on a local server (127.0.0.1)")
    p.add_argument("--port", type=int, default=8765, help="port for --serve (default 8765; 0 = any free port)")
    p.add_argument("--no-open", action="store_true", help="with --serve: don't open a browser")
    p.set_defaults(fn=cmd_review)
    p = sub.add_parser("stitch"); p.add_argument("slug")
    p.add_argument("--speed", choices=STITCH_SPEEDS, help="low | safe | auto | max (default: STUDIO_STITCH_SPEED or auto); "
                   "same output at every level, only the time and machine load change")
    p.set_defaults(fn=cmd_stitch)
    p = sub.add_parser("narrate"); p.add_argument("slug"); p.add_argument("--scene"); p.set_defaults(fn=cmd_narrate)
    p = sub.add_parser("check")
    p.add_argument("slug"); p.add_argument("--scene", help="only this scene id")
    p.add_argument("--stale", action="store_true", help="only scenes that are unchecked, failed or changed")
    p.add_argument("--allow-draft", action="store_true", help="humans only: skip the approval gate")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("render")
    p.add_argument("slug"); p.add_argument("--scene", help="only this scene id (always re-renders it)")
    p.add_argument("--all", action="store_true", help="re-render every scene, even if up to date")
    p.add_argument("--quality", choices=["l", "m", "h", "k"], help="override format.quality_final")
    p.add_argument("--allow-draft", action="store_true", help="humans only: skip the approval gate")
    p.set_defaults(fn=cmd_render)
    p = sub.add_parser("preview")
    p.add_argument("slug"); p.add_argument("--scene", required=True)
    p.add_argument("--anims", help="animation range from `studio timeline`, e.g. 3-6")
    p.add_argument("--quality", choices=["l", "m", "h"], default="l")
    p.set_defaults(fn=cmd_preview)
    p = sub.add_parser("timeline"); p.add_argument("slug"); p.add_argument("--scene", required=True); p.set_defaults(fn=cmd_timeline)
    args = ap.parse_args(argv)
    global CFG
    CFG = Config({"projects_dir": args.projects_dir, "work_dir": args.work_dir, "out_dir": args.out_dir,
                  "stitch_speed": getattr(args, "speed", None)})
    _PATHS.clear()
    for w in CFG.warnings:
        print(f"warn {w}", file=sys.stderr)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
