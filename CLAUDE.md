@AGENTS.md

## Claude Code specifics

- Stage skills in `.claude/skills/`: `/storyboard <slug>`, `/build-scenes <slug> [scene_id]`, `/ship <slug>`, `/revise <slug>`.
- `.claude/settings.json` defaults this repo to the `sonnet` alias (cheap loops). The `storyboard` skill switches to `opus` by itself (`model:` in its SKILL.md frontmatter); `build-scenes` and `revise` pin `sonnet`.
  Behind OpenRouter/DeepSeek the aliases map to whatever `scripts/backends.sh` configured.
- In cloud sessions, commit `projects/<slug>/` source files and `projects/<slug>/out/<slug>.mp4` + `.srt` to the session branch and push,
  so the human can pull them. `build/`, `final/`, `audio/` and `review/` are gitignored.
