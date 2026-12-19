# Output schema: Shorts Extraction

`Projects/<id>/Extracted-Shorts/shorts.json`:
```json
{"shorts": [{
  "id": "S1", "start": 14.9, "end": 34.2, "duration": 19.3,
  "transcript": "exact words between start and end",
  "context": "one sentence a new viewer needs",
  "hook": "opening line or on-screen hook",
  "reason": "why this is a good short",
  "score": 8, "risks": ["the 40% figure needs a source"]
}]}
```
After approval and cutting: `Extracted-Shorts/S1.mp4` (clip, re-encoded for exact edges) and the manifest short record gains `clip`, `clip_start`, `clip_end`.
Manifest: `shorts.<id>` records; `approvals` rows of kind `shorts`.
