#!/bin/bash
# Launch one Claude Code cloud session per project, all in parallel.
#
#   scripts/fanout.sh <stage> <slug> [slug...]
#   stages: storyboard | build | revise | ship
#
#   scripts/fanout.sh storyboard dijkstra two-pointers attention
#   ...review + approve the storyboards locally, commit, push...
#   scripts/fanout.sh build dijkstra two-pointers attention
#   scripts/collect.sh           # see what came back, then: scripts/collect.sh --merge
#
# Needs: `claude` CLI signed in to your claude.ai account (not an API key / OpenRouter),
# this repo on GitHub with the Claude GitHub App installed, and the cloud environment set up
# (docs/SETUP.md). Each session clones the CURRENT branch from GitHub, so push first.
# Sessions share your plan's rate limits; 3-4 at once is a sensible ceiling.
set -euo pipefail

stage="${1:-}"; shift || true
if [ -z "$stage" ] || [ $# -eq 0 ]; then
  sed -n '2,13p' "$0"; exit 2
fi
if [ -n "${ANTHROPIC_BASE_URL:-}" ]; then
  echo "ANTHROPIC_BASE_URL is set ($ANTHROPIC_BASE_URL). Cloud sessions need your claude.ai login; run via: ai-claude scripts/fanout.sh ..." >&2
  exit 1
fi
repo="$(git rev-parse --show-toplevel)"
projects_dir="$(cd "$repo" && PYTHONPATH="$repo" python3 -c 'from studio.config import Config; print(Config().projects_dir)')"
if [ "$projects_dir" != "$repo/projects" ]; then
  echo "Projects folder is $projects_dir (from your .env / STUDIO_PROJECTS_DIR; see: studio config)." >&2
  echo "Cloud sessions only see the repo's committed projects/. Unset STUDIO_PROJECTS_DIR for fan-out." >&2
  exit 1
fi
if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "Uncommitted changes. Commit and push first: cloud sessions clone the GitHub branch, not your disk." >&2
  exit 1
fi
branch="$(git rev-parse --abbrev-ref HEAD)"
git fetch -q origin "$branch"
if [ "$(git rev-parse HEAD)" != "$(git rev-parse "origin/$branch")" ]; then
  echo "Local '$branch' differs from origin/$branch. Push first: git push origin $branch" >&2
  exit 1
fi

for slug in "$@"; do
  if [ ! -d "projects/$slug" ]; then
    echo "skip $slug: projects/$slug does not exist (studio new $slug, write script.md, commit, push)" >&2
    continue
  fi
  case "$stage" in
    storyboard) prompt="Use the storyboard skill on project $slug (AGENTS.md Stage 1). Leave status: draft. Commit projects/$slug/storyboard.yaml and push your branch." ;;
    build)      prompt="Use the build-scenes skill on project $slug (AGENTS.md Stage 2) until every scene passes studio check. Commit projects/$slug/scenes/ and push your branch. End with the output of: studio status $slug" ;;
    revise)     prompt="Use the revise skill on project $slug: apply every open note in projects/$slug/review.yaml, re-check, mark notes done with a reply. Commit and push your branch." ;;
    ship)       prompt="Use the ship skill on project $slug. Commit the finished MP4 and SRT as described in the ship skill and push your branch." ;;
    *) echo "unknown stage '$stage' (storyboard | build | revise | ship)" >&2; exit 2 ;;
  esac
  echo "==> $stage $slug"
  claude --cloud "$prompt" &
  sleep 3   # stagger session creation
done
wait
echo
echo "All sessions started. Watch them at https://claude.ai/code or in the Claude app."
echo "When they finish: scripts/collect.sh   (then scripts/collect.sh --merge)"
