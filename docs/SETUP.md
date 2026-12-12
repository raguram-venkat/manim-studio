# manim-studio: reference

Details behind the short guides: install specifics, GitHub and cloud setup, model backends, how in-place edits and
seamless joins work, narration engines, and troubleshooting. For doing things step by step see
[QUICKSTART.md](QUICKSTART.md) (one video), [PARALLEL.md](PARALLEL.md) (several in the cloud) and
[REVIEW_TOUR.md](REVIEW_TOUR.md) (the review page).

## 1. Local setup

The steps are in [QUICKSTART.md](QUICKSTART.md) (Ubuntu, Debian, macOS and Windows). On Ubuntu, Debian and WSL2, `bash scripts/setup-local.sh` installs ffmpeg, cairo/pango, LaTeX and espeak-ng; it creates a Python 3.12 uv venv in `.venv`, installs
`studio` with kokoro-onnx, and downloads the Kokoro voice (~120 MB). `WITH_LATEX=0` skips LaTeX (no equations or
numbered axes); `WITH_TTS=0` skips narration. Where files go (projects, heavy work folders, videos, caches) is set
in `.env` (see `.env.example`); `studio config <slug>` shows the result.

## 2. GitHub repo (needed for cloud sessions)

```bash
gh repo create manim-studio --private --source . --push
```
Then install the Claude GitHub App on that repo: open claude.ai/code, connect GitHub, and grant it access to
`manim-studio`. (Alternative: run `/web-setup` inside local Claude Code to reuse your `gh` token.)

## 3. Cloud environment (once)

