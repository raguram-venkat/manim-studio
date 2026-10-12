# Quickstart: one video, on your machine

From an idea to `projects/<slug>/out/<slug>.mp4`. `<slug>` is the project's folder name: short, lowercase, hyphens
(`pythagoras`, `greens-theorem`). Making several at once in the cloud? Read this, then [PARALLEL.md](PARALLEL.md).

## 0. Once per machine

```bash
git clone <your repo url> manim-studio && cd manim-studio
bash scripts/setup-local.sh      # ffmpeg, LaTeX, espeak-ng, Python 3.12 venv, Kokoro voice (~120 MB)
```
`WITH_LATEX=0` skips LaTeX (no equations), `WITH_TTS=0` skips narration.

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
| 2 | agent | `claude` → `/model opus` → `/storyboard <slug>` | `storyboard.yaml` draft (scenes, narration, timings) |
| 3 | you | read `storyboard.yaml`, edit, set `status: approved`, `studio validate <slug>` | the plan is locked |
| 4 | agent | `/model sonnet` → `/build-scenes <slug>` | `scenes/*.py`, each passing `studio check` |
| 5 | agent | `/ship <slug>` | `projects/<slug>/out/<slug>.mp4` + `.srt` + review page |
| 6 | you | `xdg-open projects/<slug>/review/index.html`, add notes, **Copy**, paste under `notes:` in `review.yaml` | feedback |
| 7 | agent | `/revise <slug>` then `/ship <slug>` | only the changed scenes re-render |
| 8 | you | `git add projects/<slug> && git commit -m "<slug>" && git push` | saved |

**On OpenRouter:** start the agent with `ai-or claude` instead of `claude`. Same skills, same steps.

## 3. Tips

- Concrete scripts make better videos: "draw a 3-4-5 triangle, put a square on each side" beats "explain Pythagoras".
- Equations: write them as LaTeX in the script's *Must include*; the storyboard then sets `format.latex: true`.
- Voice: `format.voice.engine` in the storyboard is `kokoro` (natural), `espeak` (robotic draft) or `none` (captions).
- Use the strongest model for the storyboard. Scene building is a cheap loop.
- Weak model struggling? One scene per request: `/build-scenes <slug> <scene_id>`.
- No agent tokens needed for rendering: `studio render <slug> && studio stitch <slug> && studio review <slug>`.
- Fix one moment fast: `studio timeline <slug> --scene <id>`, then `studio preview <slug> --scene <id> --anims 6-8`.
- See where things stand: `studio status <slug>`.
- Stuck? The troubleshooting table at the end of [SETUP.md](SETUP.md).

On OpenRouter, pick models that list tool calling on openrouter.ai, and a vision model if you want the agent to read
contact sheets. Only Anthropic models are guaranteed to work well with Claude Code.
