"""Unit tests for studio/notes.py and the backward-compatible review.yaml schema."""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from studio import notes as N  # noqa: E402
from studio.schema import StoryboardError, load_review  # noqa: E402

OLD = textwrap.dedent("""\
    # Review notes: header line one
    #   status  open -> done

    notes:
      - scene: s01
        at: "5-9s"
        note: "Make the dot bigger."
        status: open
      - scene: all
        note: "Louder voice."
        status: done
        reply: "raised volume"
""")


@pytest.mark.parametrize("s,want", [
    ("3.2-5.8s", (3.2, 5.8)), ("3.2s", (3.2, 3.2)), ("3.2 - 5.8", (3.2, 5.8)), ("5.8-3.2s", (3.2, 5.8)),
    ("3.2s-5.8s", (3.2, 5.8)), ("At 7s", (7.0, 7.0)), ("at 5 s", (5.0, 5.0)), ("at 3-4s", (3.0, 4.0)), ("3.2 – 5.8", (3.2, 5.8)), (" 4 ", (4.0, 4.0)), ("0-1.5s", (0.0, 1.5)),
    ("anim 7", None), ("beat 2", None), ("", None), (None, None), ("abc", None), ("-3-4", None), ("3..4", None),
])
def test_parse_at(s, want):
    assert N.parse_at(s) == want


def test_format_at():
    assert N.format_at(3.2, 5.8) == "3.20-5.80s"
    assert N.format_at(3.2, 3.2) == "3.20s"


ANIMS = [{"n": 0, "kind": "play", "start": 0.0, "end": 1.0}, {"n": 1, "kind": "wait", "start": 1.0, "end": 2.5},
         {"n": 2, "kind": "play", "start": 2.5, "end": 3.0}, {"n": 3, "kind": "wait", "start": 3.0, "end": 5.0}]


@pytest.mark.parametrize("a,b,want", [
    (0.0, 0.5, "0"), (0.5, 2.6, "0-2"), (1.0, 2.5, "1"),   # half-open: touching boundaries don't count
    (2.5, 2.5, "2"), (1.0, 1.0, "1"), (0.0, 5.0, "0-3"), (6.0, 7.0, ""), (5.0, 5.0, ""),
])
def test_anim_overlap(a, b, want):
    assert N.anim_overlap(ANIMS, a, b) == want


def test_derive_anim():
    assert N.derive_anim("0.5-2.6s", ANIMS) == "0-2"
    assert N.derive_anim("anim 7", ANIMS) == "7"
    assert N.derive_anim("anim 7-9", ANIMS) == "7-9"
    assert N.derive_anim("beat 2", ANIMS) == ""


def test_ensure_ids():
    notes = [{"note": "a"}, {"id": "n_0007", "note": "b"}, {"note": "c"}, "junk"]
    assert N.ensure_ids(notes)
    assert [n["id"] for n in notes[:3]] == ["n_0008", "n_0007", "n_0009"]
    assert not N.ensure_ids(notes)
    fresh = [{"note": "x"}]
    N.ensure_ids(fresh)
    assert fresh[0]["id"] == "n_0001"


def test_load_save_keeps_header_unknown_keys_and_order(tmp_path):
    p = tmp_path / "review.yaml"
    p.write_text("# keep me\n#   and me\n\nreviewer: ann\nnotes:\n  - {scene: s01, note: hi, status: open, extra: 1}\n")
    header, data = N.load(p)
    assert header == "# keep me\n#   and me\n\n"
    N.ensure_ids(data["notes"])
    data["notes"][0]["at"] = "1.00-2.00s"
    N.save(p, header, data)
    text = p.read_text()
    assert text.startswith("# keep me\n#   and me\n\nreviewer: ann\nnotes:\n")
    back = yaml.safe_load(text)
    assert list(back) == ["reviewer", "notes"]
    assert list(back["notes"][0]) == ["id", "scene", "at", "note", "status", "reply", "extra"]
    assert [x.name for x in tmp_path.iterdir()] == ["review.yaml"]  # no temp file left behind


def test_template_loads_with_empty_notes():
    header, data = N.load(REPO / "templates/review.yaml")
    assert header.startswith("# Review notes") and data["notes"] == []


def test_old_file_loads_and_gets_ids(tmp_path):
    (tmp_path / "review.yaml").write_text(OLD)
    old = load_review(tmp_path)
    assert [n.scene for n in old] == ["s01", "all"] and old[0].id == "" and old[0].boxes == []
    header, data = N.load(tmp_path / "review.yaml")
    N.ensure_ids(data["notes"])
    N.save(tmp_path / "review.yaml", header, data)
    assert (tmp_path / "review.yaml").read_text().startswith("# Review notes: header line one\n#   status")
    new = load_review(tmp_path)
    assert [n.id for n in new] == ["n_0001", "n_0002"] and new[1].reply == "raised volume"


def test_schema_validates_new_fields(tmp_path):
    (tmp_path / "review.yaml").write_text(textwrap.dedent("""\
        signed_off: [s01]
        notes:
          - {id: n_0001, scene: s01, note: ok, type: timing, priority: must, anim: "1-2",
             frame: frames/n_0001.png, boxes: [{kind: rect, x0: 0.1, y0: 0.1, x1: 0.5, y1: 0.5}]}
    """))
    n = load_review(tmp_path)[0]
    assert (n.type, n.priority, n.anim, n.frame, n.boxes[0]["kind"]) == ("timing", "must", "1-2", "frames/n_0001.png", "rect")
    (tmp_path / "review.yaml").write_text(
        "notes:\n  - {scene: s01, note: x, type: vibes, priority: maybe, boxes: [{kind: circle}]}\n")
    with pytest.raises(StoryboardError) as e:
        load_review(tmp_path)
    msg = "\n".join(e.value.errors)
    assert "type" in msg and "priority" in msg and "boxes" in msg


def test_to_markdown_only_open_and_grouped():
    notes = [{"id": "n_0001", "scene": "s02", "at": "1.00-2.00s", "anim": "3", "type": "timing", "priority": "must",
              "note": "late", "status": "open"},
             {"id": "n_0002", "scene": "s01", "note": "closed one", "status": "done"},
             {"id": "n_0003", "scene": "all", "note": "global", "status": "open"}]
    md = N.to_markdown("demo", notes, ["s01", "s02"])
    assert "closed one" not in md and "late" in md and "global" in md
    assert md.index("## all") < md.index("## s02")
    assert "anim 3" in md and "timing" in md and "must" in md and "`1.00-2.00s`" in md


def test_srt_to_vtt():
    vtt = N.srt_to_vtt("﻿1\r\n00:00:01,000 --> 00:00:02,500\r\nHello\r\n\r\n2\r\n00:00:03,000 --> 00:00:04,000\r\nBye\r\n")
    assert vtt.startswith("WEBVTT\n\n")
    assert "00:00:01.000 --> 00:00:02.500" in vtt and "," not in vtt and "\r" not in vtt

