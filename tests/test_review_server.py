"""The review server (studio/review_server.py) against a tiny project made with ffmpeg; no manim needed."""

from __future__ import annotations

import base64
import http.client
import json
import shutil
import subprocess
import sys
import textwrap
import threading
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from studio import cli  # noqa: E402
from studio.config import ProjectPaths  # noqa: E402
from studio.review_server import QuietServer, make_server, parse_range  # noqa: E402
from studio.schema import load_review, load_storyboard  # noqa: E402

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")

SLUG = "rv-demo"
FPS = 30
HEADER = "# Review notes: my header\n#   keep this comment\n\n"
TL = [{"n": 0, "kind": "play", "start": 0.0, "end": 0.8}, {"n": 1, "kind": "wait", "start": 0.8, "end": 1.4},
      {"n": 2, "kind": "play", "start": 1.4, "end": 2.0}]


def ffprobe(path, entry):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", entry, "-of",
                           "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()


@pytest.fixture(scope="module")
def movie(tmp_path_factory):
    p = tmp_path_factory.mktemp("media") / "m.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size=160x90:rate={FPS}:duration=2",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-c:v", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(p)], check=True)
    return p


@pytest.fixture
def proj(tmp_path, movie):
    """s01_a has a fresh final; s02_b only a check render (so the server falls back to it)."""
    src = tmp_path / "projects" / SLUG
    src.mkdir(parents=True)
    (src / "storyboard.yaml").write_text(textwrap.dedent(f"""
        project: {SLUG}
        title: Review demo
        status: approved
        format: {{quality_final: l, voice: {{engine: none}}}}
        scenes:
          - {{id: s01_a, class: S01A, goal: g, duration: 2, transition_in: fade, narration: ["Hello there."],
              beats: [appear], elements: [{{id: dot, kind: shape}}]}}
          - {{id: s02_b, class: S02B, goal: g, duration: 2, transition_in: fade, narration: ["Bye now."],
              beats: [leave, end], elements: [{{id: box, kind: shape}}]}}
    """))
    (src / "review.yaml").write_text(HEADER + textwrap.dedent("""\
        notes:
          - scene: s01_a
            at: "0.5-1s"
            note: "Old note without an id."
            status: open
    """))
    pp = ProjectPaths(SLUG, src, tmp_path / "work" / SLUG, tmp_path / "out")
    sb = load_storyboard(src)
    for s in sb.scenes:
        build = pp.build / s.id
        (build / "media").mkdir(parents=True)
        shutil.copy(movie, build / "media" / f"{s.id}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(movie), "-frames:v", "1", str(build / "sheet.png")],
                       check=True)
        narr = [{"text": s.narration[0], "start": 0.1, "end": 1.2, "audio": None}]
        (build / "check.json").write_text(json.dumps({
            "scene": s.id, "passed": True, "hashes": cli._hashes(sb, s),
            "render": {"movie": str(build / "media" / f"{s.id}.mp4"), "timeline": TL, "narration": narr, "duration": 2.0}}))
    pp.final.mkdir(parents=True)
    shutil.copy(movie, pp.final / "s01_a.mp4")
    shutil.copy(movie, pp.final / "s01_a.prev.mp4")
    (pp.final / "s01_a.json").write_text(json.dumps({
        "duration": 2.0, "quality": "l", "hashes": cli._hashes(sb, sb.scenes[0]),
        "narration": [{"text": "Hello there.", "start": 0.2, "end": 1.0, "audio": None}]}))
    pp.out.mkdir()
    shutil.copy(movie, pp.video)
    pp.srt.write_text("1\n00:00:00,200 --> 00:00:01,000\nHello there.\n")
    (pp.out / f"{SLUG}.timeline.json").write_text(json.dumps(
        [{"scene": "s01_a", "start": 0.0, "end": 2.0, "fade_in": False},
         {"scene": "s02_b", "start": 1.5, "end": 3.5, "fade_in": True}]))
    server = make_server(sb, pp, port=0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield {"sb": sb, "pp": pp, "src": src, "port": server.server_address[1]}
    server.shutdown()
    server.server_close()


def req(proj, method, path, body=None, headers=None, raw=None):
    c = http.client.HTTPConnection("127.0.0.1", proj["port"], timeout=60)
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    h = dict(headers or {})
    if data is not None:
        h.setdefault("Content-Type", "application/json")
    c.request(method, path, body=data, headers=h)
    r = c.getresponse()
    payload = r.read()
    c.close()
    return r.status, dict(r.getheaders()), payload


def jreq(proj, method, path, body=None):
    status, _, payload = req(proj, method, path, body)
    return status, (json.loads(payload) if payload else None)


# ---------------------------------------------------------------- media + Range

def test_range_requests(proj):
    path = "/media/final/s01_a.mp4"
    data = (proj["pp"].final / "s01_a.mp4").read_bytes()
    size = len(data)
    status, h, body = req(proj, "GET", path)
    assert status == 200 and body == data and h["Accept-Ranges"] == "bytes" and h["Content-Type"] == "video/mp4"
    status, h, body = req(proj, "GET", path, headers={"Range": "bytes=10-19"})
    assert status == 206 and body == data[10:20] and h["Content-Range"] == f"bytes 10-19/{size}"
    assert h["Content-Length"] == "10" and h["Accept-Ranges"] == "bytes"
    status, h, body = req(proj, "GET", path, headers={"Range": "bytes=-5"})
    assert status == 206 and body == data[-5:] and h["Content-Range"] == f"bytes {size - 5}-{size - 1}/{size}"
    status, h, body = req(proj, "GET", path, headers={"Range": "bytes=100-"})
    assert status == 206 and body == data[100:] and h["Content-Length"] == str(size - 100)
    status, h, _ = req(proj, "GET", path, headers={"Range": f"bytes={size}-"})
    assert status == 416 and h["Content-Range"] == f"bytes */{size}"


def test_parse_range():
    assert parse_range(None, 100) is None
    assert parse_range("bytes=0-0", 100) == (0, 0)
    assert parse_range("bytes=90-200", 100) == (90, 99)
    assert parse_range("bytes=-500", 100) == (0, 99)
    assert parse_range("bytes=5-2", 100) is None            # invalid -> ignored, full response
    assert parse_range("bytes=0-1,5-6", 100) is None        # multi-range not supported -> full response
    assert parse_range("bytes=100-", 100) == "unsatisfiable"
    assert parse_range("bytes=-0", 100) == "unsatisfiable"


def test_media_kinds_and_traversal(proj):
    for path in ["/media/prev/s01_a.mp4", "/media/check/s02_b.mp4", "/media/sheet/s01_a.png",
                 f"/media/out/{SLUG}.mp4", f"/media/out/{SLUG}.timeline.json"]:
        assert req(proj, "GET", path)[0] == 200, path
    assert req(proj, "GET", "/media/sheet/s01_a.png")[1]["Content-Type"] == "image/png"
    for path in ["/media/final/..%2Fx", "/media/final/../../etc", "/media/final/..%2F..%2Fstoryboard.yaml",
                 "/media/final/.hidden", "/media/out/other.mp4", "/media/check/nope.mp4", "/media/bogus/x.mp4",
                 "/media/final/%2Fetc%2Fpasswd", "/media/final/a%5Cb", "/ui/..%2Fcli.py"]:
        status, _, body = req(proj, "GET", path)
        assert status == 404, path
        assert b"Traceback" not in body


def test_captions_vtt(proj):
    status, h, body = req(proj, "GET", "/media/out/captions.vtt")
    assert status == 200 and body.startswith(b"WEBVTT") and h["Content-Type"].startswith("text/vtt")
    assert b"00:00:00.200 --> 00:00:01.000" in body


def test_index_placeholder_or_ui(proj):
    status, h, body = req(proj, "GET", "/")
    assert status == 200 and h["Content-Type"].startswith("text/html") and b"<" in body


# ---------------------------------------------------------------- project

def test_project_shape(proj):
    status, p = jreq(proj, "GET", "/api/project")
    assert status == 200
    assert set(p) >= {"slug", "title", "fps", "video", "captions_url", "timeline", "scenes", "notes",
                      "open_count", "accepted_count"}
    assert p["slug"] == SLUG and p["fps"] == FPS and abs(p["video"]["duration"] - 2.0) < 0.05
    assert p["video"]["url"].startswith(f"/media/out/{SLUG}.mp4?v=") and p["captions_url"].startswith("/media/out/captions.vtt")
    assert [t["scene"] for t in p["timeline"]] == ["s01_a", "s02_b"] and p["timeline"][1]["fade_in"] is True
    s1, s2 = p["scenes"]
    assert set(s1) >= {"id", "cls", "goal", "duration", "transition_in", "narration", "beats", "state", "movie_url",
                       "prev_url", "sheet_url", "anims", "cues", "signed_off"}
    assert s1["movie_url"].startswith("/media/final/s01_a.mp4?v=") and s1["prev_url"].startswith("/media/prev/s01_a.mp4")
    assert s2["movie_url"].startswith("/media/check/s02_b.mp4?v=") and s2["prev_url"] is None
    assert s1["sheet_url"].startswith("/media/sheet/s01_a.png?v=")
    assert s1["anims"] == TL
    assert s1["cues"] == [{"text": "Hello there.", "start": 0.2, "end": 1.0}]     # from final/<id>.json
    assert s2["cues"] == [{"text": "Bye now.", "start": 0.1, "end": 1.2}]         # from check.json
    assert s1["signed_off"] is False and p["open_count"] == 1 and p["accepted_count"] == 0
    for url in (s1["movie_url"], s2["movie_url"], s1["sheet_url"]):
        assert req(proj, "GET", url)[0] == 200


# ---------------------------------------------------------------- notes

def test_notes_round_trip(proj):
    path = proj["src"] / "review.yaml"
    status, notes = jreq(proj, "GET", "/api/notes")
    assert status == 200 and notes[0]["id"] == "n_0001"    # old file: id assigned on first contact
    assert load_review(proj["src"])[0].id == "n_0001"

    status, n = jreq(proj, "POST", "/api/notes", {"scene": "s01_a", "at": "1.5 - 0.5", "note": " Too fast. ",
                                                  "type": "timing", "priority": "must"})
    assert status == 201 and n["id"] == "n_0002" and n["at"] == "0.50-1.50s" and n["anim"] == "0-2"
    assert n["status"] == "open" and n["note"] == "Too fast." and n["boxes"] == []
    status, g = jreq(proj, "POST", "/api/notes", {"scene": "all", "note": "Global note"})
    assert status == 201 and g["id"] == "n_0003" and g["anim"] == ""

    status, n = jreq(proj, "PATCH", "/api/notes/n_0002", {"status": "accepted"})
    assert status == 200 and n["status"] == "accepted" and n["anim"] == "0-2"
    status, n = jreq(proj, "PATCH", "/api/notes/n_0002", {"at": "1.6s"})
    assert n["at"] == "1.60s" and n["anim"] == "2"
    status, n = jreq(proj, "PATCH", "/api/notes/n_0002", {"at": "anim 1"})
    assert n["anim"] == "1"

    text = path.read_text()
    assert text.startswith(HEADER)
    disk = yaml.safe_load(text)["notes"]
    assert [d["id"] for d in disk] == ["n_0001", "n_0002", "n_0003"]
    assert list(disk[1]) == ["id", "scene", "at", "anim", "type", "priority", "note", "status", "reply"]
    assert [n.status for n in load_review(proj["src"], proj["sb"])] == ["open", "accepted", "open"]

    assert req(proj, "DELETE", "/api/notes/n_0003")[0] == 204
    assert [d["id"] for d in yaml.safe_load(path.read_text())["notes"]] == ["n_0001", "n_0002"]
    assert jreq(proj, "PATCH", "/api/notes/n_0999", {"status": "done"})[0] == 404
    assert req(proj, "DELETE", "/api/notes/n_0999")[0] == 404
    assert sorted(p.name for p in proj["src"].iterdir()) == ["review.yaml", "storyboard.yaml"]  # no temp files


@pytest.mark.parametrize("body", [
    {"scene": "nope", "note": "x"}, {"scene": "s01_a", "note": "  "}, {"scene": "s01_a"},
    {"scene": "s01_a", "note": "x", "type": "vibes"}, {"scene": "s01_a", "note": "x", "priority": "urgent"},
    {"scene": "s01_a", "note": "x", "boxes": [{"kind": "circle"}]},
])
def test_notes_validation(proj, body):
    status, err = jreq(proj, "POST", "/api/notes", body)
    assert status == 400 and "error" in err


def test_patch_validation(proj):
    assert jreq(proj, "PATCH", "/api/notes/n_0001", {"status": "maybe"})[0] == 400
    assert jreq(proj, "PATCH", "/api/notes/n_0001", {"note": ""})[0] == 400
    assert jreq(proj, "PATCH", "/api/notes/n_0001", {"color": "red"})[0] == 400
    assert req(proj, "PATCH", "/api/notes/n_0001", raw=b"{not json")[0] == 400


def test_missing_review_yaml_is_created_from_template(proj):
    (proj["src"] / "review.yaml").unlink()
    assert jreq(proj, "GET", "/api/notes") == (200, [])
    status, n = jreq(proj, "POST", "/api/notes", {"scene": "s02_b", "at": "0.9s", "note": "x"})
    assert status == 201 and n["id"] == "n_0001" and n["anim"] == "1"
    text = (proj["src"] / "review.yaml").read_text()
    assert text.startswith((REPO / "templates/review.yaml").read_text().split("notes:")[0])


def test_signoff_persists(proj):
    status, r = jreq(proj, "POST", "/api/signoff", {"scene": "s02_b", "ok": True})
    assert status == 200 and r == {"signed_off": ["s02_b"]}
    assert jreq(proj, "POST", "/api/signoff", {"scene": "s01_a", "ok": True})[1] == {"signed_off": ["s01_a", "s02_b"]}
    assert jreq(proj, "POST", "/api/signoff", {"scene": "s02_b", "ok": False})[1] == {"signed_off": ["s01_a"]}
    text = (proj["src"] / "review.yaml").read_text()
    assert text.startswith(HEADER) and list(yaml.safe_load(text)) == ["signed_off", "notes"]
    _, p = jreq(proj, "GET", "/api/project")
    assert [s["signed_off"] for s in p["scenes"]] == [True, False]
    assert jreq(proj, "POST", "/api/signoff", {"scene": "zzz", "ok": True})[0] == 400


def test_notes_md_and_revise_request(proj):
    jreq(proj, "POST", "/api/notes", {"scene": "s02_b", "note": "Still open"})
    _, n = jreq(proj, "POST", "/api/notes", {"scene": "s01_a", "note": "Already fixed"})
    jreq(proj, "PATCH", f"/api/notes/{n['id']}", {"status": "done", "reply": "fixed"})
    status, h, body = req(proj, "GET", "/api/notes.md")
    md = body.decode()
    assert status == 200 and h["Content-Type"].startswith("text/markdown")
    assert "Still open" in md and "Old note without an id." in md and "Already fixed" not in md
    assert jreq(proj, "POST", "/api/revise-request", {}) == (200, {"open": 2})
    flag = json.loads((proj["pp"].review / ".revise-requested").read_text())
    assert flag["open"] == 2 and flag["time"]


def test_keep_alive_after_body_and_errors(proj):
    c = http.client.HTTPConnection("127.0.0.1", proj["port"], timeout=30)
    for method, path, body, want in [("POST", "/api/revise-request", b'{"ignored": 1}', 200),
                                     ("POST", "/api/nowhere", b'{"x": 1}', 404),
                                     ("PATCH", "/api/notes/n_0001", b'{"status": "bad"}', 400),
                                     ("GET", "/api/notes", None, 200)]:
        c.request(method, path, body=body, headers={"Content-Type": "application/json"} if body else {})
        r = c.getresponse()
        r.read()
        assert r.status == want, (method, path)
    c.close()


# ---------------------------------------------------------------- frames, clips, waveform

def test_frame_and_annotated(proj):
    status, n = jreq(proj, "POST", "/api/frame", {"note_id": "n_0001", "scene": "s01_a", "t": 1.0, "source": "final"})
    assert status == 200 and n["frame"] == "frames/n_0001.png"
    png = proj["pp"].review / "frames" / "n_0001.png"
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert req(proj, "GET", "/media/frames/n_0001.png")[0] == 200
    status, n = jreq(proj, "POST", "/api/frame", {"note_id": "n_0001", "t": 0.5, "source": "full"})
    assert status == 200
    assert jreq(proj, "POST", "/api/frame", {"note_id": "n_0404", "scene": "s01_a", "t": 1.0})[0] == 404
    assert jreq(proj, "POST", "/api/frame", {"note_id": "n_0001", "scene": "s01_a", "t": -1})[0] == 400

    good = "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode()
    boxes = [{"kind": "rect", "x0": 0.1, "y0": 0.2, "x1": 0.4, "y1": 0.5}]
    status, n = jreq(proj, "POST", "/api/frame/n_0001/annotated", {"png": good, "boxes": boxes})
    assert status == 200 and n["boxes"] == boxes and n["frame"] == "frames/n_0001.png"
    assert (proj["pp"].review / "frames" / "n_0001.annotated.png").exists()
    assert load_review(proj["src"])[0].boxes == boxes
    bad = "data:image/png;base64," + base64.b64encode(b"GIF89a not a png").decode()
    assert jreq(proj, "POST", "/api/frame/n_0001/annotated", {"png": bad, "boxes": []})[0] == 400
    assert jreq(proj, "POST", "/api/frame/n_0001/annotated", {"png": "data:image/png;base64,@@@", "boxes": []})[0] == 400
    huge = json.dumps({"png": "data:image/png;base64," + "A" * (5 * 1024 * 1024 + 10), "boxes": []}).encode()
    status, _, body = req(proj, "POST", "/api/frame/n_0001/annotated", raw=huge)
    assert status == 413 and b"error" in body


def test_clip_is_frame_exact(proj):
    status, h, body = req(proj, "GET", "/clip/s01_a?a=0.5&b=1.5")
    assert status == 200 and h["Content-Type"] == "video/mp4" and h["Accept-Ranges"] == "bytes"
    clips = list((proj["pp"].review / "clips").glob("*.mp4"))
    assert len(clips) == 1
    assert abs(float(ffprobe(clips[0], "stream=duration")) - 1.0) <= 1 / FPS + 1e-3
    assert int(ffprobe(clips[0], "stream=nb_frames")) == 30
    status, h, part = req(proj, "GET", "/clip/s01_a?a=0.5&b=1.5", headers={"Range": "bytes=0-99"})
    assert status == 206 and part == body[:100]
    assert len(list((proj["pp"].review / "clips").glob("*.mp4"))) == 1   # cached
    assert req(proj, "GET", "/clip/s02_b?a=0&b=0.5")[0] == 200          # check-render fallback
    for q in ("a=1&b=1", "a=-1&b=1", "a=0&b=9", "a=x&b=1", ""):
        assert req(proj, "GET", f"/clip/s01_a?{q}")[0] == 400, q
    assert req(proj, "GET", "/clip/nope?a=0&b=1")[0] == 404


def test_waveform(proj):
    status, w = jreq(proj, "GET", "/api/waveform/s01_a")
    assert status == 200 and w["rate"] == 200 and abs(w["duration"] - 2.0) < 0.1
    assert abs(len(w["peaks"]) - 400) <= 10 and max(w["peaks"]) == 1.0 and min(w["peaks"]) >= 0  # AAC pads a little
    assert abs(len(w["peaks"]) - w["duration"] * 200) <= 1
    assert list((proj["pp"].review / "waveform").glob("s01_a-*.json"))
    assert jreq(proj, "GET", "/api/waveform/s01_a") == (200, w)  # cached


def test_waveform_without_audio(proj):
    silent = proj["pp"].build / "s02_b" / "media" / "s02_b.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=30:duration=1",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(silent)], check=True)
    status, w = jreq(proj, "GET", "/api/waveform/s02_b")
    assert status == 200 and w["peaks"] == [] and w["duration"] > 0


def test_dropped_connection_is_quiet(capsys):
    """A browser resetting a kept-alive connection (video seek, reload) must not print a traceback."""
    try:
        raise ConnectionResetError(104, "Connection reset by peer")
    except ConnectionResetError:
        QuietServer.handle_error(None, None, ("127.0.0.1", 1))
    assert capsys.readouterr().err == ""
