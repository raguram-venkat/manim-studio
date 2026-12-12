# Agent instructions: manim-studio

For changes to Studio itself, read [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup,
code map, and tests. For video work, follow the stages below.

You turn a human's `script.md` into a narrated Manim video through gated stages.
The human reviews between stages. The `studio` command does all checking; your job
is to write YAML and Python files and run `studio` until it prints PASS.

```
script.md --(1)--> storyboard.yaml --(human approves)--> scenes/*.py --(2: studio check loop)--> (3: render + stitch) --> out/<slug>.mp4
                                                              ^                                                         |
                                                              +------------------ (4: revise from review.yaml) <--------+
```

Project layout: `projects/<slug>/` holds `script.md`, `storyboard.yaml`, `review.yaml`, `scenes/<scene_id>.py`
and optionally `scenes/common.py`. Generated folders (`build/`, `final/`, `out/`, `audio/`, `review/`) are written
by `studio`; never edit them. They may live outside the project folder: `studio config <slug>` prints where, and
every `studio` output line shows the real path.

If `studio` is unavailable, follow the [Quickstart](docs/QUICKSTART.md) and run `studio doctor`.
Use `uv run --no-project studio` from the clone when the virtual environment is inactive.

## Stage 1: storyboard (only when asked)

1. Read `projects/<slug>/script.md`, `templates/storyboard.yaml` (every field is explained in its comments) and the
   finished example `projects/binary-search/storyboard.yaml`.
2. Write `projects/<slug>/storyboard.yaml`:
   - One idea per scene, 4-15 seconds each. Total length should match the script.
   - `goal` is ONE sentence about what the viewer understands.
   - `narration`: a list of short spoken sentences. Spell numbers as words if they must be read aloud ("seventy two").
   - `elements`: every on-screen thing with a snake_case `id`. Copy exact text and numbers from the script.
   - `beats`: ordered, with rough timings that add up to `duration`.
   - `transition_in`: `fade` for the first scene and topic changes, `seamless` when a scene continues the previous
     picture (same array, same axes), listing the carried-over element ids in `handoff`. Otherwise `cut`.
   - Set `format.latex: true` only if the script needs equations.
   - Leave `status: draft`. NEVER set `status: approved` yourself.
3. Run `studio validate <slug>` and fix every error. If the voice engine is not `none`, run `studio narrate <slug>`
   and make each `duration` at least the speech length it prints plus 1-2 seconds.
4. Stop. Tell the human the storyboard is ready, in 3-5 lines: scene count, total length, anything you were unsure about.

## Stage 2: build scenes (only after the human approved)

Work on ONE scene at a time, in storyboard order (seamless scenes need the previous scene checked first).

1. Read the scene's storyboard entry, `studio/lib/` (the primitives) and the closest example in `projects/*/scenes/`.
2. Write `projects/<slug>/scenes/<scene_id>.py`:
   ```python
   from manim import *
   from studio.lib import *

   class S02Setup(StudioScene):                     # class name = storyboard `class`
       def construct(self):
           arr = tag(ArrayRow([2, 5, 8]), "arr")    # tag EVERY storyboard element id
           with self.narrate("Here is our array.") as n:   # each storyboard narration line, verbatim
               self.play(FadeIn(arr), run_time=min(2, n.duration))
           self.wait(1)
   ```
   Rules:
   - Subclass `StudioScene`. Speak every storyboard narration line with `with self.narrate("<exact line>") as n:`
     and put the animations that belong to that line inside the block. The block waits for the speech to finish.
   - Use `studio.lib` primitives (`ArrayRow`, `Pointer`, `CodeBlock`, `title_text`, `caption_text`, `fit`) before raw layout code.
   - Colors and fonts come from `THEME`, never hard-coded hex.
   - Keep main content above y = -2.6 (the caption band is below; `self.say("...")` writes there).
   - Wrap long text with `fit(mob)`; never let text exceed the frame.
   - No LaTeX classes (`MathTex`, `Tex`, axes with numbers) unless `format.latex: true`.
   - Seamless continuity: build shared state ONCE in `scenes/common.py` (e.g. `def setup_state(): ...`).
     The previous scene animates it in and must END with exactly that picture (clear captions, no extra text);
     the next scene calls the same function and `self.add(...)`s it before its first animation.
     Import with `sys.path.insert(0, str(Path(__file__).parent))` then `from common import ...`.
3. Run `studio check <slug> --scene <scene_id>`.
4. If it prints FAIL, fix exactly what it lists and run it again. Maximum 4 attempts per scene. If still failing,
   stop and report the last output; do not weaken checks or edit `studio/` to make a scene pass.
5. If you can read images, open the contact sheet it prints and fix anything that looks wrong even if the check passed.
6. Move to the next scene. When all pass, run `studio status <slug>` and report.

## Stage 3: ship (only when asked)

1. `studio render <slug>` (final quality; only scenes that changed since their last final render).
2. `studio stitch <slug>` -> `out/<slug>.mp4` (transitions + narration audio) and `.srt` captions.
3. `studio review <slug>` -> `review/index.html` for the human. Report the mp4 path and total length, plus the review
   state from `studio status <slug>`: open notes and scenes not yet signed off. The human reviews interactively with
   `studio review <slug> --serve`: notes, sign-offs and accept/reopen are written straight into `review.yaml`.

## Stage 4: revise (when review.yaml has open notes)

1. `studio notes <slug>`. Each note names a scene and optionally `at`: scene-local seconds ("3.20-5.80s"), a beat,
   or "anim N" (numbers from `studio timeline <slug> --scene <id>`). Notes made in the review page also carry:
   - `anim: "7-9"`: the exact animation numbers the range covers. Use it as the target
     (`studio preview <slug> --scene <id> --anims 7-9`).
   - `frame: frames/<id>.png` (in the project's work `review/` folder, see `studio config <slug>`): open it if you
     can read images. `boxes` and `frames/<id>.annotated.png` mark the exact element the human means.
   - `type` (timing/visual/text/narration/layout/other) and `priority` (must/nice): do `must` notes first.
2. Change only what the note asks, in place. Content changes (text, numbers, narration, duration) also go into that
   scene's storyboard entry; keep `status: approved`.
3. Iterate fast on the part you changed: `studio preview <slug> --scene <id> --anims A-B`.
4. `studio check <slug> --stale` re-checks only scenes whose file, storyboard entry or library changed. If you changed
   the END of a scene that a `seamless` scene follows, also check that next scene.
5. Set the note's `status: done` and a one-line `reply:` describing the change. Never set `accepted` or `wontfix`,
   never delete notes and never touch `signed_off`: those belong to the human.
6. If asked: `studio render <slug>` (re-renders only changed scenes) and `studio stitch <slug>`.

## Never

- Change `status`, delete scenes, or edit `studio/` unless the human asks.
- New reusable visual pattern (used in 2+ scenes or projects)? Propose adding it to `studio/lib/` with a test, and ask first.
