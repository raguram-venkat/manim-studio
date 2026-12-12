# Docs: what to read for what

| You want to | Read | Who it's for |
|---|---|---|
| Make your first video, from a bare machine to an mp4 | [QUICKSTART.md](QUICKSTART.md) | you |
| Review a video and pin notes to exact moments | [REVIEW_TOUR.md](REVIEW_TOUR.md) | you |
| Make several videos at once in cloud sessions | [PARALLEL.md](PARALLEL.md) | you |
| Check that everything works, end to end, with the edge cases | [CHECKLIST.md](CHECKLIST.md) | you, before merging a change to `studio/` |
| Look up details: cloud setup, OpenRouter/DeepSeek, continuity, narration engines, troubleshooting | [SETUP.md](SETUP.md) | you and agents |
| Change where files go (projects, heavy work folders, videos, caches) | [`../.env.example`](../.env.example), `studio config <slug>` | you |
| Contribute a fix or documentation change | [CONTRIBUTING.md](../CONTRIBUTING.md) | developers and coding agents |
| Run the pipeline stages as an agent | [`../AGENTS.md`](../AGENTS.md) (any harness), [`../CLAUDE.md`](../CLAUDE.md) + `.claude/skills/` (Claude Code) | agents |
| Change the review page or its server | [design/REVIEW_API.md](design/REVIEW_API.md) (HTTP contract), [design/REVIEW_FRONTEND.md](design/REVIEW_FRONTEND.md) (UI architecture), [design/REVIEW_UI.md](design/REVIEW_UI.md) (original feature spec) | developers, agents editing `studio/` |

Each fact lives in one place; the others link to it. When you change behaviour, update the doc that owns it:
- commands: the README command table;
- stage rules: `AGENTS.md`;
- review page: `REVIEW_TOUR.md`;
- settings: `.env.example`.
