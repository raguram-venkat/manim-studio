# Review UI: frontend design

Vanilla JS, no build step, no CDN. Served by `studio review <slug> --serve` from `studio/review_ui/`.
API: [REVIEW_API.md](REVIEW_API.md). Feature list: [REVIEW_UI.md](REVIEW_UI.md).

## Files

```
studio/review_ui/
  index.html   shell: header (progress, revise button, filters, md link), #full, #scenes, #notes, #pip, #draw-modal, <template>s
  app.css      layout; .player.active outline; timeline lanes; modal and PiP; dark theme
  core.js      pure functions only, UMD tail: window.Core / module.exports (unit-tested with node --test)
  app.js       all DOM code in one IIFE, split into the sections below
tests/js/core.test.js       node --test, require('../../studio/review_ui/core.js')
tests/js/smoke.mjs          Playwright (global node module) smoke test, driven by tests/test_review_ui.py
```

## core.js (pure)

| Signature | Edge cases |
|---|---|
| `frameOf(t, fps)` → `Math.floor(t*fps + 1e-6)` | float noise (0.1*30) |
| `frameTime(f, fps)` → `(f+0.5)/fps` | seek to mid-frame so you never land on the previous frame |
| `fmtTime(t, fps)` → `"12.40s · f372"` | negative or NaN → `"–"` |
| `fullToLocal(timeline, t)` → `{scene, local}\|null` | uses the last entry with `start<=t` (a fade overlap belongs to the incoming scene); clamps local to `[0, end-start]`; t past the end → the last scene |
| `localToFull(timeline, scene, local)` → number\|null | unknown scene → null |
| `animAt(anims, t)` → n\|null | half-open `[start,end)`; a gap → null |
| `animsIn(anims, a, b)` → `[n]` | overlap test `s<b && e>a`; when `a==b`, uses `animAt` |
| `animLabel(ns)` → `"7-9"` / `"7"` / `""` | |
| `cueAt(cues, t)` → cue\|null | |
| `beatSpans(beats, duration)` → `[{i,start,end}]` | weighted by word count (`max(1, words)`); empty → `[]` |
| `beatAt(spans, t)` → i\|-1 | the UI says "≈ beat 2/5" |
| `boundaries(anims)` → sorted unique starts and ends | |
| `snap(t, bounds, tol=0.15)` → t' | nearest bound within tol, otherwise t |
| `padRange(a, b, pad, dur)` → `{a,b}` | clamped to `[0,dur]`; swapped if reversed |
| `loopTarget(t, a, b, fps)` → a\|null | a when `t>=b-0.5/fps` or `t<a-0.25` |
| `parseRange(s)` → `{a,b}\|null` | `"3.2-5.8s"`, `"3.2s"`, `"3.2 – 5.8"`, swapped order; rejects negatives and NaN; `"anim 7"`/`"beat 2"` → null |
| `formatRange(a, b)` → `"3.20-5.80s"` or `"3.20s"` | |
| `parseSubs(text)` → `[{text,start,end}]` | SRT and VTT; BOM; CRLF; `,` or `.` millis; optional hours; multi-line text; index lines; WEBVTT header and NOTE blocks |
| `filterNotes(notes, {scene,status,type})` | `''` = any |
| `noteNeighbor(notes, scene, t, dir)` → note\|null | sorted by `parseRange(at).a`; wraps |
| `openCount(notes)`, `progress(scenes)` → `{done,total,pct}` | |
| `reviseCmd(slug)` → `"/revise <slug>"` | |
| `downsample(peaks, w)` → array(w) | max per bucket |

## app.js sections

- **Api**: `get(path)`, `send(method, path, body)`. Throws on non-2xx and shows a toast with `error`.
- **Store**: `{project, notes, filters, active}`. `load()`, `refreshNotes()`, `on('notes', fn)`. Every mutation goes
  through `Store.mutate(promise)`, which then calls `refreshNotes()`. A window `focus` listener (debounced 500 ms)
  refreshes notes and reloads the project if any note became `done`.
- **Player** (one per video: the full video and each scene):
  - methods: `mount()`, `unmount()`, `play()`, `pause()`, `toggle()`, `step(frames)`, `seek(t)`, `shuttle(dir)`,
    `mark('in'|'out')`, `setLoop(on, pad)`, `setRate(r)`, `local()` → `{scene, t}`;
  - it owns a Timeline, a NoteBox, a ContextPanel, and an rVFC loop with a timeupdate fallback;
  - custom controls (native controls swallow Space and the arrow keys): play, -1f, +1f, I, O, loop + pad select
    (0 / 0.5 / 1 s), speed, "precise clip" (opens `/clip/<scene>?a=&b=` in the PiP and offers a download link),
    and a time readout `12.40s · f372`.
