# Workflow: Video Editing

```
gates ok → plan per short×style → render_batch (cut → render → QA → record) → contact sheet → fix loop → Awaiting video approval
```
Counts: `unique renders = approved shorts × approved styles` (not × accounts; accounts only matter for publishing tasks).

| Situation | Action |
|---|---|
| Render already exists (same id) | Skipped; say so. |
| QA fails | Status `qa_failed`; read the failed checks; adjust (levels, plan, style) and re-render that one. After 3 failures on the same render, stop and ask the user. |
| Missing B-roll file | `render_short.py` stops with the path; fix with skill 05 or drop the beat. |
| User edits a short after approval | The short's approval is void: new clip hash → new render ids; old renders stay on disk but are not eligible. |
| Interrupted run | Re-run the same command; finished renders are skipped. |
