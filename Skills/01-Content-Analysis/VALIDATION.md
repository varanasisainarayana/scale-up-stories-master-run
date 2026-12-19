# Validation: Content Analysis

Done only when all are true (check each, do not assume):
- [ ] `transcript.json` exists, `segments` is non-empty, last segment ends within 2 s of the video duration (otherwise something was dropped: say so).
- [ ] `pauses.json` exists.
- [ ] If a script was given: `script_check.json` exists and its coverage and differences were reported to the user.
- [ ] `analysis.json` parses; every moment lies inside the video; every claim has `at` and `needs_source`; `uncertain` lists every name or number you doubt.
- [ ] No fact appears in `analysis.json` that is not in the transcript, the script, the case study or the user's answers.
- [ ] Open questions were shown to the user; unanswered ones are listed as open, not silently resolved.
- [ ] The user was told what is NOT verified (for example a transcript quality limit for Telugu).

<!-- business:v2 -->
## Business content (v2)
- `content-profile.json` has primary category from the taxonomy, tone, speaker mode, and at least one segment.
- Every number in the transcript that appears in a graphic later is in `facts[]`.
- No fact is `verified: true` without a recorded source or user confirmation.
- Entity names checked against the script; unresolved names listed in `open_questions`.