- **Timeline**: absolutely positioned DOM lanes:
  - lanes: anims (labelled `n`), cues, note markers, in/out handles, over a waveform `<canvas>`;
  - dragging a handle uses pointer capture and `Core.snap` (Alt disables it), drives the Pip, and calls
    `onRange(a,b)`;
  - clicking a segment seeks to it;
  - the waveform loads lazily from `/api/waveform/<scene>`.
- **NoteBox**: global (`scene: all`) plus one per scene. Fields: range text (prefilled from in/out, editable), type,
  priority, note text, and an "attach frame" checkbox. Save posts to `/api/notes`, then, if checked, posts
  `/api/frame`. From the full player the note is saved against `fullToLocal(in)` with a scene-local range; if in
  and out are in different scenes, it warns and clamps to the in scene.
- **ContextPanel**: `scene · 3.2s`, the current cue text, "≈ beat k/n: <beat text>", and `anim n`. Updated at most
  every 100 ms.
- **NoteList**: filtered cards showing the scene, `at`, the server-derived `anim`, type, priority, the frame
  thumbnail, the note text and the reply. Buttons: Jump, Edit (inline), Delete, Draw (needs a frame), Accept, Won't
  fix, Reopen. It never re-renders a card that is being edited. Filters: scene, status, type. Next/prev note
  buttons.
- **Pip**: one shared fixed-position `<video muted>`. `show(url, a, b)`, `update(a, b)`, `hide()`. It loops `[a,b]`
  with its own rVFC and is shown while dragging handles or with the loop on. On hide it releases the decoder
  (`removeAttribute('src')`, `load()`).
- **DrawModal**: `open(note)` loads the frame PNG into a canvas at its natural size, with rect and arrow tools. Save
  posts `{png: canvas.toDataURL(), boxes}` (normalized 0..1) to `/api/frame/<id>/annotated`.
- **BeforeAfter**: for scenes with a `prev_url` that have a note marked `done`, a "Before / after" button opens two
  synced players (right side = master); the slave follows play, pause, seeked and ratechange and corrects drift
  above 2 frames.
- **Header**:
  - sign-off checkbox per scene (`POST /api/signoff`), progress bar `k/N signed off`;
  - "Copy /revise <slug> (N open)" copies, then `POST /api/revise-request`;
  - filters, a `notes.md` link, and a speed selector.
- **Lazy**: an IntersectionObserver (`rootMargin: 800px`) mounts scene players and unmounts them when they are far
  off-screen; at most 8 mounted (LRU).

## Keyboard

One `document` keydown listener in the capture phase. It ignores the event when the target is an
`input, textarea, select, [contenteditable]`, when Ctrl or Meta is held, or when a modal is open (only `Esc` gets
through). When it handles a key it calls `preventDefault()`. It acts on the **active** player: the last one
clicked, focused or played (`.player.active` outline). Playing one player pauses the others.

| Key | Action |
|---|---|
| Space | play / pause |
| K | pause, reset shuttle |
| I / O | mark in / out |
| ← / → | ±1 frame (pauses first) |
| Shift+← / → | ±1 s |
| J / L | shuttle back / forward; repeated presses go 1→2→4×. Reverse is emulated with stepped seeks because Chromium has no negative playbackRate |
| P | loop toggle |
| [ / ] | previous / next note |
| < / > | speed 0.5 / 1 / 1.5 |
| N | focus the player's note text |
| Esc | close modal or PiP, clear marks |

## Pitfalls

1. **Seeking needs HTTP Range** (206 responses). Without it, Chromium snaps `currentTime` back to 0.
2. **Seeks decode from the previous keyframe.** Seek to `frameTime(f)`, coalesce seeks (only the latest pending
   target runs, applied on `seeked`), and use `/clip` for frame-exact ranges.
3. **timeupdate fires about every 250 ms**, so a loop driven by it overshoots. Use rVFC, with timeupdate as a
   fallback.
4. **Focus:** call `blur()` after button clicks so Space doesn't re-click the button, and give `.player`
   `tabindex=0`.
5. **Memory:** `preload="metadata"`, at most 8 mounted players, only one playing, and release decoders on unmount.
6. **Concurrent edits:** keep drafts per note id. If the note changed on disk while it was being edited, show
   "changed on disk" instead of overwriting the draft.
7. **Stale media after a re-render:** add `?v=<load time>` to media URLs on every project load.
8. **Fade overlap:** the later scene wins, with a unit test.
9. **Canvas:** the media is same-origin, so `toDataURL` works; map pointer coordinates by the rect scale.
10. **Clipboard:** use `navigator.clipboard`, with an `execCommand('copy')` fallback.
11. **Before/after with different durations:** clamp the slave and pause it when it passes its end.
