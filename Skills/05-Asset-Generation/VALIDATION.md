# Validation: Asset Generation

- [ ] Every file in the plan exists (`render_short.py` also refuses a missing file).
- [ ] Each external asset has an `assets.json` entry with a source URL and licence.
- [ ] Each number card shows a figure that appears in the transcript or a cited source, and has its source line.
- [ ] A frame of every visual was looked at and matches the words it covers.
- [ ] Visuals are at least the style's resolution (`ffprobe`).
- [ ] No asset came from a reference video or an unlicensed source.
- [ ] Beats without a suitable visual are reported, not filled with filler.

<!-- business:v2 -->
## Business content (v2)
Every asset in the plan: has a label and a log entry; every figure on a graphic matches `facts[]` or a cited source; every AI asset is approved and flagged `illustrative`; every music track appears in `catalog.json` with licence and, if required, an attribution line.
