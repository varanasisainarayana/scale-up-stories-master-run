# Tools: Content Analysis

| Tool | Used for | If missing |
|---|---|---|
| `whisper-cli` (whisper.cpp) + ggml model | transcription | `brew install whisper-cpp`; download a model, set `transcription.model_path` in `Config/local.json`. Larger models (medium, large-v3) are better for Telugu-English. |
| `ffmpeg` / `ffprobe` | audio extraction, pause detection | `brew install ffmpeg` |
| `Scripts/transcribe.py` | picks the engine (`--engine auto|mlx|whisper-cpp`); writes transcript.json | — |
| `Scripts/whisper_mlx.py` | Whisper large-v3 (MLX) in `.venv`, plus a re-listen pass over gaps of 1.5 s or more; called by transcribe.py | `.venv` with `mlx-whisper==0.4.3` and the cached `mlx-community/whisper-large-v3-mlx` model |
| `Scripts/pauses.py` | silence detection (cut points) | — |
| `Scripts/script_diff.py` | script vs transcript | — |
| Claude itself | reading, claims, ranking, interview questions | — |
| Chrome (optional) | looking up a public fact the video states | read-only research; cite the URL |

No tool here talks to the network except the optional fact lookup.

<!-- business:v2 -->
## Business content tools (v2)
| Tool | Use |
|---|---|
| `Scripts/classify_content.py` | Heuristic first draft of category, tone, speaker mode, facts and entity candidates. A starting point only. |
| `Scripts/plan_beats.py` | For one clip: sentence-by-sentence suggestions of visual treatment (growth chart, founder card, map, comparison, timeline, share, lesson card, flow, number card), the data each needs, what the speaker actually said, and what is missing. Used by skills 05 and 06. |


## Telugu-English transcription (large-v3)
- `mlx` engine: English mode (`--lang auto` means `en`). On Telugu-English speech it returns an **English rendering** of the meaning with timestamps. Tested on the user's five edits (36 to 92 s each, and a 5.4-minute join): coherent, no loops, 3 to 4 times faster than real time, about 2.5 GB of memory. A one-hour podcast is therefore roughly 15 to 20 minutes.
- Telugu mode (`--lang te`) was tried and rejected: it loops on one word and transliterates English words into Telugu script. Do not use it for the transcript of record.
- Segments with `flags` (`loop`, `low_confidence`, `maybe_noise`) must be re-listened to or skipped. Figures in the text are not verified; check them against the script or an on-screen source.
- The text is what to read for content and timing, and it is never shown on screen. Captions are made per short in Skill 06 (`caption_phrases.py`): the Telugu is listened to again, phrase by phrase, and the agent writes the Roman-script line from what was heard plus this meaning.
