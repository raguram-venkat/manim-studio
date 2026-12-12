# Manim Studio

[![Clone and render](https://github.com/raguram-venkat/manim-studio/actions/workflows/smoke.yml/badge.svg)](https://github.com/raguram-venkat/manim-studio/actions/workflows/smoke.yml)

Turn a Markdown script into a Manim explainer with narration, subtitles, and a local review page.
You approve the storyboard, then an agent or a human writes the scenes. Studio checks each scene,
renders the video, and lets you attach feedback to specific moments for the next revision.

**[Install and render your first video](docs/QUICKSTART.md)** ·
**[Watch the 30-second binary search demo](projects/binary-search/out/binary-search.mp4)** ·
**[Explore the review page](docs/REVIEW_TOUR.md)**

```text
script.md → storyboard.yaml → Manim scenes → checked MP4 + SRT → browser review
```

Start with the included [binary search project](projects/binary-search/) to try the workflow without
an AI account or API key. For your own project, run `studio new <slug>`, write the script, and give
[AGENTS.md](AGENTS.md) to your coding agent. Claude Code also has commands for each stage.
Rendering and local narration run on your machine.

The quickstart covers Ubuntu/Debian, macOS, and Windows via WSL2. It also includes a native Windows
setup for the core CLI. See [the setup reference](docs/SETUP.md) for optional voice and LaTeX,
and [the docs index](docs/README.md) for the rest of the workflow.

## Review and revise

Mark a range in the video, loop it, and leave a note on the exact scene and animation range.
Studio saves feedback in `review.yaml` so you can give the same notes to your agent or work through
them yourself. After a revision, Studio rerenders the changed scenes.

[![Manim Studio review page showing the video, timeline, and scene notes](docs/img/review-overview.png)](docs/REVIEW_TOUR.md)

## Commands

| Command | What it does |
|---|---|
| `studio doctor` | check manim, ffmpeg, LaTeX, fonts, voice engines |
| `studio config [slug]` | where projects, heavy work folders, videos and caches go, and which setting decided it |
| `studio new <slug>` | new project from templates |
| `studio validate <slug>` | storyboard + review notes against the contract |
| `studio fetch-voice` / `studio narrate <slug>` | download Kokoro / synthesize narration and compare to scene lengths |
| `studio check <slug> [--scene ID] [--stale]` | lint, low-quality render, contract + continuity checks, contact sheet |
| `studio timeline <slug> --scene ID` | numbered animations with times |
| `studio preview <slug> --scene ID --anims 3-6` | render only part of a scene |
| `studio render <slug> [--all]` | final quality, only scenes that changed |
| `studio stitch <slug> [--speed low\|safe\|auto\|max]` | join with cut / fade / seamless transitions + audio + .srt; flat memory, cached pieces |
| `studio status <slug>` / `studio notes <slug>` | what's passed, stale, rendered; open review notes |
| `studio review <slug> [--serve]` | static review page; with `--serve`: interactive review (exact in/out, loops, frames, notes saved to `review.yaml`, sign-off) |

Agent skills (Claude Code): `/storyboard`, `/build-scenes`, `/ship`, `/revise`.
Scripts: `scripts/fanout.sh` (parallel cloud sessions), `scripts/collect.sh` (merge their branches),
`scripts/backends.sh` (`ai-claude` / `ai-or` / `ai-ds` prefixes).

## What `studio check` enforces

| Check | Catches |
|---|---|
| Storyboard schema | missing fields, bad ids, durations out of range, LaTeX elements with LaTeX off, bad transitions/handoffs |
| Lint (before render) | ManimGL / pre-0.18 names, misspelled names with suggestions, wrong class name, LaTeX use when off |
| Render | Python errors, with the failing lines of the scene file |
| Element contract | a storyboard element that never appears on screen (`tag(mob, "id")`) |
| Narration contract | a storyboard narration line the scene never speaks |
| Duration contract | render length off by more than max(2s, 30%) |
| Layout | text overlapping text, text crossed by a line/curve, text past the frame edge, objects mostly off-screen |
| Continuity (`seamless`) | handoff elements moving/resizing across the cut; last/first frame mismatch |
| Contact sheet | 6 frames in one PNG for you or a vision model |

Not judged automatically: pacing, aesthetics, whether it teaches well. That's the storyboard review and the review page.

## Repo map

| Path | What it is |
|---|---|
| `AGENTS.md` | stage-by-stage instructions any agent follows |
| `CLAUDE.md`, `.claude/` | Claude Code skills, default model alias, cloud session hook |
| `studio/cli.py` | the `studio` command |
| `studio/schema.py` | storyboard + review contracts |
| `studio/lint.py`, `studio/runner.py` | static checks; instrumented rendering |
| `studio/voice.py` | narration engines (kokoro, espeak, none) with per-line cache |
| `studio/lib/` | primitives: `StudioScene` (`narrate`, `say`), `tag`, `fit`, `ArrayRow`, `Pointer`, `CodeBlock`, `THEME` |
| `templates/` | `script.md`, `storyboard.yaml`, `review.yaml` |
| `projects/binary-search/` | example: Kokoro narration, fade in, seamless handoff, crossfade, a resolved review note |
| `projects/gradient-descent/` | example: LaTeX, axes, captions-only narration, crossfade |
| `scripts/` | local + cloud setup, session hook, fan-out, collect, backend wrappers |
| `tests/` | unit + end-to-end tests (seamless project, stitch, review server, review page in a browser); run `pytest -q` after any change |

Pinned to Manim Community 0.22.0. To upgrade, bump it in `pyproject.toml`, then run `pytest` and
`studio check <slug>` on the example projects.

## Contributing

See [Contributing](CONTRIBUTING.md) to set up a development clone, find the relevant code, and open a pull request.
