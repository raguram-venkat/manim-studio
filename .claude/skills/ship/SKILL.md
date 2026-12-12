---
name: ship
description: Stage 3 of manim-studio. Final-quality render of all passing scenes and stitch them into one mp4 with .srt captions. Use when asked to render, export, finish or ship a video project.
---

Arguments: project slug.

1. `studio status <slug>`: every scene must show "check PASSED". If not, say which ones and stop.
2. `studio render <slug>` then `studio stitch <slug>`.
3. `studio review <slug>` so the review page shows the new video.
4. In a cloud session, use `studio config <slug>` to locate the finished MP4 and SRT.
   When the session branch is the delivery channel, add those two files explicitly with
   `git add -f <mp4-path> <srt-path>` and commit them.
5. Report in two lines: the mp4 path and total length; then the review state from `studio status <slug>` (open notes, scenes not signed off yet). Suggest `studio review <slug> --serve` for the human's next pass.
