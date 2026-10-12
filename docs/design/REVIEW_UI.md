# Interactive review: feature spec

Status: **implemented** (raguram-venkat/manim-studio#6). User guide: [../REVIEW_TOUR.md](../REVIEW_TOUR.md).

Goal: watch the video, pin a note to the exact moment, and have `/revise` get a precise, machine-readable target.
Replaces the copy-and-paste flow of the static `review/index.html` (`cmd_review` in `studio/cli.py`).

Ground rules: stdlib only (no npm, no CDN), server binds `127.0.0.1`, `review.yaml` stays the single source of truth
and stays backward compatible, every phase ships with tests. Editing `studio/` is allowed on this branch (the human asked).

## Phase 0: foundations (everything else depends on these)

1. **`studio review <slug> --serve [--port 8765]`**: a small local server (`http.server`, threaded). Serves the page and the media.
   - Must support **HTTP Range requests**. The stock `SimpleHTTPRequestHandler` does not, and without it video scrubbing
     and looping are broken or laggy. Write a small handler that honours `Range:` with 206 responses.
   - Opens the browser itself. `--serve` off keeps today's static file.
2. **Persist scene offsets.** `studio stitch` already computes each scene's start time in the full video (`starts`).
   Write `out/<slug>.timeline.json`: `[{scene, start, end, fade_in}]`. The page uses it to map full-video time to
   (scene, local time) and back.
3. **Notes API**: `GET /api/notes`, `POST /api/notes`, `PATCH /api/notes/<id>`, `DELETE /api/notes/<id>`.
   - Writes `review.yaml` atomically (temp file + rename), keeps the header comments, gives each note a stable `id`.
   - Old files without `id` still load; ids are assigned on first write.

## Phase 1: pin a note to a moment

4. **Global note box** at the top (`scene: all`) plus one per scene. Today only per-scene forms exist.
5. **Mark in / mark out** on every player. Buttons plus keys: `I` set start, `O` set end, `Space` play/pause,
   `←/→` step one frame, `Shift+←/→` step one second, `J/K/L` shuttle. Shows time as `12.40s` and frame number.
6. **Scene-local time everywhere.** In the full-video player, the current time is shown as `s14_shared_cancel · 3.2s`.
   A note made there is saved against that scene with the local range, so the agent never has to subtract offsets.
7. **Now-playing context panel** beside the player: current narration line (from `final/<scene>.json` cues),
   current beat, current animation number (from the `check.json` timeline). Makes "at" self-explanatory.

## Phase 2: the preview-window loop (the 5-7s clip idea)

8. **Range loop.** Select in/out and press `Loop`: the scene player plays only that range, repeating, with an optional
   pad (±0.5s / ±1s) so you see the lead-in. Client-side first (fast): seek to `in`, on `timeupdate >= out` seek back.
9. **Picture-in-picture preview.** While you scrub or drag the range handles in the full video or a scene, a small
   floating window loops the selected range on top of the page, so you can fine-tune the cut without losing your place.
10. **Timeline strip under each player**: animation segments (from the check timeline), narration cues, existing notes as
    markers, and the in/out range as draggable handles. Click a segment to jump to it. Snap handles to animation
    boundaries when within ~0.15s (hold `Alt` to disable snapping).
11. **Frame-accurate clip export (server side).** `GET /clip/<scene>?a=5.0&b=7.0` runs
    `ffmpeg -ss a -to b` with a re-encode (stream-copy only cuts on keyframes, so it is not precise), caches it in
    `review/clips/`, and serves it. Used for the loop when the browser seek is not precise enough, and as a shareable
    artifact (download button).

## Phase 3: richer, more useful notes

12. **Note type** (timing / visual / text / narration / layout / other) and **priority** (must / nice). Optional fields,
    default blank, so existing notes stay valid.
13. **Frame snapshot.** "Attach frame" grabs the current frame to `review/frames/<id>.png` (canvas capture, or the
    server cuts it with ffmpeg at the exact time) and stores `frame:` on the note. `/revise` can open the image.
14. **Draw on the frame** (optional, later): a rectangle or arrow over the snapshot to point at the exact element.
    Saved as a second PNG; keep the box coordinates in the note.
15. **Auto-derived `anim`.** When the range is saved, compute which animation numbers it overlaps and store
    `anim: "7-9"` automatically. The agent gets the `studio timeline` coordinates for free.
16. **Edit and delete** notes in the page (today they can only be added).

## Phase 4: close the loop after revise

17. **Status buttons**: show the agent's `reply:` on each note, with Accept / Won't fix / Reopen. Writes `status` back.
18. **Before/after.** Before re-rendering a changed scene, keep the previous final as `final/<scene>.prev.mp4`.
    The page shows both side by side (synced playback, same range) for any note marked `done`.
19. **Per-scene sign-off.** A checkbox per scene ("looks good") and a progress bar (`19/28 accepted`).
    The `ship` skill then reports unaccepted scenes. This is review state only; it never touches storyboard `status`.
20. **Revise handoff.** A "Copy /revise command" button with the open-note count. Optionally write
    `review/.revise-requested` so a cloud/agent session can poll for it. The page itself never runs the agent.

## Phase 5: nice to have (only after using 1-4 for a while)

21. Playback speed (0.5x/1x/1.5x), jump to next/previous note, filter notes by scene/status/type.
22. Show the narration as live captions from the `.srt` on the full video.
23. Waveform of the narration under the timeline (helps judge audio-timing notes).
24. Export all open notes as Markdown for people who review outside the tool.

## Schema change (backward compatible)

```yaml
notes:
  - id: n_0007               # new, auto
    scene: s14_shared_cancel # or "all"
    at: "3.2-5.8s"           # scene-local; "beat N" and "anim N" still accepted
    anim: "7-9"              # new, auto-derived
    type: timing             # new, optional
    priority: must           # new, optional
    frame: frames/n_0007.png # new, optional
    note: "The cancel lines appear before the narration says shared."
    status: open
    reply: ""
```

Update `studio/schema.py` (loader tolerates missing new fields), `templates/review.yaml`, `AGENTS.md` Stage 4
(read `frame`, use `anim`), and the `revise` and `ship` skills (`ship` runs `studio review`).

## Suggested build order for the cloud session

Phase 0 (items 1-3) -> items 4-6 -> item 8 and 10 -> item 11 -> items 12, 15, 16 -> items 17-20. Open one PR per phase.
Tests: Range handler (206 + correct bytes), atomic notes write and round-trip, time mapping full <-> scene-local,
anim-overlap derivation, old `review.yaml` still loads.
