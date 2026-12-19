# Tools: Video Editing

| Tool | Used for |
|---|---|
| `Scripts/render_batch.py` | the batch: cut, render, QA, record, skip duplicates |
| `Scripts/render_short.py` | one render (FFmpeg + libass for captions; no other dependency) |
| `Skills/02-…/cut_short.py` | clip cutting |
| `Skills/07-…/qa_check.py`, `contact_sheet.py` | checks and review sheet |
| Remotion (optional) | richer graphics rendered by skill 05, then composited here as B-roll |
| Edits, DaVinci Resolve, CapCut, Blender | **not required**; if the user wants a hand-finish, export the clip and the plan and ask which app they have |

Known limits (say them): captions are timed from transcript lines, not per-word timing; the punch-in alternates on a fixed beat, it does not follow the face; no face tracking; transitions are hard cuts.

<!-- business:v2 -->
## Business content tools (v2)
`render_short.py` v2: zoom modes (alternate, push, none), pause tightening, framing keyframes, box and animated captions (pop, fade, slide), number colouring, three B-roll layouts, grade with shadow/highlight tints, grain, vignette, music arc and ducking, effects, end-card text, cover frame. `render_batch.py` passes pauses, picks catalogue music by category, and uses the renderer's own expected length for QA.

- `Scripts/caption_phrases.py` (`listen`, `check`): Roman-script captions per short. `listen` splits the short at real pauses and records, per phrase, the Telugu Whisper large-v3 heard in that window (loops trimmed and flagged) and the English meaning; the agent writes the captions with a confidence per line; `check` validates them (English letters only, no overlap, readable speed), writes the owner's review sheet and the resolved file `render_batch.py` uses. Runs in `.venv`. Tested on the user's dabbawala reel: rough Telugu heard in 11 of 12 phrases, 3 looped.
