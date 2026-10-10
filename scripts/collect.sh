#!/bin/bash
# Bring cloud-session results back into your current branch.
#
#   scripts/collect.sh            list session branches with commits you don't have yet
#   scripts/collect.sh --merge    merge them all (each project lives in its own folder,
#                                 so parallel sessions rarely conflict)
#
# Cloud sessions push to their own branches (usually claude/...). Override the pattern
# with BRANCH_GLOB='other/*' if yours are named differently.
set -euo pipefail
glob="${BRANCH_GLOB:-claude/*}"
git fetch -q --prune origin

mapfile -t branches < <(git for-each-ref --format='%(refname:short)' "refs/remotes/origin/$glob" |
                        while read -r b; do
                          if [ -n "$(git rev-list HEAD.."$b" 2>/dev/null)" ]; then echo "$b"; fi
                        done)
if [ ${#branches[@]} -eq 0 ]; then
  echo "Nothing new on origin/$glob."
  exit 0
fi
for b in "${branches[@]}"; do
  n=$(git rev-list --count HEAD.."$b")
  touched=$(git diff --name-only HEAD..."$b" | awk -F/ '$1=="projects"{print $2}' | sort -u | tr '\n' ' ')
  echo "$b  ($n commit(s))  projects: ${touched:-none}  | $(git log -1 --format=%s "$b")"
done
if [ "${1:-}" = "--merge" ]; then
  for b in "${branches[@]}"; do
    echo "==> merging $b"
    git merge --no-edit "$b" || { echo "Conflict merging $b. Resolve it, commit, then rerun."; exit 1; }
  done
  echo "Merged. Now locally: studio status <slug>  /  studio review <slug>"
else
  echo
  echo "Run with --merge to merge all of them into $(git rev-parse --abbrev-ref HEAD)."
fi
