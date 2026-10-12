"""Folder settings: layering, per-project files, relative paths, the 'project' value, CLI flags."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from studio import config  # noqa: E402
from studio.config import Config, parse_env_file  # noqa: E402


@pytest.fixture
def home(tmp_path, monkeypatch):
    """Fake repo + global config location, and no STUDIO_* variables from the real environment."""
    repo = tmp_path / "repo"
    (repo / "projects" / "demo").mkdir(parents=True)
    monkeypatch.setattr(config, "REPO", repo)
    monkeypatch.setenv("STUDIO_CONFIG", str(tmp_path / "global.env"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    for k in config.KEYS:
        monkeypatch.delenv(config.env_name(k), raising=False)
    monkeypatch.delenv("STUDIO_KOKORO_DIR", raising=False)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_defaults_keep_everything_in_the_project(home):
    c = Config()
    p = c.project("demo")
    src = home / "repo" / "projects" / "demo"
    assert p.src == src and p.work == src and p.build == src / "build"
    assert p.video == src / "out" / "demo.mp4"
    assert c.kokoro_dir == home / "cache" / "manim-studio" / "kokoro"
    assert c.settings["work_dir"].source == "default"


def test_layers_global_repo_env_project_cli(home, monkeypatch):
    (home / "global.env").write_text("STUDIO_WORK_DIR=g-work\nSTUDIO_OUT_DIR=g-out\nSTUDIO_CACHE_DIR=g-cache\n")
    assert Config().project("demo").work == home / "g-work" / "demo"  # relative to the global file's folder

    (home / "repo" / ".env").write_text("export STUDIO_OUT_DIR='~/videos'  # quoted, with export\nOTHER_TOOL=x\n")
    p = Config().project("demo")
    assert p.out == Path("~/videos").expanduser().resolve() / "demo" and p.video.name == "demo.mp4"
    assert Config().cache_dir == home / "g-cache"                       # untouched keys fall through

    monkeypatch.setenv("STUDIO_WORK_DIR", "env-work")
    assert Config().project("demo").work == home / "env-work" / "demo"  # env beats files, relative to cwd

    (home / "repo" / "projects" / "demo" / "studio.env").write_text("STUDIO_WORK_DIR=project\n")
    p = Config().project("demo")
    assert p.work == p.src and "project file" in p.settings["work_dir"].source

    p = Config({"work_dir": str(home / "cli-work"), "out_dir": "project"}).project("demo")
    assert p.work == home / "cli-work" / "demo" and p.out == p.src / "out"


def test_project_file_cannot_move_projects_or_cache(home):
    (home / "repo" / "projects" / "demo" / "studio.env").write_text("STUDIO_PROJECTS_DIR=/elsewhere\n")
    c = Config()
    c.project("demo")
    assert c.projects_dir == home / "repo" / "projects"
    assert any("can't be set per project" in w for w in c.warnings)


def test_projects_dir_moves_sources(home):
    (home / "repo" / ".env").write_text("STUDIO_PROJECTS_DIR=$HOME_FOR_TEST/my-projects\n")
    import os
    os.environ["HOME_FOR_TEST"] = str(home)
    try:
        assert Config().project("demo").src == home / "my-projects" / "demo"
    finally:
        del os.environ["HOME_FOR_TEST"]


def test_parser_warns_on_typos_and_ignores_other_keys(tmp_path):
    f = tmp_path / "x.env"
    f.write_text("# comment\n\nSTUDIO_WORKDIR=x\nNOT_OURS=1\ngarbage line\nSTUDIO_OUT_DIR=\"a b\"\n")
    values, warnings = parse_env_file(f)
    assert values == {"STUDIO_OUT_DIR": "a b"}
    assert any("unknown setting STUDIO_WORKDIR" in w for w in warnings)
    assert any("expected KEY=VALUE" in w for w in warnings)


def test_stitch_speed_layers_and_validation(home, monkeypatch):
    assert Config().stitch_speed == "auto"
    (home / "repo" / ".env").write_text("STUDIO_STITCH_SPEED=safe\n")
    assert Config().stitch_speed == "safe"
    (home / "repo" / "projects" / "demo" / "studio.env").write_text("STUDIO_STITCH_SPEED=max\n")
    c = Config()
    c.project("demo")
    assert c.stitch_speed == "safe" and any("can't be set per project" in w for w in c.warnings)
    assert Config({"stitch_speed": "low"}).stitch_speed == "low"
    monkeypatch.setenv("STUDIO_STITCH_SPEED", "turbo")
    c = Config()
    assert c.stitch_speed == "auto" and any("'turbo'" in w for w in c.warnings)
