# Workflow: Quality Assurance

```
render → qa_check → contact sheet → look → fix? → present → record decision → (all approved → Ready for distribution)
```
| Situation | Action |
|---|---|
| QA check fails | Fix via skill 06 and re-check; do not present. If the user insists on a known issue, record it in the approval note. |
| User rejects | `mr.py reject … --reason`; send reason to 06; re-render; ask again. |
| User approves some, rejects others | Per-item records; the project moves on only for approved items. |
| File replaced after approval | `check-approval` reports it changed: ask again. |
| User asks "what did I approve?" | Read `Approvals/*.jsonl` and list kind, item, decision, time, note. |
