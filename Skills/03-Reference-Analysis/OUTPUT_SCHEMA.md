# Output schema: Reference Analysis

In `References/Reference-Videos/<name>-scan/`: `measures.json`, `frames/`, `sheet-N.jpg`. Beside it, `<name>-analysis.md` and `<name>-analysis.json`:
```json
{
  "reference": "file name",
  "measured": {"aspect": "1080:1920", "fps": 30, "duration": 58.2, "cuts_per_minute": 28, "lufs": -14.1, "mean_luma_0_255": 101, "mean_saturation": 32},
  "observed": {
    "framing": "speaker chest-up, close, centred",
    "captions": {"position": "lower middle", "words_per_line": "2-4", "case": "upper", "colors": "white, key word yellow", "animation": "pop-in"},
    "broll": {"kinds": ["stock", "number card", "logo"], "layout": "full screen", "share_pct_estimate": 50, "stamp_text": true},
    "transitions": ["hard cut"], "grade": "cool, contrasty", "hook": "cold open on cinematic shot", "ending": "speaker, question"
  },
  "audio": {"assessed": "loudness only", "music": "unknown"},
  "principles": ["something new on screen every 1-3 s", "key word of each caption is the accent colour"],
  "rights_flags": ["contains studio film clips: do not reuse"]
}
```
