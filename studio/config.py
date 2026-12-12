"""Where studio reads and writes files: layered settings in .env-style files.

Settings (all optional; `studio config [slug]` prints the effective values and where each came from):

  STUDIO_PROJECTS_DIR  folder holding the project folders            default: <repo>/projects
  STUDIO_WORK_DIR      regenerable heavy folders build/ final/ audio/ review/
                       "project" = inside each project folder (default); a path = <path>/<slug>/...
  STUDIO_OUT_DIR       finished <slug>.mp4 + <slug>.srt
                       "project" = <project>/out (default); a path = <path>/<slug>/<slug>.mp4
  STUDIO_CACHE_DIR     shared downloads (Kokoro voice model)         default: $XDG_CACHE_HOME/manim-studio
  STUDIO_STITCH_SPEED  low | safe | auto | max: how hard `studio stitch` may work this machine (same output at
                       every level, only the time changes)        default: auto

Layers, lowest to highest priority:

  1. defaults
  2. global file   $STUDIO_CONFIG, else $XDG_CONFIG_HOME/manim-studio/studio.env (~/.config/...)
  3. repo file     <repo>/.env                       (gitignored; see .env.example)
  4. environment   STUDIO_* variables
  5. project file  <projects dir>/<slug>/studio.env  (WORK_DIR and OUT_DIR only)
  6. CLI flags     --projects-dir --work-dir --out-dir (and `studio stitch --speed`)

Values expand ~ and $VARS. Relative paths are relative to the file that sets them (environment and CLI: the
current directory). Only STUDIO_* keys are read, so the same .env can hold other tools' variables.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KEYS = ("projects_dir", "work_dir", "out_dir", "cache_dir", "stitch_speed")
STITCH_SPEEDS = ("low", "safe", "auto", "max")
PROJECT_KEYS = ("work_dir", "out_dir")  # the only keys a project's studio.env may set
INSIDE_PROJECT = "project"               # WORK_DIR / OUT_DIR value meaning "inside the project folder"
PROJECT_FILE = "studio.env"


def env_name(key: str) -> str:
    return "STUDIO_" + key.upper()


def global_config_path() -> Path:
    if os.environ.get("STUDIO_CONFIG"):
        return Path(os.environ["STUDIO_CONFIG"]).expanduser()
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "manim-studio" / "studio.env"


def _default_cache() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(base) / "manim-studio"


def parse_env_file(path: Path) -> tuple[dict[str, str], list[str]]:
    """Read KEY=VALUE lines (optional `export `, quotes, # comments). Returns (STUDIO_* values, warnings)."""
    values, warnings = {}, []
    known = {env_name(k) for k in KEYS}
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        if "=" not in line:
            warnings.append(f"{path}:{n}: ignored (expected KEY=VALUE)")
            continue
        key, val = (s.strip() for s in line.split("=", 1))
        if val[:1] in ("'", '"') and val.find(val[0], 1) > 0:  # quoted, maybe followed by a # comment
            val = val[1:val.find(val[0], 1)]
        elif " #" in val:
            val = val.split(" #", 1)[0].rstrip()
        if not key.startswith("STUDIO_"):
            continue
        if key not in known:
            warnings.append(f"{path}:{n}: unknown setting {key} (known: {', '.join(sorted(known))})")
            continue
        values[key] = val
    return values, warnings


@dataclass
class Setting:
    raw: str      # value as written ("" = default)
    source: str   # which layer set it
    base: Path    # what a relative path is relative to


def _resolve(s: Setting) -> Path | str:
    if s.raw == INSIDE_PROJECT:
        return INSIDE_PROJECT
    p = Path(os.path.expandvars(os.path.expanduser(s.raw)))
    return (p if p.is_absolute() else s.base / p).resolve()


@dataclass
class ProjectPaths:
    slug: str
    src: Path    # script.md, storyboard.yaml, review.yaml, scenes/ (the files you and the agent edit)
    work: Path   # build/ final/ audio/ review/
    out: Path    # <slug>.mp4 + <slug>.srt
    settings: dict[str, Setting] = field(default_factory=dict)

    @property
    def build(self) -> Path:
        return self.work / "build"

    @property
    def final(self) -> Path:
        return self.work / "final"

    @property
    def audio(self) -> Path:
        return self.work / "audio"

    @property
    def review(self) -> Path:
        return self.work / "review"

    @property
    def video(self) -> Path:
        return self.out / f"{self.slug}.mp4"

    @property
    def srt(self) -> Path:
        return self.out / f"{self.slug}.srt"


class Config:
    """Resolve settings once per command. `cli` maps keys to flag values (None = flag not given)."""

    def __init__(self, cli: dict[str, str | None] | None = None):
        self.cli = {k: v for k, v in (cli or {}).items() if v}
        self.warnings: list[str] = []
        self.settings: dict[str, Setting] = {
            "projects_dir": Setting(str(REPO / "projects"), "default", REPO),
            "work_dir": Setting(INSIDE_PROJECT, "default", REPO),
            "out_dir": Setting(INSIDE_PROJECT, "default", REPO),
            "cache_dir": Setting(str(_default_cache()), "default", REPO),
            "stitch_speed": Setting("auto", "default", REPO),
        }
        self._apply_file(global_config_path(), "global file", KEYS)
        self._apply_file(REPO / ".env", "repo .env", KEYS)
        for k in KEYS:
            if os.environ.get(env_name(k)):
                self.settings[k] = Setting(os.environ[env_name(k)], f"env {env_name(k)}", Path.cwd())
        self._apply_cli(self.settings, ("projects_dir", "cache_dir", "stitch_speed"))

    def _apply_file(self, path: Path, label: str, allowed, into: dict | None = None):
        if not path.is_file():
            return
        values, warnings = parse_env_file(path)
        self.warnings += warnings
        into = self.settings if into is None else into
        for k in KEYS:
            name = env_name(k)
            if name not in values or not values[name]:
                continue
            if k not in allowed:
                self.warnings.append(f"{path}: {name} can't be set per project; ignored "
                                     f"(set it in the global file, repo .env or environment)")
                continue
            into[k] = Setting(values[name], f"{label} {path}", path.parent)

    def _apply_cli(self, settings: dict, keys):
        for k in keys:
            if k in self.cli:
                settings[k] = Setting(self.cli[k], f"--{k.replace('_', '-')}", Path.cwd())

    @property
    def projects_dir(self) -> Path:
        return _resolve(self.settings["projects_dir"])

    @property
    def cache_dir(self) -> Path:
        return _resolve(self.settings["cache_dir"])

    @property
    def stitch_speed(self) -> str:
        s = self.settings["stitch_speed"]
        if s.raw.lower() in STITCH_SPEEDS:
            return s.raw.lower()
        warning = f"STUDIO_STITCH_SPEED '{s.raw}' ({s.source}) is not one of {', '.join(STITCH_SPEEDS)}; using auto"
        if warning not in self.warnings:
            self.warnings.append(warning)
        return "auto"

    @property
    def kokoro_dir(self) -> Path:
        old = os.environ.get("STUDIO_KOKORO_DIR")  # kept for backward compatibility
        return Path(old).expanduser() if old else self.cache_dir / "kokoro"

    def project(self, slug: str) -> ProjectPaths:
        src = self.projects_dir / slug
        settings = dict(self.settings)
        self._apply_file(src / PROJECT_FILE, "project file", PROJECT_KEYS, into=settings)
        self._apply_cli(settings, PROJECT_KEYS)
        work, out = _resolve(settings["work_dir"]), _resolve(settings["out_dir"])
        return ProjectPaths(
            slug=slug,
            src=src,
            work=src if work == INSIDE_PROJECT else work / slug,
            out=src / "out" if out == INSIDE_PROJECT else out / slug,
            settings=settings,
        )
