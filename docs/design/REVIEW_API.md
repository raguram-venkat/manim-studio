# Review server API contract

Implemented in `studio/review_server.py` and `studio/notes.py`. Where the implementation refined the original contract:
- `POST /api/notes` returns 201.
- An `at` time range is normalized to `"0.50-1.50s"`; `at: "anim 7"` / `"anim 7-9"` fills `anim` directly.
- `PATCH` rejects unknown fields (400) and ignores `id`, `scene`, `anim` (so a whole note can be sent back).
- Reading notes (`GET /api/notes`, the page load) assigns ids to old notes that have none and saves the file, so they
  can be edited and deleted.
- `/media/out/` serves only `<slug>.mp4`, `<slug>.srt`, `<slug>.timeline.json` and `captions.vtt` (the out folder
  may be shared by several projects).
- Request bodies are capped at 5 MB (413).

Server: `studio review <slug> --serve [--port 8765] [--no-open]`. `ThreadingHTTPServer` bound to `127.0.0.1`.
Every request re-reads `review.yaml`, so edits by `/revise` show up after a refresh. Without `--serve`, today's static
page is unchanged.

| Method + path | Purpose | Body / response |
|---|---|---|
| `GET /` and `/ui/<file>` | the app (`studio/review_ui/*`) | static |
| `GET /media/<kind>/<name>` | video, png, srt/vtt with **HTTP Range** (206, `Content-Range`, 416 on bad range). Kinds: `final`, `prev`, `check`, `sheet`, `out`, `frames`, `clips` → mapped to fixed folders, file names validated (no `/`, no `..`) | bytes |
| `GET /api/project` | everything the page needs (shape below) | JSON |
| `GET /api/notes` | notes list | `[note]` |
| `POST /api/notes` | create; server assigns `id`, derives `anim` from `at` | note in → note out |
| `PATCH /api/notes/<id>` | edit any field (`note`, `at`, `type`, `priority`, `status`, `frame`, `boxes`) | partial → note |
| `DELETE /api/notes/<id>` | delete | 204 |
| `POST /api/signoff` | `{scene, ok}` → stored in `review.yaml` `signed_off: [ids]` | `{signed_off}` |
| `POST /api/frame` | `{note_id, scene, t, source: "final"\|"full", }` → ffmpeg cuts an exact PNG to `review/frames/<id>.png`, sets `frame` on the note | note |
| `POST /api/frame/<id>/annotated` | `{png: "data:image/png;base64,…", boxes:[{kind: rect\|arrow, x0,y0,x1,y1}]}` (0..1 coords) → `frames/<id>.annotated.png`, `boxes` on the note | note |
| `GET /clip/<scene>?a=&b=` | frame-exact re-encode `[a,b)` of that scene's final (or check) render, cached in `review/clips/` by (scene file mtime, a, b) | mp4 (Range) |
| `GET /api/waveform/<scene>` | peaks for the scene's audio, 200 per second, cached | `{peaks:[0..1], rate, duration}` |
| `GET /media/out/captions.vtt` | `.srt` converted to WebVTT | text |
| `GET /api/notes.md` | open notes as Markdown | text |
| `POST /api/revise-request` | writes `review/.revise-requested` (time + open-note count) | `{open}` |

`/api/project` returns:
```
{slug, title, fps, video: {url, duration} | null, captions_url | null,
 timeline: [{scene, start, end, fade_in}],                // full-video seconds, from out/<slug>.timeline.json
 scenes: [{id, cls, goal, duration, transition_in, narration, beats, state,
           movie_url, prev_url, sheet_url,
           anims: [{n, kind, start, end}],                  // scene-local seconds, = `studio timeline` numbers
           cues: [{text, start, end}],                      // from final/<id>.json, else check narration
           signed_off}],
 notes: [note], open_count, accepted_count}
```
A note is: `{id, scene, at, anim, type, priority, frame, boxes, note, status, reply}`. `status` is one of
`open | done | accepted | wontfix`; "Reopen" sets it back to `open`.

**Backward compatibility:** all new fields are optional. `schema.load_review` accepts files without them.
Ids are `n_0001…`, assigned on the first write. Writes are atomic (temp file + `os.replace`) under a lock, and the
leading comment header plus any unknown top-level keys are kept.


## Facts the contract relies on (checked against the code)

- **Anim numbers** are the runner's `check.json["render"]["timeline"][i]["n"]`, counted from 0 and including
  waits (`self.wait()` runs as `play(Wait())`). They're the same numbers `studio timeline` prints and
  `studio preview --anims A-B` takes. Times are scene-local seconds with 2 decimals.
- **Narration cues:** `final/<id>.json["narration"] = [{text, start, end, audio}]` (scene-local); before a final
  render, `check.json["render"]["narration"]` has the same shape.
- **fps** isn't in the reports; get it with `studio.stitch.probe(path)["fps"]`.
- **Media folders** (from `studio.config.ProjectPaths`): `work/final/<id>.mp4`, `work/final/<id>.prev.mp4` (new),
  `work/build/<id>/sheet.png`, the check movie path in `check.json["render"]["movie"]`, `out/<slug>.mp4`,
  `out/<slug>.srt`, `out/<slug>.timeline.json` (new), `work/review/frames/`, `work/review/clips/`.
  `review.yaml` lives in the project source folder (`sb.root`).
- `schema.NOTE_STATUSES` is already `("open", "done", "accepted", "wontfix")`.
- `yaml.safe_dump(..., sort_keys=False)` keeps key order but drops comments, so `notes.py` keeps the file's leading
  comment block itself and writes it back unchanged.
- **Scene start offsets:** stitch's `pl.starts[i]` is where scene i begins in the full video. A crossfaded scene
  begins where its crossfade begins, so it overlaps the previous scene by `fade_seconds`. `timeline.json` entries:
  `{scene, start, end, fade_in}` where `end = start + scene video length` and `fade_in` is true when this scene
  crossfades in. When ranges overlap, the later scene wins.

## Notes file shape (backward compatible)

```yaml
# ...header comments kept as-is...
signed_off: [s01_intro]        # new, optional
notes:
  - id: n_0007                 # new, auto
    scene: s14_shared_cancel   # or "all"
    at: "3.20-5.80s"           # scene-local; "beat N" and "anim N" still accepted
    anim: "7-9"                # new, auto-derived from at + the scene's check timeline
    type: timing               # new, optional: timing|visual|text|narration|layout|other
    priority: must             # new, optional: must|nice
    frame: frames/n_0007.png   # new, optional (relative to work/review/)
    boxes: [{kind: rect, x0: 0.1, y0: 0.2, x1: 0.4, y1: 0.5}]   # new, optional
    note: "..."
    status: open               # open|done|accepted|wontfix
    reply: ""
```
Validation errors return HTTP 400 with `{"error": "..."}`. Unknown note ids return 404.
