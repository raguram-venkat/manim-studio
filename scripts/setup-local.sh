#!/bin/bash
# Local setup on Ubuntu/Debian (your dual-boot machine). Run from the repo root:
#   bash scripts/setup-local.sh            # with LaTeX (equations, numbered axes)
#   WITH_LATEX=0 bash scripts/setup-local.sh   # skip LaTeX
#   WITH_TTS=0 bash scripts/setup-local.sh     # skip narration (kokoro + espeak-ng)
set -euo pipefail
WITH_LATEX="${WITH_LATEX:-1}"
WITH_TTS="${WITH_TTS:-1}"

PKGS="ffmpeg libcairo2-dev libpango1.0-dev pkg-config build-essential fonts-dejavu"
if [ "$WITH_LATEX" = "1" ]; then
  PKGS="$PKGS texlive-latex-base texlive-latex-extra texlive-fonts-recommended texlive-science dvisvgm"
fi
if [ "$WITH_TTS" = "1" ]; then
  PKGS="$PKGS espeak-ng"
fi
sudo apt-get update -q
sudo apt-get install -y -q --no-install-recommends $PKGS

command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
# Python 3.12: Manim's 'srt' dependency fails to build with some system pip/setuptools on 3.13
uv venv --python 3.12 .venv
if [ "$WITH_TTS" = "1" ]; then
  uv pip install --python .venv/bin/python -e ".[voice,dev]"
  .venv/bin/studio fetch-voice
else
  uv pip install --python .venv/bin/python -e ".[dev]"
fi
.venv/bin/studio doctor
echo
echo "Done. Activate with: source .venv/bin/activate"
