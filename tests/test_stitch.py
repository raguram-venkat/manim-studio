"""Stitch planning (no ffmpeg): pieces, crossfade fallback, scene starts, speed levels."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from studio import stitch  # noqa: E402


def _probes(*durations, fps="30/1", audio=True):
    return [{"duration": d, "audio": audio, "fps": fps, "width": 1920, "height": 1080} for d in durations]


def test_plan_pieces_and_starts():
    finals = [Path(f"s{i}.mp4") for i in range(4)]
    # s0 fades in from black, s1 hard cut, s2 and s3 crossfade in
    pl = stitch.plan(finals, _probes(4, 4, 4, 4), [True, False, True, True], 0.5)
    assert [p.label for p in pl.pieces] == ["body00", "body01", "join01-02", "body02", "join02-03", "body03"]
    frames = {p.label: p.frames for p in pl.pieces}
    assert frames == {"body00": 120, "body01": 105, "join01-02": 15, "body02": 90, "join02-03": 15, "body03": 105}
    assert pl.pieces[0].fade_in == 0.5 and all(not p.fade_in for p in pl.pieces[1:])
    assert pl.starts == [0.0, 4.0, 7.5, 11.0]           # a crossfaded scene starts where its fade starts
    assert pl.total == 15.0 and sum(p.frames for p in pl.pieces) == 450
    join = pl.pieces[2]
    assert [(c.path.name, c.first, c.last) for c in join.clips] == [("s1.mp4", 105, 120), ("s2.mp4", 0, 15)]


def test_plan_falls_back_to_cut_when_a_scene_is_too_short():
    pl = stitch.plan([Path("a"), Path("b"), Path("c")], _probes(4, 0.8, 4), [True, True, True], 0.5)
    # b (24 frames) can't feed two 15-frame crossfades: the second join becomes a cut
    assert [p.label for p in pl.pieces] == ["body00", "join00-01", "body01", "body02"]
    assert pl.total == 4 + 0.8 + 4 - 0.5


def test_speed_levels(monkeypatch):
    monkeypatch.setattr(stitch, "_usable_cores", lambda: [0, 1, 2, 3, 4, 5, 6, 7])
    monkeypatch.setattr(stitch, "_mem_available_mb", lambda: 3000)  # a 7 GB laptop with VS Code open
    fps = Fraction(60)
    low = stitch.choose_speed("low", 1920, 1080, fps, 50)
    safe = stitch.choose_speed("safe", 1920, 1080, fps, 50)
    auto = stitch.choose_speed("auto", 1920, 1080, fps, 50)
    top = stitch.choose_speed("max", 1920, 1080, fps, 50)
    assert (low.jobs, len(low.cores), low.low_priority) == (1, 1, True)
    assert (safe.jobs, len(safe.cores), safe.low_priority) == (1, 2, True)
    per_job = stitch.job_mb(1920, 1080)
    assert auto.jobs == max(1, 1500 // per_job) and len(auto.cores) == 7 and auto.low_priority
    assert top.jobs == max(1, 2400 // per_job) and len(top.cores) == 8 and not top.low_priority
    monkeypatch.setattr(stitch, "_mem_available_mb", lambda: 64000)  # big desktop: cores are the limit
    assert stitch.choose_speed("auto", 1920, 1080, fps, 50).jobs == 3
    assert stitch.choose_speed("max", 1920, 1080, fps, 50).jobs == 4
    assert stitch.choose_speed("max", 1920, 1080, fps, 2).jobs == 2   # never more jobs than pieces


def _clip(path: Path, video_s: float, audio_s: float | None, hz: int = 440):
    import subprocess
    args = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size=160x90:rate=30:duration={video_s}"]
    if audio_s:
        args += ["-f", "lavfi", "-i", f"sine=frequency={hz}:sample_rate=44100:duration={audio_s}", "-c:a", "aac"]
    subprocess.run(args + ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(path)], check=True)


def test_stitch_is_frame_exact_when_audio_runs_long(tmp_path):
    """Narrated renders can carry audio a bit longer than the video; the output must still follow the video."""
    import json
    import shutil
    import subprocess

    import pytest
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg missing")
    finals = [tmp_path / "a.mp4", tmp_path / "b.mp4", tmp_path / "c.mp4"]
    _clip(finals[0], 2, 2.08)
    _clip(finals[1], 2, None)          # silent scene
    _clip(finals[2], 2, 2.05, hz=660)
    probes = [stitch.probe(f) for f in finals]
    assert probes[0]["frames"] == 60 and probes[0]["duration"] == 2.0
    pl = stitch.plan(finals, probes, [True, False, True], 0.5)
    speed = stitch.Speed("safe", 1, [0], True)
    ok, err = stitch.stitch(pl, tmp_path / "out.mp4", tmp_path / "cache", speed, log=lambda m: None)
    assert ok, err
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,nb_frames,duration",
                                      "-of", "json", str(tmp_path / "out.mp4")], capture_output=True, text=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert int(v["nb_frames"]) == 6 * 30 - 15 == round(pl.total * 30)
    assert abs(float(a["duration"]) - float(v["duration"])) < 0.03
