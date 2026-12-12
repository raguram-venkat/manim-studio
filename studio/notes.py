"""review.yaml helpers for the review server: read/write with the comment header kept, note ids, time ranges.

Pure functions, no HTTP. `schema.load_review` stays the validating loader for the CLI.
"""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path

import yaml

NOTE_FIELDS = ("id", "scene", "at", "anim", "type", "priority", "frame", "boxes", "note", "status", "reply")
ALWAYS_WRITTEN = ("status", "reply")  # written even when empty, like hand-written files
ID_RE = re.compile(r"^n_(\d+)$")
_NUM = r"(\d+(?:\.\d+)?)"
AT_RE = re.compile(rf"^(?:at\s*)?{_NUM}\s*s?(?:\s*[-–—]\s*{_NUM}\s*s?)?$", re.I)
ANIM_RE = re.compile(r"^anims?\s*(\d+)(?:\s*[-–—]\s*(\d+))?$", re.I)


def load(path: Path) -> tuple[str, dict]:
    """(header, data): header = leading comment/blank lines, kept verbatim; data['notes'] is always a list."""
    text = Path(path).read_text(encoding="utf-8") if Path(path).exists() else ""
    header = []
    for line in text.splitlines(keepends=True):
        if line.strip() and not line.lstrip().startswith("#"):
            break
        header.append(line)
    data = yaml.safe_load(text) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top level must be a mapping")
    if data.get("notes") is None:
        data["notes"] = []
    return "".join(header), data


def clean(note: dict) -> dict:
    """Known fields in NOTE_FIELDS order, empty optional ones dropped; unknown keys kept at the end."""
    out = {}
    for k in NOTE_FIELDS:
        v = note.get(k)
        if k in ALWAYS_WRITTEN:
            out[k] = "" if v is None else v
        elif v not in (None, "", [], {}):
            out[k] = v
    out.update({k: v for k, v in note.items() if k not in NOTE_FIELDS})
    return out


def save(path: Path, header: str, data: dict) -> None:
    """Atomic write: temp file in the same folder, then os.replace. Header is written back unchanged."""
    path = Path(path)
    data = dict(data)
    data["notes"] = [clean(n) if isinstance(n, dict) else n for n in data.get("notes") or []]
    body = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000)
    if header and not header.endswith("\n"):
        header += "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(header + body)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def ensure_ids(notes: list) -> bool:
    """Give every note without an id the next free `n_0001`-style id. Returns True if any was added."""
    nums = [int(m.group(1)) for n in notes if isinstance(n, dict) for m in [ID_RE.match(str(n.get("id", "")))] if m]
    nxt, changed = max(nums, default=0) + 1, False
    for n in notes:
        if isinstance(n, dict) and not n.get("id"):
            n["id"] = f"n_{nxt:04d}"
            nxt, changed = nxt + 1, True
    return changed


def parse_at(s) -> tuple[float, float] | None:
    """'3.2-5.8s', '3.2s', '3.2 - 5.8', '5.8-3.2' -> (a, b) seconds; None for 'anim 7', 'beat 2' or garbage."""
    m = AT_RE.match(str(s or "").strip())
    if not m:
        return None
    a = float(m.group(1))
    b = float(m.group(2)) if m.group(2) is not None else a
    return (a, b) if a <= b else (b, a)


def format_at(a: float, b: float) -> str:
    return f"{a:.2f}s" if abs(a - b) < 1e-9 else f"{a:.2f}-{b:.2f}s"


def anim_label(ns: list[int]) -> str:
    if not ns:
        return ""
    return str(ns[0]) if min(ns) == max(ns) else f"{min(ns)}-{max(ns)}"


def anim_overlap(anims: list[dict], a: float, b: float) -> str:
    """Animation numbers overlapping [a, b): '7-9', '7' or ''. a == b -> the animation containing a."""
    if a == b:
        ns = [e["n"] for e in anims if e["start"] <= a < e["end"]]
    else:
        ns = [e["n"] for e in anims if e["start"] < b and e["end"] > a]
    return anim_label(ns)


def derive_anim(at, anims: list[dict]) -> str:
    """`anim` for a note: from a time range, or copied from 'anim 7' / 'anim 7-9'."""
    r = parse_at(at)
    if r:
        return anim_overlap(anims, *r)
    m = ANIM_RE.match(str(at or "").strip())
    if m:
        return anim_label([int(x) for x in m.groups() if x is not None])
    return ""


def to_markdown(slug: str, notes: list[dict], scene_order: list[str] | None = None) -> str:
    """Open notes as Markdown, grouped by scene ('all' first, then storyboard order)."""
    open_notes = [n for n in notes if isinstance(n, dict) and (n.get("status") or "open") == "open"]
    order = ["all", *(scene_order or [])]
    scenes = sorted({str(n.get("scene")) for n in open_notes},
                    key=lambda s: (order.index(s) if s in order else len(order), s))
    lines = [f"# Open review notes: {slug}", "", f"{len(open_notes)} open note(s).", ""]
    for scene in scenes:
        lines += [f"## {scene}", ""]
        for n in (n for n in open_notes if str(n.get("scene")) == scene):
            meta = [f"`{n['at']}`" if n.get("at") else "", f"anim {n['anim']}" if n.get("anim") else "",
                    n.get("type") or "", n.get("priority") or "", n.get("id") or ""]
            meta = " · ".join(m for m in meta if m)
            text = " ".join(str(n.get("note", "")).split())
            lines.append(f"- {f'[{meta}] ' if meta else ''}{text}")
            if n.get("frame"):
                lines.append(f"  - frame: {n['frame']}")
        lines.append("")
    return "\n".join(lines)


_SRT_TS = re.compile(r"(\d{1,2}:\d{2}:\d{2}),(\d{3})")


def srt_to_vtt(text: str) -> str:
    text = text.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")
    return "WEBVTT\n\n" + _SRT_TS.sub(r"\1.\2", text).strip() + "\n"
