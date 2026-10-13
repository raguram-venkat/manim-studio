# Checklist: one video through every feature

What a full run should look like, stage by stage, with the edge cases worth trying. Use it to check a new machine,
to test a change to `studio/` before merging, or just to learn what the tool does. Tick each box; if one fails, note
the step number.

Examples use `surface-integrals` (`projects/surface-integrals/`); any slug works.

## 0. Setup

```bash
git pull && source .venv/bin/activate
uv pip install -e .               # after pulling changes to studio/
pytest -q                         # all pass (the browser test skips without node + playwright)
studio doctor                     # every line ok
```

**Heavy files outside a synced folder** (OneDrive, Dropbox): put this in `.env` at the repo root (gitignored):
```bash
STUDIO_WORK_DIR=~/manim-videos/work
STUDIO_OUT_DIR=~/manim-videos
```
To keep an older project where it was, give it its own `projects/<slug>/studio.env` with
`STUDIO_WORK_DIR=project` and `STUDIO_OUT_DIR=project`.
- [ ] `studio config <old-slug>` → work and video inside the project, source "project file".
- [ ] `studio config <slug>` → work in `~/manim-videos/work/<slug>`, video `~/manim-videos/<slug>.mp4`, source
      "repo .env".

## 1. Script → storyboard (agent)

`studio new <slug>`, write `projects/<slug>/script.md`, then in Claude Code: `/storyboard <slug>`.
- [ ] The storyboard runs on Opus without `/model` (the skill switches by itself).
- [ ] `format.latex` is set only if the script has equations; voice engine and speed are as asked; a `seamless`
      scene lists its `handoff`.
- [ ] You review it, set `status: approved` and run `studio validate <slug>`.

## 2. Build scenes (agent)

`/clear`, then `/build-scenes <slug>`.
- [ ] Runs on Sonnet by itself.
- [ ] Every scene ends with PASS. `studio status <slug>` shows "check passed" for all, and `review: 0/N scenes
      signed off`.
- [ ] Only sources sit in `projects/<slug>/` when a work dir is set (`ls projects/<slug>`).

## 3. Ship

`/ship <slug>`, or by hand: `studio render <slug> && studio stitch <slug> && studio review <slug>`.
- [ ] Stitch prints its speed line and memory stays well under 1 GB (Task Manager or `top`).
- [ ] `<slug>.mp4`, `.srt` and `.timeline.json` are in the out folder.
- [ ] `/ship` ends with the review state: open notes and scenes not signed off.
- [ ] Stitch again → `N cached, 0 to encode`.

## 4. Interactive review

`studio review <slug> --serve` (opens http://127.0.0.1:8765). The page: [REVIEW_TOUR.md](REVIEW_TOUR.md). Try both
Chrome and Firefox.

**Server**
- [ ] A second server on the same port → a clear "can't listen" message; `--port 0` picks a free one.
- [ ] Ctrl+C stops it; restart and reload: everything is still there.

**Players and keys** (click a player first; it gets a blue outline)
- [ ] Scrubbing the full video seeks instantly.
- [ ] `Space`, `←/→` (frame number changes by 1), `Shift+←/→` (1 s), `J/K/L` (press `L` twice for 2×).
- [ ] Typing in a note box never triggers shortcuts.
- [ ] Playing one player pauses the other; speed 0.5×/1.5× works; captions and the waveform show.

**Pinning notes**
- [ ] Full video: `I`, a few frames, `O`, write, Save. The note is saved against the scene under the cursor, with a
      **scene-local** `at` and an `anim`.
- [ ] `I` inside a crossfade → the note goes to the **incoming** scene.
- [ ] In and out in two different scenes → a warning, and the range is clamped to the first scene.
- [ ] O before I → the range is swapped. Only I → a single point (`3.20s`).
- [ ] `at` typed by hand: `anim 4` → `anim: 4`; garbage → error toast, nothing saved. An empty note → error toast.
- [ ] The general note box → `scene: all`. Type and priority show as badges; `studio notes <slug>` lists `must`
      first.

**Loop, snapping, preview window, clip** (on a scene player)
- [ ] Handles snap to animation edges; `Alt` drags freely; the floating preview loops while you drag.
- [ ] `P` with pad 1 s stays inside [in−1, out+1]; at the very start of a scene the pad clamps at 0.
- [ ] "Precise clip" plays the exact cut; the download is exactly that long.

**Frames and drawing**
- [ ] "frame" ticked → a thumbnail on the card; draw a box and an arrow, undo one, save; they survive a reload.

**Edit, delete, files changed on disk**
- [ ] Inline edit and delete (with a confirm dialog).
- [ ] Start editing a note, then change the same note in `review.yaml` in an editor → "changed on disk"; your draft
      is kept.
- [ ] An old `review.yaml` without ids (e.g. `projects/binary-search`) → ids are added on first load
      (`git diff` shows only `id:` lines; `git checkout` the file afterwards).
- [ ] A broken `review.yaml` (`status: maybe`) → `studio validate <slug>` names the error and the page shows an
      error rather than crashing.

**Header**
- [ ] Sign off 2 scenes → 2/N; it survives a reload; `studio status` agrees.
- [ ] `notes.md` → open notes only. "Copy /revise" → clipboard has `/revise <slug>`, and
      `review/.revise-requested` exists in the work folder.
- [ ] Filters and `[` / `]` work.

## 5. Revise loop (agent)

Leave a few notes open (one `must`, one with a frame and a box, one made on the full video). Then `/revise <slug>`,
then "render and stitch".
- [ ] `must` notes go first; the agent uses `anim` (`studio preview ... --anims X-Y`) and looks at the frame.
- [ ] Each note becomes `done` with a one-line `reply`. The agent never sets accepted/wontfix, never deletes notes
      and never touches `signed_off`.
- [ ] Only changed scenes re-render; stitch re-encodes only their pieces; `final/<scene>.prev.mp4` exists.

Back in the page:
- [ ] Replies show with Accept / Won't fix / Reopen; before/after plays in sync for a revised scene.
- [ ] Accept one, Reopen one, Won't fix one → `review.yaml` matches.
- [ ] Sign off everything → N/N; `/ship` reports nothing outstanding.

## 6. Fallbacks and cleanup

- [ ] `studio review <slug>` (no `--serve`) still writes the static page.
- [ ] `git status` shows only `projects/<slug>/` sources and `review.yaml` (plus any `studio.env`); nothing from
      the work or out folders is tracked.
