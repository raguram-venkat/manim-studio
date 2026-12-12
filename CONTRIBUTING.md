# Contributing to Manim Studio

Bug reports, focused fixes, documentation improvements, and small example scenes are welcome.
For changes to the storyboard contract, review API, or shared scene primitives, open an issue first
so we can agree on the behavior and compatibility.

## Set up a development clone

Follow the platform setup in the [Quickstart](docs/QUICKSTART.md). From the repo root, run:

```sh
uv venv --python 3.12
uv pip install -e ".[dev]"
uv run --no-project studio doctor
uv run --no-project python -m pytest -q
```

If you already ran the quickstart, reuse the existing environment and start with `uv pip install`.
The [clone-and-render workflow](.github/workflows/smoke.yml) runs the tests and renders the bundled
example on Ubuntu, macOS, and Windows. See the [developer checklist](docs/CHECKLIST.md) for manual
end-to-end checks. Repository maintainers can opt in to Claude's GitHub automation using the
`ENABLE_CLAUDE_AUTOMATION` repository variable. Local commands and CI run independently of it.

## Find the right entry point

| Change | Start here |
|---|---|
| CLI, validation, rendering, or stitching | [studio/cli.py](studio/cli.py), [studio/schema.py](studio/schema.py), [studio/runner.py](studio/runner.py), [studio/stitch.py](studio/stitch.py) |
| Browser review or notes API | [Review API](docs/design/REVIEW_API.md) and [frontend architecture](docs/design/REVIEW_FRONTEND.md) |
| Scene layout and animation | [studio/lib](studio/lib/) and [binary search scenes](projects/binary-search/scenes/) |
| Script, storyboard, or review workflow | [AGENTS.md](AGENTS.md) and [templates](templates/) |

## Open a pull request

Describe the problem, how to reproduce it, and the checks you ran. A short clip or contact sheet
helps for visual changes. If behavior changes, update the relevant guide from the
[docs index](docs/README.md). Keep generated renders, caches, model files, and personal
configuration out of the commit.

Give your coding agent both this guide and [AGENTS.md](AGENTS.md). For video contributions,
follow the storyboard approval and review gates in that file.
