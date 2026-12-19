# Input schema: Shorts Extraction

| Input | Source | Default |
|---|---|---|
| `Analysis/transcript.json`, `pauses.json`, `analysis.json` | skill 01 | required |
| `count` | user or `Config/settings.json` `shorts.count` | 3 |
| `min_seconds`, `target_seconds`, `max_seconds` | same | 20 / 35 / 60 |
| `audience`, `criteria` | user, or `analysis.json` audience | from analysis |
| `timestamps` | user may name exact ranges to use | none; if given, validate and use them |
| `allow_overlap` | user | false |
