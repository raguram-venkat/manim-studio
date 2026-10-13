# Review page: a tour

`studio review <slug> --serve` opens the page in your browser. Everything you do there (notes, sign-offs,
accept / reopen) is written straight into `projects/<slug>/review.yaml`, which `/revise <slug>` then works from.
Keep the terminal open while you review: the page talks to that server, and if it stops, the page shows
"Can't reach the review server". Restart the command and reload.

The page is one column of players (the full video, then one card per scene) with the notes list on the right.
Keyboard keys act on the player with the blue outline; click a player to make it the active one.

## The whole page

![Review page overview](img/review-overview.png)

| # | What | Use it to |
|---|------|-----------|
| 1 | Sign-off progress | See how many scenes you've marked "signed off" (looks good). |
| 2 | **Copy /revise** | Copy `/revise <slug>` (with the open-note count) to paste into the agent. Also flags a revise request in `review/.revise-requested`. |
| 3 | Speed | Default playback speed for every player (0.5×, 1×, 1.5×). |
| 4 | notes.md | All notes as Markdown, for sharing with someone outside the tool. |
| 5 | **?** | Keyboard shortcuts (listed below). |
| 6 | General note | A note about the whole video (saved as `scene: all`), e.g. pacing or tone. |
| 7 | Full video | The stitched mp4 with live captions. A note made here is saved against **the scene under the cursor**, in that scene's own time, so the agent never has to subtract offsets. |
| 8 | Transport bar | Play, frame steps, mark in/out, loop. Same controls as on each scene card (see below). |
| 9 | Full-video timeline | One block per scene, plus narration cues and existing notes. Click to jump. |
| 10 | Now playing | Where you are: scene and time, the narration line being spoken, the storyboard beat and the animation number. |
| 11 | Note form | `at` fills itself from your in/out marks (typing `At 7s` works too). Pick a type and priority, tick **frame** to attach a still of that moment, then **Save note** (or Ctrl+Enter). With **frame** ticked, the drawing tool opens right after saving. |
| 12 | Notes filters | Filter by scene, status or type. **‹ prev / next ›** (or `[` / `]`) jump to the previous or next note in viewing order (scene by scene, then by time) and select its range. They stop at the first and last note. Notes without a time (like general notes) are skipped. |
| 13 | Note card | One per note. Buttons depend on its state (see "Note cards"). |

## One scene card

![A scene card with an in/out range marked](img/review-scene.png)

| # | What | Use it to |
|---|------|-----------|
| 1 | Scene id and class | Which storyboard scene this is. A yellow **check failed / stale** badge appears next to it only when the scene's `studio check` result is not a pass (e.g. you edited it after rendering); normally there's no badge. |
| 2 | Goal | The storyboard's one-sentence goal: what this scene should teach. Judge the scene against it. |
| 3 | **signed off** | Tick when the scene looks good. Counts towards the progress bar; `/ship` reports scenes still unticked. It's your own checklist: it never blocks rendering, stitching or shipping, and nothing changes it but you. |
| 4 | Player | The scene's final render. Click it to load it and make this the active player. |
| 5 | Play / ±1 frame | Play or pause, and step one frame back or forward. |
| 6 | **I** / **O** | Mark the in and out points of the moment you're commenting on. The range shows on the timeline and fills the note's `at`. |
| 7 | **Loop** + pad + speed | Play only the in/out range, over and over. The pad (±0.5 s / ±1 s) adds a lead-in and lead-out, so you see what comes before and after. |
| 8 | **Precise clip** | Ask the server for a frame-exact cut of the range. It opens in a small floating preview with a download link. |
| 9 | Time readout | Scene-local seconds and frame number. |
| 10 | Timeline | Top to bottom: numbered animation blocks (the same numbers as `studio timeline`), narration lines, existing notes, and the audio waveform. Click anywhere to jump there. |
| 11 | In/out handles | Green = in, orange = out. Drag to adjust; they snap to animation boundaries (hold Alt to turn snapping off). |
| 12 | Now playing | Narration line, beat and animation number at the playhead. |
| 13 | Note form | Already filled with `3.20-5.80s` from the marks. Saving also works out which animations the range covers (`anim: "5-7"`), so the agent knows exactly what to change. |

When a scene has been re-rendered after a revise, its card also shows a **Before / after** button. It plays the
previous and the current render side by side.

## Note cards

| Button | Shown when | Does |
|--------|------------|------|
| Jump | the note has a scene | Seeks that scene's player to the note's range. |
| Edit / Delete | always | Change or remove the note. |
| Draw | the note has a frame | Opens the frame to mark the exact element (below). |
| Accept / Won't fix | the agent set it `done` | Close it: the fix is good, or you've decided not to change it. The agent's reply is shown above the buttons. |
| Reopen | it isn't `open` | Send it back to the agent. |

Status flow: `open` (you) → `done` with a one-line reply (agent) → `accepted` or `wontfix` (you), or back to `open`.

## Drawing on a frame

![Drawing a box on a note's frame](img/review-draw.png)

| # | What | Use it to |
|---|------|-----------|
| 1 | Tool | Rectangle or arrow. |
| 2 | Undo | Remove the last mark. |
| 3 | Save | Stores the marks on the note (`boxes`, plus an annotated PNG) so the agent sees exactly which element you mean. |

The dialog opens by itself after you save a note with **frame** ticked. To reopen it later, click the frame thumbnail or **Draw** on the note card.
| 4 | Canvas | Drag on the frame to draw. |

## Keyboard

Keys act on the active (outlined) player.

| Key | Does |
|-----|------|
| Space | Play / pause |
| ← / → | Back / forward one frame |
| Shift + ← / → | Back / forward one second |
| J / K / L | Shuttle backwards / stop / forwards (press J or L again to go faster) |
| I / O | Mark in / mark out |
| P | Loop the in/out range |
| [ / ] | Previous / next note |
| < / > | Slower / faster |
| N | Write a note |
| Esc | Close a dialog, or clear the marks |

## A typical pass

1. Watch the full video once at 1× with captions. Write general notes (6) for anything about the whole video.
2. Go scene by scene. When something is off, press **I** just before it and **O** just after, then **P** to loop it.
3. Write what should change, choose a type and **must** / **nice**, and tick **frame** if it's visual. Save.
4. Tick **signed off** on scenes that are fine.
5. Click **Copy /revise** and paste it to the agent. When it's done, reload: replies appear on the note cards.
   Accept, mark won't fix, or reopen each one.
