# Validation: Shorts Extraction

- [ ] `validate_shorts.py` exits 0 on the final `shorts.json`.
- [ ] Each short's `transcript` is word-for-word the transcript between its edges.
- [ ] Count is as requested, or the user was told why it is fewer.
- [ ] Every short has hook, reason and risks (empty list allowed).
- [ ] The user approved each short (`mr.py check-approval <id> shorts S1` prints `yes`) before any clip is used for styling.
- [ ] After cutting: the clip's duration is within 0.5 s of `end - start` (snapping can move edges by up to 0.3 s on each side; the recorded `clip_start/clip_end` are the truth).
- [ ] The master video file's hash is unchanged (`mr.py status` shows the registered hash; recompute with `shasum -a 256` if in doubt).

<!-- business:v2 -->
## Business content (v2)
- Each approved short is 15-60 s, starts and ends on sentence boundaries, and its first sentence works without context.
- No short contains an unverified claim about a named person or company unless the user approved it with its source.
- Every proposal states who speaks and what the viewer needs to know.
