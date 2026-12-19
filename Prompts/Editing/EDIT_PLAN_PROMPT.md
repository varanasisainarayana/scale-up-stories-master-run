# Edit plan prompt (used by skills 05 and 06)

For short `<S>` in style `<Style-id>`:
1. Read `Styles/<id>/style-config.json`, `RULES.md`, `EDITING_PROMPT.md`, and the short's transcript lines with times (relative to the clip).
2. Write `Projects/<id>/Work/<S>-<Style-id>-plan.json`: `hook.text` (a few words, true to the clip), `keywords` (words to colour in captions: numbers, the product, the point), `broll` beats `{start,end,file,stamp}`.
3. Beat rules: one beat per idea; each starts when its words start; none in the first/last `*_seconds_clear`; total cover ≤ `max_cover_pct`; a figure → number card with its source; a company → logo card; a scene → stock; otherwise the speaker stays. No beat for decoration.
4. Never alter what the speaker says. List any beat you could not source.
