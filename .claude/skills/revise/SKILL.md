---
name: revise
description: Apply the human's review notes (projects/<slug>/review.yaml) to existing scenes in place, re-check only what changed, and mark each note done with a reply. Use when asked to revise, apply notes, apply feedback, or change part of an existing video.
model: sonnet
---

Arguments: project slug.

Follow "Stage 4: revise" in AGENTS.md:

1. `studio notes <slug>` lists the open notes. If none, say so and stop.
2. Work `priority: must` notes first. For each note: read the scene file and its storyboard entry. If the note has `anim` (e.g. "7-9"), those are the exact animation numbers to change; otherwise map `at` ("anim 7", or scene-local seconds "5.20-7.00s") with `studio timeline <slug> --scene <id>`. If it has `frame`, open that image (and the `.annotated.png` next to it, when present) from the work `review/` folder (`studio config <slug>` shows where).
3. Change only what the note asks. If the note changes content (text, numbers, narration, duration), update that scene's storyboard entry too and keep `status: approved`.
4. Iterate on just the affected part with `studio preview <slug> --scene <id> --anims A-B`, then run `studio check <slug> --stale` (it also re-checks a seamless next scene if you changed the end of this one; if that next scene now fails continuity, fix it too).
5. In review.yaml set the note's `status: done` and add `reply:` with one line describing what you changed. Never set `accepted`/`wontfix`, delete notes or edit `signed_off`; those are the human's.
6. If the human asked for the final video: `studio render <slug>` (only changed scenes re-render) and `studio stitch <slug>`.
