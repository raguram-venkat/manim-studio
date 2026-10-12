# Parallel: several videos at once in Claude Code cloud sessions

Same pipeline as [QUICKSTART.md](QUICKSTART.md), but each project runs in its own cloud session. Only what differs
is listed here.

## What changes

| | One at a time (local) | Several at once (cloud) |
|---|---|---|
| Backend | your Claude plan or OpenRouter (`ai-or claude`) | **your claude.ai login only**: cloud sessions can't use OpenRouter |
| Where the agent works | your disk | a fresh clone of the GitHub branch: **commit and push before launching** |
| How you start a stage | `/storyboard <slug>` in your terminal | `scripts/fanout.sh <stage> <slug> <slug> ...` |
| Where results land | your working tree | one `claude/...` branch per session: `scripts/collect.sh --merge` |
| Rendering | local | build in the cloud, final render locally (no model tokens needed) |
| Limits | none | sessions share your plan's rate limits: 3-4 at once |

## Once

1. Repo on GitHub with the Claude GitHub App installed (claude.ai/code → connect GitHub).
2. Cloud environment: network access **Trusted**, setup script = all of `scripts/cloud-setup.sh`.
3. In the repo: `claude` → `/remote-env` → make it the default for `claude --cloud`.
4. Smoke test: start a cloud session on the repo and send `Run studio doctor and pytest -q`.

Details: [SETUP.md](SETUP.md) sections 2, 3 and 5.

## Each batch

```bash
# 1. scripts (local)
studio new a && studio new b && studio new c          # fill in each script.md
git add projects && git commit -m "scripts" && git push

# 2. storyboards (cloud)
scripts/fanout.sh storyboard a b c
scripts/collect.sh && scripts/collect.sh --merge     # when the sessions finish

# 3. approve (local): edit each storyboard.yaml, set status: approved
git commit -am "approve storyboards" && git push

# 4. scenes (cloud)
scripts/fanout.sh build a b c
scripts/collect.sh --merge

# 5. render + review (local)
studio render a && studio stitch a && studio review a  # repeat per slug
```

Revisions: paste notes into each `review.yaml`, commit, push, `scripts/fanout.sh revise a b c`, collect, render.

## Gotchas

- Cloud sessions use the default folders. Locally you can still move work/out folders with `.env`, but
  `STUDIO_PROJECTS_DIR` must stay unset: sessions only see the repo's committed `projects/`, and `fanout.sh` refuses
  otherwise.
- **OpenRouter exported in your shell?** `fanout.sh` refuses. Run `ai-claude scripts/fanout.sh ...` instead.
- `fanout.sh` also refuses uncommitted or unpushed changes, because sessions clone GitHub, not your disk.
- Watch sessions at claude.ai/code or in the Claude app.
- Each project lives in its own folder, so merging session branches rarely conflicts.
- Session branches are named `claude/...`; set `BRANCH_GLOB='other/*'` for `collect.sh` if yours differ.
