"""`studio review <slug> --serve`: the interactive review page and its API (contract: docs/design/REVIEW_API.md).

Stdlib HTTP server bound to 127.0.0.1. Media is served with HTTP Range support (video seeking needs 206 responses).
review.yaml is re-read on every request and written atomically under a lock, keeping its comment header.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from fractions import Fraction
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from . import cli, notes as N, stitch
from .config import ProjectPaths
from .schema import NOTE_STATUSES, Storyboard, StoryboardError, load_storyboard, note_field_errors

UI_DIR = Path(__file__).resolve().parent / "review_ui"
MAX_BODY = 5 * 1024 * 1024
CHUNK = 256 * 1024
PEAK_RATE = 200      # waveform peaks per second
WAVE_SR = 8000       # audio decode rate for peaks
PNG_SIG = b"\x89PNG\r\n\x1a\n"
TYPES = {".mp4": "video/mp4", ".png": "image/png", ".vtt": "text/vtt; charset=utf-8",
         ".srt": "application/x-subrip; charset=utf-8", ".json": "application/json",
         ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".svg": "image/svg+xml", ".ico": "image/x-icon", ".md": "text/markdown; charset=utf-8"}
PATCHABLE = ("note", "at", "type", "priority", "status", "frame", "boxes", "reply")
IGNORED_ON_PATCH = ("id", "scene", "anim")
PLACEHOLDER = ("<!doctype html><meta charset='utf-8'><title>Review</title>"
               "<p>The review UI (studio/review_ui/) is not installed yet. The API is up: <a href='/api/project'>"
               "/api/project</a></p>")

NOTES_LOCK = threading.Lock()


class ApiError(Exception):
    def __init__(self, status: int, msg: str):
        super().__init__(msg)
        self.status, self.msg = status, msg


def _safe_name(name: str) -> bool:
    return bool(name) and "/" not in name and "\\" not in name and ".." not in name and not name.startswith(".") \
        and "\0" not in name


def _mtime(p: Path) -> int:
    try:
        return p.stat().st_mtime_ns
    except OSError:
        return 0


def _ffmpeg(*args, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(["ffmpeg", "-y", "-nostdin", "-loglevel", "error", *args], capture_output=True, **kw)


class Project:
    """Everything the handlers need about one project; the storyboard is reloaded when its file changes."""

    def __init__(self, sb: Storyboard, paths: ProjectPaths):
        self.sb, self.paths = sb, paths
        self._sb_mtime = _mtime(sb.path)
        self._probes: dict[tuple[str, int], dict] = {}
        cli._PATHS[sb.project] = paths  # cli._final_state & co. resolve folders through this cache

    @property
    def review_yaml(self) -> Path:
        return self.sb.root / "review.yaml"

    def storyboard(self) -> Storyboard:
        m = _mtime(self.sb.path)
        if m != self._sb_mtime:
            try:
                self.sb = load_storyboard(self.sb.path)
            except StoryboardError as e:  # keep serving the last good one
                print(f"warn storyboard invalid, using the previous version: {e.errors[0]}", file=sys.stderr)
            self._sb_mtime = m
        return self.sb

    def probe(self, path: Path) -> dict:
        key = (str(path), _mtime(path))
        if key not in self._probes:
            self._probes[key] = stitch.probe(path)
        return self._probes[key]

    # ------------------------------------------------------------ per-scene files

    def check(self, sid: str) -> dict:
        try:
            return cli._read_json(self.paths.build / sid / "check.json") or {}
        except (ValueError, OSError):
            return {}

    def check_movie(self, sid: str) -> Path | None:
        movie = (self.check(sid).get("render") or {}).get("movie")
        if not movie:
            return None
        p = Path(movie).resolve()
        return p if p.is_file() and p.is_relative_to(self.paths.build.resolve()) else None

    def scene_movie(self, sid: str) -> tuple[Path | None, str]:
        """(movie, kind): the fresh final, else the check render, else an outdated final."""
        sb = self.storyboard()
        final = self.paths.final / f"{sid}.mp4"
        if cli._final_state(sb, sb.scene(sid)) == "fresh":
            return final, "final"
        chk = self.check_movie(sid)
        if chk:
            return chk, "check"
        return (final, "final") if final.is_file() else (None, "")

    def anims(self, sid: str) -> list[dict]:
        tl = (self.check(sid).get("render") or {}).get("timeline") or []
        return [{"n": e["n"], "kind": e.get("kind", ""), "start": e["start"], "end": e["end"]} for e in tl]

    def cues(self, sid: str, kind: str) -> list[dict]:
        lines = None
        if kind == "final":
            lines = (cli._read_json(self.paths.final / f"{sid}.json") or {}).get("narration")
        if not lines:
            lines = (self.check(sid).get("render") or {}).get("narration") or []
        return [{"text": c["text"], "start": c["start"], "end": c["end"]} for c in lines]

    def media_path(self, kind: str, name: str) -> Path | None:
        """Map /media/<kind>/<name> to a file in that kind's fixed folder, or None."""
        if not _safe_name(name):
            return None
        sb, pp = self.storyboard(), self.paths
        ids = {s.id for s in sb.scenes}
        stem = name.rsplit(".", 1)[0]
        if kind == "final":
            base, p = pp.final, pp.final / name
        elif kind == "prev":
            base, p = pp.final, pp.final / f"{stem}.prev.mp4" if name.endswith(".mp4") and stem in ids else None
        elif kind == "check":
            p = self.check_movie(stem) if name.endswith(".mp4") and stem in ids else None
            base = pp.build
        elif kind == "sheet":
            base, p = pp.build, pp.build / stem / "sheet.png" if name.endswith(".png") and stem in ids else None
        elif kind == "out":
            allowed = {f"{sb.project}.mp4", f"{sb.project}.srt", f"{sb.project}.timeline.json", "captions.vtt"}
            base, p = pp.out, pp.out / name if name in allowed else None
        elif kind in ("frames", "clips"):
            base = pp.review / kind
            p = base / name
        else:
            return None
        if p is None:
            return None
        p = p.resolve()
        if not p.is_relative_to(base.resolve()):
            return None
        return p

    def url(self, kind: str, name: str, file: Path) -> str:
        return f"/media/{kind}/{name}?v={_mtime(file)}"

    # ------------------------------------------------------------ review.yaml

    def read_review(self) -> tuple[str, dict]:
        if self.review_yaml.exists():
            try:
                return N.load(self.review_yaml)
            except Exception as e:  # yaml.YAMLError, not a mapping, unreadable
                raise ApiError(400, f"review.yaml can't be read: {e}".splitlines()[0])
        header, _ = N.load(cli.TEMPLATES / "review.yaml")
        return header, {"notes": []}

    def write_review(self, header: str, data: dict) -> None:
        N.save(self.review_yaml, header, data)

    def notes_with_ids(self) -> list[dict]:
        """All notes; old files get their ids written on first contact so the page can address them."""
        with NOTES_LOCK:
            header, data = self.read_review()
            if N.ensure_ids(data["notes"]) and self.review_yaml.exists():
                self.write_review(header, data)
            return [full_note(n) for n in data["notes"] if isinstance(n, dict)]

    def signed_off(self, data: dict) -> list[str]:
        s = data.get("signed_off") or []
        return [x for x in s if isinstance(x, str)] if isinstance(s, list) else []


