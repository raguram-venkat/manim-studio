# manim-studio

Script in, narrated explainer video out. You write `script.md`; an agent drafts a storyboard; you approve it;
the agent writes one Manim scene per storyboard entry and loops on `studio check` until every scene passes;
`studio` renders, narrates and stitches the final mp4 with captions. You review in a generated web page,
leave notes, and the agent revises only what you flagged.

```
script.md
  -> storyboard.yaml            agent drafts, YOU review + set status: approved
  -> scenes/<id>.py             agent writes with studio/lib primitives + self.narrate()
  -> studio check               lint, render, layout + element + narration + continuity checks
  -> studio render + stitch     transitions + narration audio -> out/<slug>.mp4 + .srt
  -> studio review --serve      interactive page: pin notes to exact moments -> review.yaml -> /revise
```

Works with any agent harness: Claude Code (cloud or local), Claude Code pointed at OpenRouter or DeepSeek,
or anything that reads `AGENTS.md`. All checks are plain Python, so a weaker model only has to write a file
and fix what `studio` reports.

Start here: [`docs/QUICKSTART.md`](docs/QUICKSTART.md) (one video, step by step, incl. OpenRouter), the review page
tour [`docs/REVIEW_TOUR.md`](docs/REVIEW_TOUR.md), then
[`docs/PARALLEL.md`](docs/PARALLEL.md) (several at once in cloud sessions). Full reference: `docs/SETUP.md` (local
setup, cloud sessions, parallel runs, backend switching, review loop, continuity, narration).
Folder locations (projects elsewhere, heavy files out of OneDrive, all videos in one folder): `.env.example`.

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
| `tests/` | 14 tests incl. an end-to-end seamless project; run after changing thresholds |

Pinned to Manim Community 0.22.0. To upgrade, bump it in `pyproject.toml`, then run `pytest` and
`studio check <slug>` on the example projects.
