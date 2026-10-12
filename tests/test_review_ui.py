"""Review UI: core.js unit tests (node --test) and a real-browser smoke test against the Python server.

Both need Node; the smoke test also needs the Playwright node module and a Chromium (preinstalled in cloud
sessions). Missing tools skip the tests instead of failing them.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parent
REPO = TESTS.parent
sys.path.insert(0, str(TESTS))

from test_review_server import proj  # noqa: E402,F401  (fixture: a served demo project)

NODE = shutil.which("node") or ("/opt/node22/bin/node" if Path("/opt/node22/bin/node").exists() else None)


def _playwright_dir() -> str | None:
    if not NODE:
        return None
    npm = Path(NODE).with_name("npm")
    try:
        root = subprocess.run([str(npm) if npm.exists() else "npm", "root", "-g"], capture_output=True, text=True,
                              timeout=30).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return None
    return root if root and (Path(root) / "playwright").exists() else None


@pytest.fixture(scope="module")
def movie(tmp_path_factory):
    """Replaces test_review_server's H.264 movie: Playwright's bundled Chromium has no H.264 decoder (real
    Chrome/Firefox do), so the browser test serves VP9/Opus in mp4. Everything else is the same demo project."""
    p = tmp_path_factory.mktemp("media") / "m.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=30:duration=2",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-c:v", "libvpx-vp9", "-deadline", "realtime",
                    "-c:a", "libopus", "-shortest", str(p)], check=True)
    return p


@pytest.mark.skipif(not NODE, reason="needs node")
def test_core_js_unit_tests():
    r = subprocess.run([NODE, "--test", str(TESTS / "js" / "core.test.js")], capture_output=True, text=True,
                       timeout=120, cwd=REPO)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]


@pytest.mark.skipif(not _playwright_dir(), reason="needs node + the playwright node module")
def test_browser_smoke(proj):  # noqa: F811
    env = dict(os.environ, BASE_URL=f"http://127.0.0.1:{proj['port']}", NODE_PATH=_playwright_dir())
    env.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")
    r = subprocess.run([NODE, str(TESTS / "js" / "smoke.mjs")], capture_output=True, text=True, timeout=240,
                       env=env, cwd=REPO)
    assert r.returncode == 0, r.stdout[-4000:] + r.stderr[-3000:]
