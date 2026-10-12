---
name: storyboard
description: Stage 1 of manim-studio. Turn projects/<slug>/script.md into a validated storyboard.yaml draft for human review. Use when asked to storyboard, plan or outline a video project.
model: opus
---

Arguments: the project slug (folder under `projects/`). If missing, list `projects/` and ask which one.

If `projects/<slug>/` doesn't exist, run `studio new <slug>` and ask the human to fill in `script.md` first.

Follow "Stage 1: storyboard" in AGENTS.md exactly. End by running `studio validate <slug>` (must print `ok`) and stop for human review. Never set `status: approved`.
