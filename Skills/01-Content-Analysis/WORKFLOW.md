# Workflow: Content Analysis

```
register inputs → doctor → transcribe → pauses → (script diff | interview) → read & rank → record → report
```

| Step | State change | If it fails |
|---|---|---|
| Register inputs | `Created` | File missing: ask for the right path. |
| Transcribe, pauses | `Analyzing` | Model missing: stop, give the install line. Empty transcript: check the audio track with `ffprobe`; report silence. |
| Script diff / interview | `Analyzing` | Script unreadable: ask for plain text or .docx converted to text. |
| Analysis written | stays `Analyzing` | Invalid JSON: fix and re-validate. |
| Handover to skill 02 | (02 sets `Shorts extracted`) | — |

**Resume:** if `Analysis/transcript.json` exists and its source hash matches the registered master video, skip transcription. If the master video changed, say so and re-run from step 3.
**Parallel projects:** each project has its own `Analysis/`; never read another project's transcript.

<!-- business:v2 -->
## Business content (v2)
```
transcribe -> pauses -> classify_content (draft) -> read + correct -> content-profile.json (+ story spine, fact table, entities) -> ask the user the open questions -> hand to skill 02
```
For podcasts the spine is replaced by *topics*: a list of question-and-answer blocks with speaker names (the agent writes them; speaker identity is not detected automatically).
