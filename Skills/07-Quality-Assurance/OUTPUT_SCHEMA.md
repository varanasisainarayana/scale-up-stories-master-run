# Output schema: Quality Assurance

- `qa_check.py` JSON: `{ok, video, duration, checks:[{check, ok, detail}]}`.
- `Projects/<id>/Approvals/<render_id>.jpg` contact sheets.
- `Projects/<id>/Approvals/<kind>.jsonl` rows: `{at, kind, item, decision: approved|rejected, hash, by, note|reason}`; the same rows in `manifest.approvals`.
- Manifest `renders.<id>.status` moves `rendered` → `approved` only through the approval flow (set by the agent after `mr.py approve`), never otherwise.