def full_note(n: dict) -> dict:
    out = {k: ("" if n.get(k) is None else n.get(k)) for k in N.NOTE_FIELDS}
    for k in ("at", "anim", "reply", "id", "frame", "note", "scene"):
        out[k] = str(out[k])
    out["status"] = out["status"] or "open"
    out["boxes"] = n.get("boxes") or []
    return out


def _with_signed_off(data: dict, signed: list[str]) -> dict:
    """data with `signed_off` set, placed before `notes` when it is new."""
    if "signed_off" in data:
        return {**data, "signed_off": signed}
    out = {}
    for k, v in data.items():
        if k == "notes":
            out["signed_off"] = signed
        out[k] = v
    out.setdefault("signed_off", signed)
    return out


# ---------------------------------------------------------------- handler

class Handler(BaseHTTPRequestHandler):
    server_version = "studio-review/1"
    protocol_version = "HTTP/1.1"
    project: Project  # set on the subclass by make_server

    # ------------------------------------------------------------ plumbing

    def log_request(self, code="-", size="-"):
        if isinstance(code, int) and code >= 400:  # successful requests stay quiet
            print(f"{self.command} {self.path} -> {int(code)}", file=sys.stderr)

    def log_message(self, fmt, *args):
        print(fmt % args, file=sys.stderr)

    def _send(self, status: int, body: bytes = b"", ctype: str = "application/json", headers: dict | None = None):
        self.send_response(status)
        if status != 204:
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj, status: int = 200):
        self._send(status, json.dumps(obj).encode())

    def _text(self, text: str, ctype: str, status: int = 200):
        self._send(status, text.encode(), ctype)

    def _read_body(self) -> bytes:
        """Read the whole body up front, so a kept-alive connection never sees leftover bytes."""
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self.close_connection = True
            raise ApiError(400, "bad Content-Length")
        if n > MAX_BODY:
            if n > 10 * MAX_BODY:
                self.close_connection = True
            else:  # drain it so the client sees the 413 instead of a reset connection
                while n > 0:
                    got = self.rfile.read(min(CHUNK, n))
                    if not got:
                        break
                    n -= len(got)
            raise ApiError(413, f"request body over {MAX_BODY // 2**20} MB")
        return self.rfile.read(n) if n > 0 else b""

    def _body(self) -> dict:
        raw = self._raw
        try:
            obj = json.loads(raw or b"{}")
        except ValueError:
            raise ApiError(400, "body must be JSON")
        if not isinstance(obj, dict):
            raise ApiError(400, "body must be a JSON object")
        return obj

    def _dispatch(self, method: str):
        url = urlsplit(self.path)
        parts = [unquote(p) for p in url.path.split("/")[1:]]
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        self._raw = b""
        try:
            if method in ("POST", "PATCH", "DELETE"):
                self._raw = self._read_body()
            route = ROUTES_GET if method in ("GET", "HEAD") else ROUTES.get(method, [])
            for pattern, fn in route:
                m = pattern.fullmatch(url.path)
                if m:
                    return fn(self, *[unquote(g) for g in m.groups()], query=query)
            if method in ("GET", "HEAD") and len(parts) == 3 and parts[0] == "media":
                return self.media(parts[1], parts[2])
            if method in ("GET", "HEAD") and len(parts) == 2 and parts[0] == "ui":
                return self.ui(parts[1])
            raise ApiError(404, "not found")
        except ApiError as e:
            self._json({"error": e.msg}, e.status)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:  # never leak a traceback to the client
            print(f"error {method} {self.path}: {type(e).__name__}: {e}", file=sys.stderr)
            try:
                self._json({"error": f"internal error ({type(e).__name__})"}, 500)
            except OSError:
                pass

    def do_GET(self):
        self._dispatch("GET")

    def do_HEAD(self):
        self._dispatch("HEAD")

    def do_POST(self):
        self._dispatch("POST")

    def do_PATCH(self):
        self._dispatch("PATCH")

    def do_DELETE(self):
        self._dispatch("DELETE")

    # ------------------------------------------------------------ files

    def send_file(self, path: Path, ctype: str | None = None):
        """Serve a file, honouring a single `Range: bytes=...` (206 / 416). Streams in chunks."""
        try:
            f = open(path, "rb")
        except OSError:
            raise ApiError(404, "not found")
        with f:
            size = os.fstat(f.fileno()).st_size
            ctype = ctype or TYPES.get(path.suffix.lower(), "application/octet-stream")
            start, end, status = 0, size - 1, 200
            rng = parse_range(self.headers.get("Range"), size)
            if rng == "unsatisfiable":
                self._send(416, b"", ctype, {"Content-Range": f"bytes */{size}", "Accept-Ranges": "bytes"})
                return
            if rng:
                start, end, status = rng[0], rng[1], 206
            length = max(0, end - start + 1)
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(length))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Cache-Control", "no-cache")
            if status == 206:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            if self.command == "HEAD":
                return
            f.seek(start)
            left = length
            while left > 0:
                chunk = f.read(min(CHUNK, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def media(self, kind: str, name: str):
        pr = self.project
        if kind == "out" and name == "captions.vtt":
            srt = pr.paths.srt
            if not srt.is_file():
                raise ApiError(404, "no captions yet: run studio stitch")
            return self._text(N.srt_to_vtt(srt.read_text(encoding="utf-8")), TYPES[".vtt"])
        p = pr.media_path(kind, name)
        if p is None or not p.is_file():
            raise ApiError(404, "not found")
        self.send_file(p)

    def ui(self, name: str):
        if not _safe_name(name) or not (UI_DIR / name).is_file():
            raise ApiError(404, "not found")
        self.send_file(UI_DIR / name)

    def index(self, query=None):
        if (UI_DIR / "index.html").is_file():
            return self.send_file(UI_DIR / "index.html")
        self._text(PLACEHOLDER, TYPES[".html"])

    # ------------------------------------------------------------ project

    def api_project(self, query=None):
        pr = self.project
        sb = pr.storyboard()
        with NOTES_LOCK:
            _, data = pr.read_review()
        signed = set(pr.signed_off(data))
        notes = [full_note(n) for n in data["notes"] if isinstance(n, dict)]
        video = pr.paths.video
        timeline_file = pr.paths.out / f"{sb.project}.timeline.json"
        try:
            timeline = json.loads(timeline_file.read_text()) if timeline_file.is_file() else []
        except ValueError:
            timeline = []
        scenes, fps_source = [], video if video.is_file() else None
        for s in sb.scenes:
            movie, kind = pr.scene_movie(s.id)
            fps_source = fps_source or movie
            prev = pr.paths.final / f"{s.id}.prev.mp4"
            sheet = pr.paths.build / s.id / "sheet.png"
            scenes.append({
                "id": s.id, "cls": s.cls, "goal": s.goal, "duration": s.duration, "transition_in": s.transition_in,
                "narration": s.narration, "beats": s.beats, "state": cli._check_state(sb, s),
                "movie_url": pr.url(kind, f"{s.id}.mp4", movie) if movie else None,
                "prev_url": pr.url("prev", f"{s.id}.mp4", prev) if prev.is_file() else None,
                "sheet_url": pr.url("sheet", f"{s.id}.png", sheet) if sheet.is_file() else None,
                "anims": pr.anims(s.id), "cues": pr.cues(s.id, kind), "signed_off": s.id in signed,
            })
        fps = None
        if fps_source:
            try:
                fps = round(float(Fraction(pr.probe(fps_source)["fps"])), 3)
            except (ValueError, ZeroDivisionError):
                fps = None
        self._json({
            "slug": sb.project, "title": sb.title, "fps": fps,
            "video": {"url": pr.url("out", video.name, video), "duration": round(pr.probe(video)["duration"], 3)}
            if video.is_file() else None,
            "captions_url": f"/media/out/captions.vtt?v={_mtime(pr.paths.srt)}" if pr.paths.srt.is_file() else None,
            "timeline": timeline, "scenes": scenes, "notes": notes,
            "open_count": sum(n["status"] == "open" for n in notes),
            "accepted_count": sum(n["status"] == "accepted" for n in notes),
        })

    # ------------------------------------------------------------ notes

    def _validate(self, n: dict, where: str = "note"):
        sb = self.project.storyboard()
        if n.get("scene") != "all" and n.get("scene") not in {s.id for s in sb.scenes}:
            raise ApiError(400, f"scene must be a scene id or 'all' (got {n.get('scene')!r})")
        if not isinstance(n.get("note"), str) or not n["note"].strip():
            raise ApiError(400, "note text must not be empty")
        errs = note_field_errors(n, where)
        if errs:
            raise ApiError(400, errs[0])

    def _derive(self, n: dict):
        """Normalize a time range in `at` and derive `anim` from it."""
        r = N.parse_at(n.get("at"))
        if r:
            n["at"] = N.format_at(*r)
        n["anim"] = N.derive_anim(n.get("at"), self.project.anims(n["scene"])) if n["scene"] != "all" else ""

    def notes_list(self, query=None):
        self._json(self.project.notes_with_ids())

    def notes_create(self, query=None):
        body = self._body()
        n = {k: body.get(k) for k in ("scene", "at", "type", "priority", "frame", "boxes", "note")
             if body.get(k) is not None}
        n["note"] = n.get("note", "").strip() if isinstance(n.get("note"), str) else n.get("note")
        n["at"] = str(n.get("at") or "").strip()
        n["status"], n["reply"] = "open", ""
        self._validate(n)
        self._derive(n)
        pr = self.project
        with NOTES_LOCK:
            header, data = pr.read_review()
            data["notes"].append(n)
            N.ensure_ids(data["notes"])
            pr.write_review(header, data)
        self._json(full_note(n), 201)

    def _find(self, data: dict, nid: str) -> dict:
        for n in data["notes"]:
            if isinstance(n, dict) and str(n.get("id", "")) == nid:
                return n
        raise ApiError(404, f"no note with id {nid!r}")

    def notes_patch(self, nid: str, query=None):
        body = self._body()
        bad = [k for k in body if k not in PATCHABLE and k not in IGNORED_ON_PATCH]
        if bad:
            raise ApiError(400, f"can't change {', '.join(bad)} (editable: {', '.join(PATCHABLE)})")
        pr = self.project
        with NOTES_LOCK:
            header, data = pr.read_review()
            N.ensure_ids(data["notes"])
            n = self._find(data, nid)
            upd = dict(n)
            upd.update({k: body[k] for k in PATCHABLE if k in body})
            if isinstance(upd.get("note"), str):
                upd["note"] = upd["note"].strip()
            if upd.get("status") not in NOTE_STATUSES:
                raise ApiError(400, f"status: one of {NOTE_STATUSES}")
            self._validate(upd)
            if "at" in body:
                upd["at"] = str(body["at"] or "").strip()
                self._derive(upd)
            n.clear()
            n.update(upd)
            pr.write_review(header, data)
        self._json(full_note(n))

    def notes_delete(self, nid: str, query=None):
        pr = self.project
        with NOTES_LOCK:
            header, data = pr.read_review()
            N.ensure_ids(data["notes"])
            n = self._find(data, nid)
            data["notes"] = [x for x in data["notes"] if x is not n]
            pr.write_review(header, data)
        self._send(204)

    def notes_md(self, query=None):
        pr = self.project
        sb = pr.storyboard()
        with NOTES_LOCK:
            _, data = pr.read_review()
        md = N.to_markdown(sb.project, [full_note(n) for n in data["notes"] if isinstance(n, dict)],
                           [s.id for s in sb.scenes])
        self._text(md, TYPES[".md"])

    def signoff(self, query=None):
        body = self._body()
        pr = self.project
        ids = [s.id for s in pr.storyboard().scenes]
        if body.get("scene") not in ids:
            raise ApiError(400, "scene must be a scene id")
        if not isinstance(body.get("ok"), bool):
            raise ApiError(400, "ok must be true or false")
        with NOTES_LOCK:
            header, data = pr.read_review()
            signed = set(pr.signed_off(data))
            (signed.add if body["ok"] else signed.discard)(body["scene"])
            ordered = [i for i in ids if i in signed]
            pr.write_review(header, _with_signed_off(data, ordered))
        self._json({"signed_off": ordered})

    def revise_request(self, query=None):
        pr = self.project
        open_n = sum(n["status"] == "open" for n in pr.notes_with_ids())
        pr.paths.review.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        (pr.paths.review / ".revise-requested").write_text(json.dumps({"time": stamp, "open": open_n}) + "\n")
        self._json({"open": open_n})

    # ------------------------------------------------------------ frames, clips, waveform

    def _scene_movie(self, sid: str) -> Path:
        if sid not in {s.id for s in self.project.storyboard().scenes}:
            raise ApiError(404, f"no scene {sid!r}")
        movie, _ = self.project.scene_movie(sid)
        if not movie:
            raise ApiError(404, f"{sid} has no render yet: run studio check")
        return movie

    def frame(self, query=None):
        body = self._body()
        pr = self.project
        nid = str(body.get("note_id") or "")
        t = body.get("t")
        if not isinstance(t, (int, float)) or isinstance(t, bool) or t < 0:
            raise ApiError(400, "t must be a number of seconds >= 0")
        source = body.get("source", "final")
        if source not in ("final", "full"):
            raise ApiError(400, "source must be 'final' or 'full'")
        with NOTES_LOCK:  # 404 before cutting anything
            _, data = pr.read_review()
            N.ensure_ids(data["notes"])
            note = self._find(data, nid)
            scene = body.get("scene") or note.get("scene")
            if source == "final" and scene == "all":
                raise ApiError(400, "a note for 'all' needs scene or source 'full'")
        if source == "full":
            movie = pr.paths.video
            if not movie.is_file():
                raise ApiError(404, "no full video yet: run studio stitch")
        else:
            movie = self._scene_movie(scene)
        frames = pr.paths.review / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        if not _safe_name(f"{nid}.png"):
            raise ApiError(400, "bad note id")
        dest = frames / f"{nid}.png"
        tmp = frames / f".{nid}.{threading.get_ident()}.png"
        _ffmpeg("-i", str(movie), "-ss", f"{t:.4f}", "-frames:v", "1", str(tmp))  # -ss after -i: exact frame
        if not tmp.is_file():
            raise ApiError(400, f"no frame at {t}s in {movie.name}")
        os.replace(tmp, dest)
        return self._update_note(nid, frame=f"frames/{nid}.png")

    def frame_annotated(self, nid: str, query=None):
        body = self._body()
        png = body.get("png")
        prefix = "data:image/png;base64,"
        if not isinstance(png, str) or not png.startswith(prefix):
            raise ApiError(400, "png must be a data:image/png;base64 URL")
        try:
            raw = base64.b64decode(png[len(prefix):], validate=True)
        except (binascii.Error, ValueError):
            raise ApiError(400, "png is not valid base64")
        if not raw.startswith(PNG_SIG):
            raise ApiError(400, "png is not a PNG image")
        boxes = body.get("boxes", [])
        errs = note_field_errors({"boxes": boxes}, "boxes")
        if errs:
            raise ApiError(400, errs[0])
        if not _safe_name(f"{nid}.png"):
            raise ApiError(400, "bad note id")
        with NOTES_LOCK:  # 404 before writing anything
            _, data = self.project.read_review()
            N.ensure_ids(data["notes"])
            self._find(data, nid)
        frames = self.project.paths.review / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        tmp = frames / f".{nid}.{threading.get_ident()}.annotated.png"
        tmp.write_bytes(raw)
        os.replace(tmp, frames / f"{nid}.annotated.png")
        return self._update_note(nid, boxes=boxes)

    def _update_note(self, nid: str, **fields):
        pr = self.project
        with NOTES_LOCK:
            header, data = pr.read_review()
            N.ensure_ids(data["notes"])
            n = self._find(data, nid)
            n.update(fields)
            pr.write_review(header, data)
        self._json(full_note(n))

    def clip(self, sid: str, query=None):
        movie = self._scene_movie(sid)
        try:
            a, b = float(query.get("a", "")), float(query.get("b", ""))
        except ValueError:
            raise ApiError(400, "a and b must be numbers (seconds)")
        dur = self.project.probe(movie)["duration"]
        if not (0 <= a < b <= dur + 0.5):
            raise ApiError(400, f"need 0 <= a < b <= {dur:.2f} (scene length)")
        clips = self.project.paths.review / "clips"
        clips.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha1(f"{movie}|{_mtime(movie)}|{a:.4f}|{b:.4f}".encode()).hexdigest()[:16]
        dest = clips / f"{sid}-{key}.mp4"
        if not dest.is_file():
            tmp = clips / f".{sid}-{key}.{threading.get_ident()}.mp4"
            # -ss/-to after -i: decode from the start and cut exactly (input seeking snaps to keyframes)
            r = _ffmpeg("-i", str(movie), "-ss", f"{a:.4f}", "-to", f"{b:.4f}", "-c:v", "libx264", "-preset",
                        "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart",
                        "-f", "mp4", str(tmp))
            if r.returncode or not tmp.is_file():
                tmp.unlink(missing_ok=True)
                print(f"error clip {sid} {a}-{b}: {r.stderr.decode(errors='replace')[-300:]}", file=sys.stderr)
                raise ApiError(400, "ffmpeg could not cut that range")
            os.replace(tmp, dest)
        self.send_file(dest)

    def waveform(self, sid: str, query=None):
        movie = self._scene_movie(sid)
        cache = self.project.paths.review / "waveform" / f"{sid}-{_mtime(movie)}.json"
        if cache.is_file():
            return self._send(200, cache.read_bytes())
        import numpy as np

        proc = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(movie), "-vn", "-ac", "1",
                               "-ar", str(WAVE_SR), "-f", "s16le", "-"], capture_output=True)
        pcm = np.frombuffer(proc.stdout, dtype="<i2") if proc.returncode == 0 else np.zeros(0, dtype="<i2")
        step = WAVE_SR // PEAK_RATE
        if pcm.size:
            n = -(-pcm.size // step)
            padded = np.zeros(n * step, dtype=np.int32)
            padded[:pcm.size] = np.abs(pcm.astype(np.int32))
            peaks = padded.reshape(n, step).max(axis=1).astype(np.float64)
            top = peaks.max()
            peaks = np.round(peaks / top, 3) if top > 0 else peaks
            duration = pcm.size / WAVE_SR
        else:
            peaks, duration = np.zeros(0), self.project.probe(movie)["duration"]
        out = json.dumps({"peaks": peaks.tolist(), "rate": PEAK_RATE, "duration": round(duration, 3)}).encode()
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_name(f".{cache.name}.{threading.get_ident()}")
        tmp.write_bytes(out)
        os.replace(tmp, cache)
        self._send(200, out)


def parse_range(header: str | None, size: int):
    """None (serve everything), (start, end) inclusive, or 'unsatisfiable'. Multi-range and bad syntax are ignored."""
    if not header:
        return None
    m = re.fullmatch(r"\s*bytes\s*=\s*(\d*)\s*-\s*(\d*)\s*", header)
    if not m or (not m.group(1) and not m.group(2)):
        return None
    if not m.group(1):  # suffix: last n bytes
        n = int(m.group(2))
        if n == 0 or size == 0:
            return "unsatisfiable"
        return max(0, size - n), size - 1
    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) else size - 1
    if m.group(2) and end < start:
        return None
    if start >= size:
        return "unsatisfiable"
    return start, min(end, size - 1)


