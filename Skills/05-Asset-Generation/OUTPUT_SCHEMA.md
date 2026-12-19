# Output schema: Asset Generation

- Files under `Assets/…`; number cards are 1080x1920 H.264 with a silent audio track.
- `Projects/<id>/Analysis/assets.json`: `[{"at","name","source","licence","path"}]`.
- Updated `Work/<short>-<style>-plan.json`:
```json
{"hook": {"text": "...", "seconds": 2.0}, "keywords": ["40%"],
 "broll": [{"start": 4.0, "end": 6.5, "file": "Assets/Generated-Assets/growth.mp4", "stamp": "40% / in 3 months"}]}
```
- A list of beats left without a visual, with the reason.
