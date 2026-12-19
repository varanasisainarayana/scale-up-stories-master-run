# Tools: Shorts Extraction

| Tool | Used for |
|---|---|
| `Scripts/validate_shorts.py` | checks each short against the transcript, pauses, length limits, overlaps |
| `Scripts/cut_short.py` | cuts a clip from the master, snapping edges to pauses within 0.3 s (the master is read only) |
| `mr.py record / approve / reject / set-state` | state and approvals |
| `ffmpeg` | cutting; `ffprobe` for durations |
| Claude | choosing and explaining moments |

<!-- business:v2 -->
## Business content tools (v2)
| Tool | Use |
|---|---|
| `Scripts/find_moments.py` | Heuristic shortlist of candidate shorts with scores, reasons and warnings. Never a decision. |
