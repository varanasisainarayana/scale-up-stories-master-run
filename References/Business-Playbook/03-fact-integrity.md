# Fact integrity

Credibility is the product. A distribution channel that gets one number wrong loses the audience it was built to win. These rules apply to every skill that writes or draws anything.

## Numbers and charts
1. **Every number on screen comes from the speaker's words, the script, or a source the user approved.** Never invent, round up, "fill in" a missing figure, or estimate a trend. If a chart needs a value the clip does not state, either leave the chart out or ask the user; record the answer with its source.
2. **Each chart/number graphic carries a source line** (`Source: <who>, <year>` or `Source: as stated in the interview`). The renderer refuses a graphic without one.
3. **Units, currency and period are always shown** (Rs crore vs Rs lakh vs USD million; FY vs calendar year; "per month"). Do not convert currencies or restate units silently; if converting, say so on screen.
4. **Bars start at zero.** Line charts may use a non-zero start only when labelled. Never truncate an axis to exaggerate a change. Do not mix scales, do not draw a trend line through two points.
5. **No chart for data that does not exist.** One number is a *number card*, not a chart. Two values is a *comparison*. Three or more dated values is a *timeline/line or bar chart*.
6. **Spelling of names, brands, places** is checked against the script or a user-approved source; Whisper often garbles proper nouns. The `needs_confirmation` list in `content-profile.json` must be empty (or approved by the user) before captions are rendered.
7. **Verbal vs checked facts.** If the speaker states a number that is probably wrong (the agent knows otherwise), do not silently fix it and do not amplify it: raise it with the user. The user decides: drop the clip, add an on-screen correction, or keep it as the speaker's claim ("According to the founder...").

## Claims about people and companies
- Attribute: "according to...", "the company says...", "reported by...". Do not turn an allegation into a fact.
- Investigative styles: only what the source supports; use "alleged", "reportedly" where the source does; never imply wrongdoing by editing, music or juxtaposition alone.
- No private individuals' faces or personal details beyond what the speaker discusses publicly.
- Trademarks/logos: use the company's own press-kit logo for *identifying* the company in a factual context; never as decoration or implying endorsement.

## Visuals
- **Real vs illustrative:** every B-roll item is labelled in `assets.json` as `evidence` (a real photo/footage/screenshot of the thing discussed), `contextual` (stock that shows the *kind* of thing: a factory, an office), or `illustrative` (AI-generated or abstract).
- **Evidence claims need evidence assets.** If the speaker says "this is their factory in Pune", a generic stock factory is misleading: use a real photo with a source, or no visual.
- **AI-generated visuals:** only `illustrative` or `contextual`-as-atmosphere (a generic boardroom, abstract growth, city skyline mood). Never: a real person's likeness, a real company's logo/product/premises, a historical event, a document, a screenshot, a chart, data. Every AI asset needs the user's approval before use, a prompt record, and platform AI-label disclosure where realistic (see `08-platforms.md`).
- Redrawn mock pages/charts are drawn by MasterRun from stated data and are labelled "Redrawn from..." with source.
- No image/footage from reference videos, news sites, or social posts without the owner's permission or an explicit licence; log source and licence.

## The pre-production fact sheet (Gate 1 add-on)
Skill 02 shows the user, with each proposed short: the facts it contains (number, unit, period, who said it, `verified` yes/no), names to be spelled, any claim about a person or company, and visuals that would be needed. The user's approval of the short covers these facts.
## QA (skill 07) re-checks
Every on-screen number against the transcript/source; every name spelling; each chart's values and unit; each graphic's source line; labels on AI/illustrative assets; no accusation beyond the source.
