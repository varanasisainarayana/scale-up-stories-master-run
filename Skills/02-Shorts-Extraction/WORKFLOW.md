# Workflow: Shorts Extraction

```
criteria → shortlist → set edges → write shorts.json → validate → record → Awaiting shorts approval → (approve | change | reject) → cut approved
```
State: `Analyzing` → `Shorts extracted` → `Awaiting shorts approval` → (after approval skill 04/06 move to `Styling and editing`).

| Situation | Action |
|---|---|
| Validation fails | Adjust edges or drop the short; re-validate. Never present failing shorts as valid. |
| Fewer strong moments than asked | Offer fewer; list what is weaker and why; let the user decide. |
| User edits a timestamp after approval | The record changes, its approval is void, `validate_shorts.py` runs again, ask again for that short only. |
| User rejects a short | `mr.py reject … --reason`; propose a replacement from the next-ranked moment. |
| Resume | Existing approved shorts are kept; only missing or changed ones are redone. |

<!-- business:v2 -->
## Business content (v2)
`content-profile + spine/topics -> find_moments shortlist -> read in context -> reject/extend -> propose with reasons -> Gate 1 -> record`. For a long master video, work section by section (spine stage or topic) so proposals cover the whole video, not only the loudest minutes.
