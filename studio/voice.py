"""Narration audio: text -> cached .wav + duration.

Engines (set in storyboard `format.voice.engine`):
  kokoro  local neural TTS (kokoro-onnx, CPU). Best quality. Needs `pip install kokoro-onnx`
          and the model files (`studio fetch-voice`).
  espeak  espeak-ng from apt. Robotic but always installable; good for drafts.
  none    no audio; durations are estimated from word count so timing still works.

Clips are cached by (engine, voice, speed, text), so re-rendering a scene never
re-synthesizes unchanged lines. Changing one line only regenerates that line.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path

WORDS_PER_SEC = 2.6  # used by engine "none" and as a sanity reference
KOKORO_FILES = {
    "kokoro-v1.0.int8.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}


@dataclass
class Clip:
    text: str
    path: str | None  # None for engine "none"
    duration: float


class VoiceError(RuntimeError):
    pass


def settings_from_env() -> dict:
    return {
        "engine": os.environ.get("STUDIO_VOICE_ENGINE", "none"),
        "voice": os.environ.get("STUDIO_VOICE_NAME", "af_heart"),
        "speed": float(os.environ.get("STUDIO_VOICE_SPEED", "1.0")),
        "cache": Path(os.environ.get("STUDIO_AUDIO_DIR", ".studio-audio")),
    }


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def _estimate(text: str, speed: float) -> float:
    return round(len(text.split()) / (WORDS_PER_SEC * speed) + 0.3, 2)


_kokoro = None


def kokoro_dir() -> Path:
    """STUDIO_KOKORO_DIR (set by `studio` for render subprocesses), else <cache dir>/kokoro from the settings."""
    if os.environ.get("STUDIO_KOKORO_DIR"):
        return Path(os.environ["STUDIO_KOKORO_DIR"]).expanduser()
    from .config import Config

    return Config().kokoro_dir


def _kokoro_synth(text: str, voice: str, speed: float, out: Path):
    global _kokoro
    try:
        import numpy as np
        from kokoro_onnx import Kokoro
    except ImportError as e:
        raise VoiceError("engine 'kokoro' needs: pip install kokoro-onnx  (or use engine: espeak)") from e
    kdir = kokoro_dir()
    model, voices = kdir / "kokoro-v1.0.int8.onnx", kdir / "voices-v1.0.bin"
    if not model.exists() or not voices.exists():
        raise VoiceError(f"Kokoro model files missing in {kdir}; run: studio fetch-voice")
    if _kokoro is None:
        _kokoro = Kokoro(str(model), str(voices))
    samples, sr = _kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def _espeak_synth(text: str, speed: float, out: Path):
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        raise VoiceError("engine 'espeak' needs: sudo apt install espeak-ng")
    subprocess.run([exe, "-s", str(int(165 * speed)), "-w", str(out), text], check=True, capture_output=True)


def get_clip(text: str, settings: dict | None = None) -> Clip:
    s = settings or settings_from_env()
    text = " ".join(text.split())
    engine = s["engine"]
    if engine == "none":
        return Clip(text, None, _estimate(text, s["speed"]))
    key = hashlib.sha1(f"{engine}|{s['voice']}|{s['speed']}|{text}".encode()).hexdigest()[:16]
    cache: Path = s["cache"]
    cache.mkdir(parents=True, exist_ok=True)
    out = cache / f"{key}.wav"
    if not out.exists():
        tmp = out.with_suffix(".tmp.wav")
        if engine == "kokoro":
            _kokoro_synth(text, s["voice"], s["speed"], tmp)
        elif engine == "espeak":
            _espeak_synth(text, s["speed"], tmp)
        else:
            raise VoiceError(f"unknown voice engine '{engine}' (use kokoro, espeak or none)")
        tmp.rename(out)
    return Clip(text, str(out), round(_wav_duration(out), 3))


def fetch_kokoro(dest: Path | None = None) -> list[Path]:
    """Download the Kokoro model files (~120 MB total) from the kokoro-onnx GitHub releases."""
    import urllib.request

    dest = dest or kokoro_dir()
    dest.mkdir(parents=True, exist_ok=True)
    got = []
    for name, url in KOKORO_FILES.items():
        p = dest / name
        if not p.exists():
            tmp = p.with_suffix(p.suffix + ".part")
            if shutil.which("curl"):  # curl follows the system proxy/CA setup most reliably
                subprocess.run(["curl", "-fsSL", "-o", str(tmp), url], check=True)
            else:
                urllib.request.urlretrieve(url, tmp)
            tmp.rename(p)
        got.append(p)
    return got
