# Output schema: Style Management

`Styles/<id>/style-config.json` (validated by `validate_style.py`):

| Section | Keys (all values explicit) |
|---|---|
| `format` | `aspect` 9:16/4:5/1:1/16:9, `width`, `height`, `fps` 24-60, `crf`, `reframe` crop-center/blur-fill |
| `typography` | `font`, `caption_size`, `weight`, `case` upper/none, `outline`, `color`, `highlight`, `y_pct` (% from the top where captions sit) |
| `captions` | `on`, `words_per_group`, `highlight_keyword`, `animation` pop/none |
| `editing` | `cut_every_seconds` (0 = none), `zoom_pct`, `transitions`, `pace`, `open_on_speaker_seconds` |
| `broll` | `enabled`, `max_cover_pct`, `kinds`, `layout`, `first_seconds_clear`, `last_seconds_clear`, `stamp{on,font,size,upper,color,accent}`, `rules` |
| `audio` | `music`, `music_db`, `sfx`, `lufs`, `true_peak_db`, `voice_enhance` |
| `visuals` | `grade{contrast,saturation,brightness}`, `vignette`, `overlays` |
| `branding` | `logo`, `watermark`, `accent` |
| `intro_outro` | `hook_text`, `hook_seconds`, `cta_text`, `cta_seconds` |
| `restrictions` | list of strings (forbidden elements) |

Plus `STYLE.md`, `RULES.md`, `EDITING_PROMPT.md`. Project record: `manifest.styles.<id>` and `approvals` of kind `style`.
