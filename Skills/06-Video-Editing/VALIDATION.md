# Validation: Video Editing

- [ ] For every approved short × approved style there is a manifest render with `status: rendered` and a file that `ffprobe` reads.
- [ ] Each `.meta.json` records source and style hashes, resolution, fps, duration, loudness.
- [ ] `qa_check.py` passed for each (skill 07); failures are reported, not hidden.
- [ ] A contact sheet of each render was opened and looked at: hook visible and not clipped, captions inside the frame and readable, B-roll matches the words.
- [ ] No render exists for an unapproved short or style (other than labelled previews).
- [ ] Re-running the batch produced no new renders (idempotent).
- [ ] The master and the cut clips are byte-identical to before the run.

<!-- business:v2 -->
## Business content (v2)
`.meta.json` has no `safe_zone_warnings`; `sfx_missing` is empty or explained; duration equals `expected_seconds`; loudness -14 LUFS within 1.5 LU; the contact sheet was reviewed; the hook text is true to the clip.
