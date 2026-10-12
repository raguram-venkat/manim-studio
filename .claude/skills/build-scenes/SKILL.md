---
name: build-scenes
description: Stage 2 of manim-studio. Write the Manim scene files for an approved storyboard and loop on `studio check` until every scene passes. Use when asked to build, animate, write or fix scenes.
model: sonnet
---

Arguments: project slug, optionally one scene id. Without a scene id, do every scene that has not passed yet (`studio status <slug>` shows which).

If `studio check` prints "STOP: storyboard status is 'draft'", stop and ask the human to review and approve the storyboard. Do not change the status yourself.

Follow "Stage 2: build scenes" in AGENTS.md: one scene at a time, tag every element id, max 4 fix attempts per scene, look at the contact sheet PNG after each PASS.
