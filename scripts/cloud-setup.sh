#!/bin/bash
# Paste this whole file into your Claude Code cloud environment's "Setup script" box
# (claude.ai/code -> environment selector (cloud icon) -> settings gear -> Setup script).
# It runs as root on Ubuntu 24.04 before Claude starts and is cached for ~7 days if it
# finishes in about 5 minutes. The repo itself is installed per session by
# .claude/settings.json -> scripts/session-start.sh.
#
# Turn features off if setup gets too slow (watch the session's setup log):
WITH_LATEX=1   # equations, numbered axes (largest install)
WITH_TTS=1     # kokoro narration (~120 MB model download from GitHub) + espeak-ng fallback

set -u
export DEBIAN_FRONTEND=noninteractive
PKGS="ffmpeg libcairo2-dev libpango1.0-dev pkg-config fonts-dejavu"
[ "$WITH_LATEX" = "1" ] && PKGS="$PKGS texlive-latex-base texlive-latex-extra texlive-fonts-recommended texlive-science dvisvgm"
[ "$WITH_TTS" = "1" ] && PKGS="$PKGS espeak-ng"
apt-get update -q || true
apt-get install -y -q --no-install-recommends $PKGS || true

command -v uv >/dev/null || pip install -q --break-system-packages uv || true
uv venv -q --python 3.12 /opt/studio-venv || true
EXTRA=""
[ "$WITH_TTS" = "1" ] && EXTRA="kokoro-onnx"
uv pip install -q --python /opt/studio-venv/bin/python "manim==0.22.0" "pyyaml>=6" pytest $EXTRA || true
ln -sf /opt/studio-venv/bin/manim /usr/local/bin/manim || true

if [ "$WITH_TTS" = "1" ]; then
  K="$HOME/.cache/manim-studio/kokoro"; mkdir -p "$K"
  for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do
    [ -f "$K/$f" ] || curl -fsSL -o "$K/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f" || true
  done
fi
exit 0
