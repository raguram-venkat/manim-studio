#!/bin/bash
# Runs at the start of every Claude Code session (see .claude/settings.json).
# Cloud only: installs this repo into the venv made by scripts/cloud-setup.sh
# and puts `studio` on PATH. Locally it does nothing.
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi
VENV=/opt/studio-venv
if [ ! -x "$VENV/bin/python" ]; then
  echo "manim-studio: $VENV missing. Paste scripts/cloud-setup.sh into this cloud environment's setup script." >&2
  exit 0
fi
if [ ! -x "$VENV/bin/studio" ]; then
  uv pip install -q --python "$VENV/bin/python" -e "$CLAUDE_PROJECT_DIR" >/dev/null 2>&1 || true
fi
ln -sf "$VENV/bin/studio" /usr/local/bin/studio 2>/dev/null || true
ln -sf "$VENV/bin/python" /usr/local/bin/studio-python 2>/dev/null || true
# Put the venv first on PATH for this session's shell commands, so plain `pytest` and
# `python` use the venv (the image ships a separate pytest in ~/.local/bin without pyyaml).
if [ -n "${CLAUDE_ENV_FILE:-}" ]; then
  echo "export PATH=\"$VENV/bin:\$PATH\"" >> "$CLAUDE_ENV_FILE"
fi
exit 0
