# Output schema: Video Editing

- `Extracted-Shorts/<short>.mp4`
- `Styled-Videos/<short>-<style>-<hash8>.mp4` + `.meta.json`:
```json
{"render_id": "S1-Style-01-ScaleUp-Master3f2a9c1d", "source_clip": "...", "source_sha256": "...", "style": "Style-01-ScaleUp-Master", "style_sha256": "...",
 "duration": 19.3, "width": 1080, "height": 1920, "fps": 30.0, "target_lufs": -14.0, "measured_input_lufs": -22.3, "captions": 22, "broll": 0, "status": "rendered", "file": "..."}
```
- Manifest `renders.<render_id>`: `{short, style, status (rendered|qa_failed|render_failed|preview|approved), file, qa_ok, qa_failed[], inputs{clip,plan,style}}`. Publishing account assignments are added later by skill 08.

<!-- business:v2 -->
## Renderer v2 plan fields
```json
{"hook": {"text": "...", "seconds": 2.2}, "keywords": ["crore"],
 "broll": [{"start": 6.0, "end": 9.5, "file": "Assets/...", "kind": "footage|graphic", "layout": "full|split|card", "stamp": "40% / in 3 months"}],
 "sfx": [{"at": 21.4, "kind": "impact_low", "gain_db": -13}],
 "framing": [{"start": 0, "end": 11.4, "x_pct": 30, "zoom_pct": 0}],
 "music_drop": [{"start": 19.0, "end": 24.0}], "cover_at": 1.5}
```
All times are seconds in the original clip; the renderer remaps them when it tightens pauses. `.meta.json` additionally records `expected_seconds`, `tightened_seconds`, `layouts`, `sfx_missing`, `safe_zone_warnings`, `music_used`, `sfx_events`, and a cover at `<out>.cover.jpg`.

### Evidence-style fields (added after the user's reference edits)
```json
{"broll": [{"start": 0.0, "end": 3.0, "file": "...", "kind": "footage", "chip": "Marvel Comics - 1998 offer",
            "stamp": {"big": "$25 million", "pill": "The package", "pill_color": "#E8202A", "y_pct": 59}}],
 "pills": [{"start": 20, "end": 24, "text": "A - IPL - 11 weeks", "color": "#4A56B8", "row": 1}],
 "mono": [{"start": 14.0, "end": 16.5}]}
```
`chip` is a small black source label top-left (always say what the viewer is looking at and when). A stamp may be a string (`"2 Lakh / deliveries per day"`, last line in the accent colour, smaller with `stamp.sub_scale`) or the `{big, pill}` form. `pills` are coloured labels above the caption lane (`row` 1, 2, ...) or free-standing at `y_pct`. `mono` makes the speaker black-and-white for emphasis. `typography.scrim` darkens a soft band behind captions while a graphic is on screen.
