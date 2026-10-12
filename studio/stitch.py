"""Join final scene renders into one video with flat memory use, at a chosen speed.

Old approach: one ffmpeg run with every scene as an input and one long xfade/concat filter chain. ffmpeg decodes all
inputs at once and queues raw frames until the chain reaches them, so memory grew with the video (13+ GB for a
5-minute 1080p60 video).

Here the timeline is cut into pieces that each need at most two scenes:
  body i       scene i minus the parts that belong to a crossfade
  join i-1>i   the last `fade` seconds of scene i-1 crossfaded into the first `fade` seconds of scene i
Each piece is encoded on its own (H.264 + PCM in .mov), cached by a hash of its inputs, and the pieces are joined with
the concat demuxer: video stream-copied (still exactly one encode), audio encoded to AAC once. Memory per piece is
constant, so the length of the video no longer matters.

Speed levels only change scheduling (parallel pieces, CPU cores, OS priority), never encoder settings: x264's thread
count is pinned, so every level writes byte-identical output.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

# Encoder settings are part of every piece's cache key. Changing them re-encodes all pieces.
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-x264-params", "threads=4"]  # pinned: x264 output depends on its thread count, not on our speed level
PCM = ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
PIECE_VERSION = 1
AUDIO_RATE = 48000

# Memory model for one piece encode, calibrated on 1080p60 with the settings above (see the PR for measurements):
# a fixed part (ffmpeg, x264, decoder) plus frames in flight (lookahead + frame threads + decoder references).
JOB_BASE_MB = 120
JOB_FRAMES_IN_FLIGHT = 150


@dataclass
class Clip:
    path: Path
    has_audio: bool
    first: int  # first frame (inclusive)
    last: int   # last frame (exclusive)


@dataclass
class Piece:
    label: str
    clips: list[Clip]          # one clip (body) or two (crossfade join)
    frames: int
    fade_in: float = 0.0       # seconds of fade from black (first scene with transition_in: fade)
    file: Path | None = None
    key: str = ""


@dataclass
class Speed:
    level: str
    jobs: int
    cores: list[int]
    low_priority: bool
    note: str = ""


@dataclass
class Plan:
    pieces: list[Piece]
    starts: list[float]        # where each scene begins in the output (seconds), for the .srt
    total: float
    fps: Fraction
    width: int = 0
    height: int = 0
    stats: dict = field(default_factory=dict)


def probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration:stream=codec_type,r_frame_rate,width,height,nb_frames,duration", "-of", "json", str(path)],
                         capture_output=True, text=True)
    d = json.loads(out.stdout or "{}")
    streams = d.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    # length = the VIDEO stream: AAC padding can make the audio (and so the container) a few ms longer
    vdur = float(v.get("duration") or d.get("format", {}).get("duration", 0))
    return {"duration": vdur, "frames": int(v.get("nb_frames") or 0),
            "audio": any(s.get("codec_type") == "audio" for s in streams),
            "fps": v.get("r_frame_rate", "30/1"), "width": int(v.get("width", 0)), "height": int(v.get("height", 0))}


def plan(finals: list[Path], probes: list[dict], fades_in: list[bool], fade_seconds: float) -> Plan:
    """Cut the timeline into pieces. fades_in[i]: scene i's transition_in is 'fade'."""
    fps = Fraction(probes[0]["fps"])
    frames = [max(1, p.get("frames") or round(p["duration"] * fps)) for p in probes]
    fs = max(1, round(fade_seconds * fps))
    n = len(finals)
    xf = [False] * n  # xf[i]: crossfade between scene i-1 and scene i
    for i in range(1, n):
        prev_left = frames[i - 1] - (fs if xf[i - 1] else 0)  # what scene i-1 has left after its own incoming fade
        xf[i] = fades_in[i] and prev_left > fs and frames[i] > fs
    pieces, starts, pos = [], [], 0
    for i in range(n):
        a = probes[i]["audio"]
        if xf[i]:
            pa = probes[i - 1]["audio"]
            starts.append(pos / fps)
            pieces.append(Piece(f"join{i - 1:02d}-{i:02d}", [Clip(finals[i - 1], pa, frames[i - 1] - fs, frames[i - 1]),
                                                               Clip(finals[i], a, 0, fs)], fs))
            pos += fs
        else:
            starts.append(pos / fps)
        first = fs if xf[i] else 0
        last = frames[i] - (fs if i + 1 < n and xf[i + 1] else 0)
        if last > first:
            pieces.append(Piece(f"body{i:02d}", [Clip(finals[i], a, first, last)], last - first,
                                fade_in=fade_seconds if i == 0 and fades_in[0] else 0.0))
            pos += last - first
    return Plan(pieces, [float(s) for s in starts], float(pos / fps), fps,
                probes[0]["width"], probes[0]["height"])