1. claude.ai/code → cloud icon above the message box → **Add cloud environment** (or the gear on Default).
2. Network access: **Trusted** (covers apt, PyPI, GitHub; Kokoro's model download comes from GitHub).
3. Setup script: paste all of `scripts/cloud-setup.sh`. If the first session's setup takes over ~5 minutes the
   environment isn't cached; set `WITH_LATEX=0` or `WITH_TTS=0` in the script to slim it down.
4. In your terminal, run `claude` once in the repo and use `/remote-env` to make this environment the default
   for `claude --cloud`.
5. Smoke test: start a cloud session on the repo and send `Run studio doctor and pytest -q`.

The repo's `.claude/settings.json` hook (`scripts/session-start.sh`) installs the package in every cloud session.

## 4. One video, and several in parallel

Step by step: [QUICKSTART.md](QUICKSTART.md) for one video, [PARALLEL.md](PARALLEL.md) for several in cloud sessions
(`scripts/fanout.sh` / `scripts/collect.sh`). Everything also works without an agent:
`studio check / render / stitch / review` by hand.

Cost note: storyboards and scene code are the only parts that use model tokens. Rendering, stitching and narration
are plain compute, so final renders are cheapest done locally. The cloud-session credit pays for regular cloud
sessions only (not Projects, Routines, Remote Control or chat), and parallel sessions share your plan's rate limits:
3–4 at once is a sensible ceiling.

## 5. Switching between Claude, OpenRouter and DeepSeek

Add to `~/.bashrc`:

```bash
export OPENROUTER_API_KEY="sk-or-..."
export OR_MAIN_MODEL="<openrouter model id with tool calling>"
export OR_FAST_MODEL="<cheaper openrouter model id with tool calling>"
export DEEPSEEK_API_KEY="sk-..."             # optional
source ~/code/manim-studio/scripts/backends.sh
```

Then prefix the command you run:

| Command | Backend | Notes |
|---|---|---|
| `ai-claude claude` | your claude.ai plan | strips any gateway variables |
| `ai-or claude` | OpenRouter | `opus`/`sonnet` aliases → `OR_MAIN_MODEL`, `haiku` + subagents → `OR_FAST_MODEL` |
| `ai-ds claude` | DeepSeek's Anthropic-compatible API | DeepSeek maps opus → its pro model, sonnet/haiku → its flash model |
| `ai-or cc loop` | OpenRouter through your own `cc` launcher | any command works after the prefix |
| `ai-which` | — | which backend the current shell would use |

How it works: each wrapper sets the variables only for that one command and points `CLAUDE_CONFIG_DIR` at a separate
directory (`~/.claude-openrouter`, `~/.claude-deepseek`), so your claude.ai login in `~/.claude` stays untouched and you
never need `/logout`. Run `ai-link-config` once to share your normal settings, skills, agents and CLAUDE.md with those
directories. If your `cc` launcher already sets `CLAUDE_CONFIG_DIR` per profile, set `AI_OR_CONFIG_DIR` /
`AI_DS_CONFIG_DIR` to that profile's directory instead.

The repo's `.claude/settings.json` selects the `sonnet` alias, so the same repo uses Claude Sonnet on your plan and
`OR_MAIN_MODEL` on OpenRouter with no edits.

What changes on cheaper models:

| Concern | OpenRouter | DeepSeek direct |
|---|---|---|
| Works with Claude Code | OpenRouter only guarantees Anthropic models; others vary in tool-call reliability | DeepSeek documents tool use support on its Anthropic endpoint |
| Can read contact sheets | only vision models | image blocks supported per its docs |
| Advice | pick a model whose page lists tool calling; storyboard with the strongest model you have | good default once Pro ends |

Either way, keep one scene per request (`/build-scenes <slug> <scene_id>`). The `studio check` output tells even a weak
model exactly what to fix.

`scripts/fanout.sh` always needs your claude.ai login: cloud sessions don't run through gateways.

## 6. Reviewing and changing parts in place

Review with `studio review <slug> --serve` (the page, its keys and the note flow: [REVIEW_TOUR.md](REVIEW_TOUR.md)).
Notes land in `review.yaml`; `/revise <slug>` applies them (or `scripts/fanout.sh revise <slug> ...` for several
projects in the cloud). `studio review <slug>` without `--serve` still writes the old static page with copy-paste
notes, for when you can't run the server.

What makes in-place edits cheap:
- `studio check --stale` re-checks only scenes whose file, storyboard entry, `scenes/common.py` or `studio/lib`
  changed. `studio render` re-renders only those scenes, and `studio stitch` rebuilds the video from the cached rest.
- `studio timeline <slug> --scene <id>` numbers every animation with start/end seconds; these are the numbers used by
  `studio preview <slug> --scene <id> --anims 6-8`, which renders just that stretch in seconds.
- Narration audio is cached per line, so changing one sentence re-synthesizes only that sentence.

## 7. Chunking and seamless continuity

Scenes are the chunks: each renders, checks and caches on its own. Their joins are declared per scene with
`transition_in`:

| Value | Result | What `studio check` verifies |
|---|---|---|
| `cut` | hard cut | nothing extra |
| `fade` | crossfade of `format.fade_seconds` (first scene: fade from black) | nothing extra; done in `stitch` |
| `seamless` | the scene picks up exactly where the previous one ended | every `handoff` element is on screen at the end of the previous scene and at the start of this one, in the same place and size; and the last frame of the previous scene matches the first frame of this one |

The pattern that makes `seamless` easy: build the shared state once in `scenes/common.py`
(`def setup_state(): ...`). The previous scene animates it in and ends on that exact picture (clear captions, no
extra text); the next scene calls the same function and `self.add(...)`s it before its first animation. See
`projects/binary-search/scenes/common.py`, `s02_setup.py` and `s03_trace.py`.

If you edit a scene, any `seamless` scene after it becomes stale automatically, so a revision can't silently break a
join. When a join does break, the check names the element and its two positions, and saves both frames for comparison.

## 8. Narration

`format.voice.engine` in the storyboard:

| Engine | Quality | Needs |
|---|---|---|
| `none` | no audio; captions + timing estimated from word count | nothing |
| `espeak` | robotic, fine for drafts | `espeak-ng` (apt) |
| `kokoro` | natural, local, free, CPU | `pip install -e ".[voice]"` + `studio fetch-voice` |

`studio narrate <slug>` synthesizes every line and prints speech length vs. each scene's duration before any
rendering. In scenes, `with self.narrate("line") as n:` plays the line and holds the scene until it finishes.
`studio stitch` mixes the audio and writes `.srt` captions timed to each spoken line.

## 9. Open-source pieces: used, borrowed from, and next steps

| Project | Role here |
|---|---|
| Manim Community 0.22 | the renderer (pinned) |
| kokoro-onnx + Kokoro-82M | narration engine (`engine: kokoro`) |
| espeak-ng | fallback narration engine |
| FFmpeg | contact sheets, frame comparison, crossfades, audio mix |
| manim-voiceover (ManimCommunity) | reference for `narrate()`; adopt it if you want word-level bookmarks to trigger animations mid-sentence |
| TheoremExplainAgent (ACL 2025) | reference for planning prompts and its video evaluation metrics, if you add automated quality scoring |
| manimkit | its lint list and layout-check ideas informed `studio/lint.py` and the runner's checks |
| adithya-s-k/manim_skill, Yusuke710/manim-skill | Manim best-practice rule files you can copy into `.claude/skills/` as extra reference for weaker models |

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| `studio: command not found` | `source .venv/bin/activate` (local) or check the cloud setup script ran |
| pip fails building `srt` | use the Python 3.12 venv from `setup-local.sh` |
| `STOP: storyboard status is 'draft'` | review and set `status: approved` (only you should) |
| `narration line never spoken` | the scene must call `self.narrate()` with the exact storyboard line |
| `continuity: ... jumps across the cut` | build shared state from `scenes/common.py` in both scenes; end the previous scene on that picture |
| Kokoro errors | `studio doctor`; `pip install -e ".[voice]"`; `studio fetch-voice` |
| Stitching makes the machine sluggish | `studio stitch <slug> --speed safe` or `low` (same output, more time); default via `STUDIO_STITCH_SPEED` |
| Disk filling up / OneDrive syncing huge files | set `STUDIO_WORK_DIR` (see `.env.example`), then delete the old `build/ final/ audio/ review/` in the project |
| A file isn't where you expect | `studio config <slug>` shows every folder and which setting chose it |
| `fanout.sh` says ANTHROPIC_BASE_URL is set | run it in a plain shell or as `ai-claude scripts/fanout.sh ...` |
