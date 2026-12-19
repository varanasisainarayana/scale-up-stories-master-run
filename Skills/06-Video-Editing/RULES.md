# Rules: Video Editing

1. Render only approved shorts in approved styles (previews are labelled and never approvable as final).
2. Never modify the master video or the cut clip; every render reads copies.
3. Never claim a render succeeded without the file, its `.meta.json` and a passing QA, or say plainly that QA failed.
4. Do not repeat a render whose id already exists unless `--force` was requested.
5. Keep to the style: nothing in `restrictions`; B-roll within `max_cover_pct`; captions and stamps never overlap.
6. Do not change the speaker's words or their order. Captions show what was said (transcript); corrections to spelling come from the user, recorded in the plan as caption overrides.
7. Loudness and true peak come from the style; no render ships louder or clipped.
8. One render per id: a unique identifier and metadata for every video.

<!-- business:v2 -->
## Business content (v2)
- Safe zone: nothing important in the bottom 310 px, top 210 px, right 100 px; the renderer warns, the style validator forbids captions there.
- The first 2 seconds carry the hook; the last 1.5-3 seconds are clean for the lesson or end card.
- Effects are information, not decoration: one effect per visual event; none under emotional lines; never louder than -14 dB relative to the voice.
- The edit may not change what was said: no reordering, no splicing words, no removing qualifications.
- AI-label and source lines stay on screen for the time needed to read them.


## Captions (Telugu-English speech)
- The transcript of record is an English rendering. It is **never** shown on screen. `render_batch.py` refuses to render a short from such a transcript until written captions exist (override: `--captions-from-rendering`, only for content that really should carry English captions).
- Captions are Roman-script Tinglish: what the speaker **says**, in English letters, English words kept English ("Hollywood lo Avatar, Avengers lanti movies"). Never translate, never add words that were not spoken.
- Follow the Telugu words and order that were heard; fix mishearings with the English meaning and the case-study's names; common spellings a Telugu reader recognises ("chesindi", "kaadu", "lo", "ki"); numbers as digits; names as usually written.
- Every line carries a confidence: `high` (Telugu was clear), `medium` (words corrected), `low` (rebuilt from the English and its neighbours because the Telugu was empty or looped). Low and medium lines are shown to the owner. The owner's correction wins; timing stays as measured.
- At most about 3.5 words a second; one caption never covers two sentences.
