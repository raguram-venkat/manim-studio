# Quickstart: one video, on your machine

From an idea to `projects/<slug>/out/<slug>.mp4` (by default; `.env` can move it, see `studio config <slug>`). `<slug>` is the project's folder name: short, lowercase, hyphens
(`pythagoras`, `greens-theorem`). Making several at once in the cloud? Read this, then [PARALLEL.md](PARALLEL.md).

## 0. Once per machine (from a bare install)

Needs Ubuntu/Debian with `sudo`. On Windows, first run `wsl --install` in PowerShell and do everything below inside
the Ubuntu it creates. macOS is not covered by the setup script.

```bash
sudo apt-get update && sudo apt-get install -y git curl gh   # git, downloads, GitHub login
gh auth login                                                # pick GitHub.com, HTTPS, log in via browser
curl -fsSL https://claude.ai/install.sh | bash               # Claude Code; open a new terminal after this
gh repo clone <owner>/manim-studio ~/code/manim-studio && cd ~/code/manim-studio
bash scripts/setup-local.sh      # ffmpeg, LaTeX, espeak-ng, uv + Python 3.12 venv, Kokoro voice (~120 MB); 10-20 min
source .venv/bin/activate && pytest -q && studio doctor      # tests pass, every doctor line says ok
claude                           # first run: log in with your claude.ai account, then /exit
```
`WITH_LATEX=0 bash scripts/setup-local.sh` skips LaTeX (no equations), `WITH_TTS=0` skips narration.
Python, uv and every Python package come from the setup script; you don't install them yourself.

**OpenRouter instead of your Claude plan:** add to `~/.bashrc`, then run `ai-link-config` once:
```bash
export OPENROUTER_API_KEY="sk-or-..."
export OR_MAIN_MODEL="<model id with tool calling>"      # opus + sonnet aliases
export OR_FAST_MODEL="<cheaper model id with tool calling>"  # haiku + subagents
source ~/path/to/manim-studio/scripts/backends.sh
```

## 1. Every terminal

```bash
cd manim-studio && git pull
source .venv/bin/activate
studio doctor                    # every line should say ok
```

## 2. Make the video

| # | Who | Do | Result |
|---|---|---|---|
| 1 | you | `studio new <slug>`, then fill in `projects/<slug>/script.md` | the brief: audience, length, one idea per paragraph, exact text/equations |
| 2 | agent | `claude` → `/storyboard <slug>` (runs on opus by itself) | `storyboard.yaml` draft (scenes, narration, timings) |
| 3 | you | read `storyboard.yaml`, edit, set `status: approved`, `studio validate <slug>` | the plan is locked |
| 4 | agent | `/clear` → `/build-scenes <slug>` (runs on sonnet by itself) | `scenes/*.py`, each passing `studio check` |
| 5 | agent | `/ship <slug>` | `projects/<slug>/out/<slug>.mp4` + `.srt` + review page |
| 6 | you | `studio review <slug> --serve`: watch, mark in/out (`I`/`O`), loop the range, write the note (saved straight to `review.yaml`), sign off good scenes ([page tour](REVIEW_TOUR.md)) | feedback |
| 7 | agent | `/revise <slug>` then `/ship <slug>` | only the changed scenes re-render |
| 8 | you | `git add projects/<slug> && git commit -m "<slug>" && git push` | saved |

**On OpenRouter:** start the agent with `ai-or claude` instead of `claude`. Same skills, same steps.

## 3. Tips

- Concrete scripts make better videos: "draw a 3-4-5 triangle, put a square on each side" beats "explain Pythagoras".
- Equations: write them as LaTeX in the script's *Must include*; the storyboard then sets `format.latex: true`.
- Voice: `format.voice.engine` in the storyboard is `kokoro` (natural), `espeak` (robotic draft) or `none` (captions).
- Models switch per skill (`model:` in each `.claude/skills/*/SKILL.md`): storyboard on opus, build/revise on sonnet.
  `/clear` before building: everything the build needs is in the files, so old chat is just paid-for context.
- `review.yaml` (your notes, committed) is not the same as `review/` (generated: page, frames, clips; gitignored).
- Review page keys: `Space` play, `I`/`O` mark in/out, `←/→` one frame, `Shift+←/→` one second, `J/K/L` shuttle,
  `P` loop the range, `[`/`]` previous/next note, `N` write a note. Notes made on the full video are saved against the
  scene you're in, with scene-local times and the exact animation numbers (`anim`), so `/revise` knows what to change.
- Everything after the agent is plain code: `scenes/*.py` + `storyboard.yaml` + this repo re-render the same mp4
  with `studio render <slug> && studio stitch <slug>`, no model involved.
- Weak model struggling? One scene per request: `/build-scenes <slug> <scene_id>`.
- No agent tokens needed for rendering: `studio render <slug> && studio stitch <slug> && studio review <slug>`.
- Fix one moment fast: `studio timeline <slug> --scene <id>`, then `studio preview <slug> --scene <id> --anims 6-8`.
- See where things stand: `studio status <slug>`.
- Machine struggling while stitching? `studio stitch <slug> --speed safe` (or `low`); in a hurry: `--speed max`.
  Same video at every level; set a default with `STUDIO_STITCH_SPEED` in `.env`.
- Files somewhere else (repo in OneDrive, small disk, all videos in one folder)? Copy `.env.example` to `.env` and
  set `STUDIO_WORK_DIR` / `STUDIO_OUT_DIR`; `studio config <slug>` shows the result. Per project:
  `projects/<slug>/studio.env`. One-off: `--work-dir` / `--out-dir` on any command.
- Stuck? The troubleshooting table at the end of [SETUP.md](SETUP.md).

On OpenRouter, pick models that list tool calling on openrouter.ai, and a vision model if you want the agent to read
contact sheets. Only Anthropic models are guaranteed to work well with Claude Code.