# ---------------------------------------------------------------- speed levels

def _mem_available_mb() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except OSError:
        pass
    try:
        return os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 2**20
    except (ValueError, OSError, AttributeError):
        return None


def _usable_cores() -> list[int]:
    try:
        return sorted(os.sched_getaffinity(0))
    except AttributeError:
        return list(range(os.cpu_count() or 1))


def job_mb(width: int, height: int) -> int:
    return JOB_BASE_MB + JOB_FRAMES_IN_FLIGHT * width * height * 3 // 2 // 2**20


def choose_speed(level: str, width: int, height: int, fps: Fraction, n_pieces: int) -> Speed:
    cores, free = _usable_cores(), _mem_available_mb()
    per_job = job_mb(width, height)
    env = f"{len(cores)} cores, {f'{free / 1024:.1f} GB free' if free is not None else 'free RAM unknown'}, " \
          f"{width}x{height}@{float(fps):g}, ~{per_job} MB per job"
    if level == "low":
        return Speed(level, 1, cores[:1], True, env)
    if level == "safe":
        return Speed(level, 1, cores[:2], True, env)
    share = 0.8 if level == "max" else 0.5
    by_mem = max(1, int(free * share) // per_job) if free is not None else 1
    if level == "max":
        use = cores
        jobs = max(1, len(use) // 2)
    else:  # auto: leave one core free for you, low priority
        use = cores[:-1] if len(cores) > 1 else cores
        jobs = max(1, len(use) // 2)
    jobs = max(1, min(jobs, by_mem, n_pieces))
    return Speed(level, jobs, use, level != "max", env)


def _launcher(speed: Speed) -> list[str]:
    """OS-level throttles: they change how fast ffmpeg runs, never what it writes."""
    pre = []
    if speed.low_priority and shutil.which("nice"):
        pre += ["nice", "-n", "10"]
    if shutil.which("taskset") and speed.cores and len(speed.cores) < len(_usable_cores()):
        pre += ["taskset", "-c", ",".join(map(str, speed.cores))]
    return pre


# ---------------------------------------------------------------- encoding

def _piece_args(p: Piece, fps: Fraction, threads: int) -> tuple[list[str], list[str]]:
    """(inputs, filter/encode args) for one piece. Frame-exact via trim on frame numbers after fps normalization."""
    inputs: list[str] = []
    filters: list[str] = []
    for c in p.clips:
        inputs += ["-threads", str(threads), "-i", str(c.path)]
    n_in = len(p.clips)
    for k, c in enumerate(p.clips):
        dur = Fraction(c.last - c.first) / fps
        t0 = Fraction(c.first) / fps
        v = (f"[{k}:v]fps={fps},format=yuv420p,trim=start_frame={c.first}:end_frame={c.last},"
             f"setpts=PTS-STARTPTS,settb=AVTB")
        if c.has_audio:
            a = (f"[{k}:a]aresample={AUDIO_RATE},aformat=sample_fmts=s16:channel_layouts=stereo,"
                 f"atrim=start={float(t0):.6f},asetpts=PTS-STARTPTS,apad,atrim=end_sample={round(dur * AUDIO_RATE)}")
        else:
            inputs += ["-f", "lavfi", "-i", f"anullsrc=r={AUDIO_RATE}:cl=stereo"]
            a = f"[{n_in}:a]aformat=sample_fmts=s16:channel_layouts=stereo,atrim=end_sample={round(dur * AUDIO_RATE)}"
            n_in += 1
        if p.fade_in:
            v += f",fade=t=in:st=0:d={p.fade_in:g}"
            a += f",afade=t=in:st=0:d={p.fade_in:g}"
        filters += [f"{v}[v{k}]", f"{a}[a{k}]"]
    if len(p.clips) == 2:
        d = float(Fraction(p.frames) / fps)
        filters += [f"[v0][v1]xfade=transition=fade:duration={d:.6f}:offset=0,trim=end_frame={p.frames}[v]",
                    f"[a0][a1]acrossfade=d={d:.6f},atrim=end_sample={round(Fraction(p.frames) / fps * AUDIO_RATE)}[a]"]
        vout, aout = "[v]", "[a]"
    else:
        vout, aout = "[v0]", "[a0]"
    out = ["-filter_complex", ";".join(filters), "-filter_complex_threads", str(threads),
           "-map", vout, "-map", aout, "-r", str(fps), *X264, *PCM, "-frames:v", str(p.frames)]
    return inputs, out


def _key(p: Piece, fps: Fraction) -> str:
    _, out = _piece_args(p, fps, 1)  # thread counts excluded: they don't change the output
    ident = {"v": PIECE_VERSION, "args": out,
             "clips": [[str(c.path.resolve()), c.path.stat().st_size, c.path.stat().st_mtime_ns, c.has_audio]
                       for c in p.clips]}
    return hashlib.sha1(json.dumps(ident, sort_keys=True).encode()).hexdigest()[:12]


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def stitch(pl: Plan, target: Path, cache: Path, speed: Speed, log=print) -> tuple[bool, str]:
    """Encode missing pieces, then concat into target (.mp4). Returns (ok, message)."""
    cache.mkdir(parents=True, exist_ok=True)
    for p in pl.pieces:
        p.key = _key(p, pl.fps)
        p.file = cache / f"{p.label}-{p.key}.mov"
    todo = [p for p in pl.pieces if not p.file.exists()]
    pre = _launcher(speed)
    threads = max(1, len(speed.cores) // speed.jobs)
    log(f"speed {speed.level}: {speed.jobs} job(s) x {threads} core(s), "
        f"{'low' if speed.low_priority else 'normal'} priority ({speed.note})")
    log(f"pieces: {len(pl.pieces)} total, {len(pl.pieces) - len(todo)} cached, {len(todo)} to encode")
    lock, done, errors = threading.Lock(), [0], []

    def encode(p: Piece):
        if errors:
            return
        inputs, out = _piece_args(p, pl.fps, threads)
        tmp = p.file.with_suffix(".part.mov")
        r = _run([*pre, "ffmpeg", "-y", "-nostdin", "-loglevel", "error", *inputs, *out, str(tmp)])
        with lock:
            done[0] += 1
            if r.returncode != 0 or not tmp.exists():
                errors.append(f"{p.label}: {r.stderr.strip()[-1500:]}")
                tmp.unlink(missing_ok=True)
                return
            tmp.rename(p.file)
            log(f"     piece {done[0]}/{len(todo)}  {p.label}  {float(Fraction(p.frames) / pl.fps):.1f}s")

    if speed.jobs == 1:
        for p in todo:
            encode(p)
    else:
        with ThreadPoolExecutor(max_workers=speed.jobs) as ex:
            list(ex.map(encode, todo))
    if errors:
        return False, "\n".join(errors)

    lst = cache / "concat.txt"
    lst.write_text("".join(f"file '{str(p.file.resolve()).replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'\n"
                           for p in pl.pieces))
    tmp = target.with_name(target.stem + ".part" + target.suffix)
    r = _run([*pre, "ffmpeg", "-y", "-nostdin", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
              "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
              "-movflags", "+faststart", str(tmp)])
    if r.returncode != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        return False, r.stderr[-2000:]
    tmp.replace(target)
    keep = {p.file.name for p in pl.pieces} | {lst.name}
    for f in cache.iterdir():  # drop pieces no longer used (old versions of revised scenes)
        if f.name not in keep and f.suffix == ".mov":
            f.unlink(missing_ok=True)
    return True, ""
