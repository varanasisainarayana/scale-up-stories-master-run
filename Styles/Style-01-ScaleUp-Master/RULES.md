# Rules: ScaleUp Master

## Always
- Open on the two-line title over the presenter (line 1 white, line 2 red), 1.2-1.7 s, written in Roman-script Tinglish from what is said.
- Show every claim. If the presenter names a person, company, product, page, event or number, the next beat shows it.
- Keep the presenter beats short (0.5-3 s) and cut-aways at about 60% of the runtime (50-66%).
- Put a source chip on every full-screen picture of a real thing: `WHAT · WHERE/WHEN` in caps ("SPIDER-MAN (2002) · SONY PICTURES").
- Put a company's logo on the white plate when that company is named (top centre on pictures, mid-frame on the presenter).
- Stamp numbers in white caps with a red pill or red money word; darken the picture behind (the renderer does it).
- Give every card its source line at the foot and an asterisk note when a figure is reported, estimated or derived.
- Keep captions at the house lane (71.5%), 3 words, red key words; over light cards the scrim keeps them readable.
- End with the A/B recap pills (when the story is a choice), the comments question, then the "Follow @handle" card.
- Log every outside picture with its source URL and how it was obtained (`mr.py asset-log`).

## Minimal: one label at a time (owner's rule, 2026-12-19)
- While the title hook is up, it is the only text: no caption under it.
- A picture beat carries ONE label: the stamp if a number or key word is said, otherwise the source chip. Never chip + stamp + pill + tag together.
- On the presenter: either a logo plate or a pill, never both.
- Plain-background pictures (posters, announcements, screenshots, cards) are shown whole on black, not over a blur of themselves.
- The renderer enforces this (`minimal_overlays: true`) and `plan_check.py` warns when a plan stacks labels.

## Never
- Use any web picture, AI image or app before the owner has allowed it for this project (`mr.py permission check`).
- Use an AI image as proof of a real person, product, event, document or number.
- Stamp a number that was not said in the clip or that could not be checked.
- Add a channel logo or watermark; the end card's handle is the only identity.
- Leave a picture on screen longer than 3 s without movement (stills get the slow push-in), or a card longer than 7 s.
- Cover the caption lane with chips, plates or tags.
