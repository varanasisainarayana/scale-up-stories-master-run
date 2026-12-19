# Output schema: Content Analysis (in `Projects/<id>/Analysis/`)

| File | Content |
|---|---|
| `audio.wav`, `transcript.json`, `transcript.txt` | `{source, duration, language, model, segments:[{id,start,end,text}]}` |
| `pauses.json` | `{duration, pauses:[{start,end,length}]}` |
| `script_check.json` | `{coverage, script_lines, matched:[…], script_only:[…], spoken_only:[…]}` |
| `interview.md`, `interview-answers.md` | only when no script |
| `analysis.json` | below |

```json
{
  "topic": "string", "audience": "string", "tone": "string", "language": "te-en",
  "key_messages": ["string"],
  "claims": [{"text": "string", "at": 15.0, "type": "number|name|date|brand|claim", "needs_source": true, "private": false}],
  "uncertain": [{"segment": 7, "text": "string", "why": "possible mis-hearing of a name"}],
  "moments": [{"id": "M1", "start": 14.9, "end": 34.2, "type": "lesson", "why": "string", "score": 8}],
  "open_questions": ["string"]
}
```
Manifest: `inputs.*`, `analysis.summary` (counts only).

<!-- business:v2 -->
## content-profile.json (v2)
```json
{"primary": "company_success_failure", "secondary": ["corporate_history"], "tone": ["emotional", "analytical"], "speaker_mode": "presenter",
 "segments": [{"start": 0, "end": 180, "category": "founder_story", "tone": "emotional", "language_mix": "te+en", "spine": "Background"}],
 "entities": [{"name": "Amul", "type": "company", "confirmed": true}],
 "facts": [{"id": "F1", "at": 312.4, "text": "...", "value": 60000, "unit": "crore", "period": "FY24", "source": "spoken", "verified": false}],
 "open_questions": ["Is Rs 60,000 crore turnover or profit?"]}
```
`categories` and `tones` come from the shared taxonomy; `verified` is `true` only with a user confirmation or cited source recorded in `source`.