_ID = r"([A-Za-z0-9_\-]+)"
ROUTES_GET = [
    (re.compile(r"/"), Handler.index),
    (re.compile(r"/index\.html"), Handler.index),
    (re.compile(r"/api/project"), Handler.api_project),
    (re.compile(r"/api/notes"), Handler.notes_list),
    (re.compile(r"/api/notes\.md"), Handler.notes_md),
    (re.compile(rf"/clip/{_ID}"), Handler.clip),
    (re.compile(rf"/api/waveform/{_ID}"), Handler.waveform),
]
ROUTES = {
    "POST": [
        (re.compile(r"/api/notes"), Handler.notes_create),
        (re.compile(r"/api/signoff"), Handler.signoff),
        (re.compile(r"/api/frame"), Handler.frame),
        (re.compile(rf"/api/frame/{_ID}/annotated"), Handler.frame_annotated),
        (re.compile(r"/api/revise-request"), Handler.revise_request),
    ],
    "PATCH": [(re.compile(rf"/api/notes/{_ID}"), Handler.notes_patch)],
    "DELETE": [(re.compile(rf"/api/notes/{_ID}"), Handler.notes_delete)],
}


class QuietServer(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        # The browser dropping a connection (seeking a video, reload, closed tab) is routine, not an error.
        if isinstance(sys.exc_info()[1], ConnectionError):
            return
        super().handle_error(request, client_address)


def make_server(sb: Storyboard, paths: ProjectPaths, port: int = 0) -> ThreadingHTTPServer:
    """A ready server on 127.0.0.1 (port 0 = any free port; see .server_address). Call serve_forever() to run it."""
    handler = type("ProjectHandler", (Handler,), {"project": Project(sb, paths)})
    return QuietServer(("127.0.0.1", port), handler)


def serve(sb: Storyboard, paths: ProjectPaths, port: int = 8765, open_browser: bool = True) -> int:
    try:
        server = make_server(sb, paths, port)
    except OSError as e:
        print(f"ERROR: can't listen on 127.0.0.1:{port} ({e.strerror}); try --port 0 for any free port")
        return 1
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"SERVING {url}  (review of {sb.project}; notes go to {cli._rel(sb.root / 'review.yaml')}; Ctrl+C to stop)",
          flush=True)
    if open_browser:
        threading.Timer(0.3, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("stopped")
    finally:
        server.server_close()
    return 0
