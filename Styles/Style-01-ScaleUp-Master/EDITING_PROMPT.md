# Editing prompt: ScaleUp Master

You are editing a 35-95 s presenter short in the owner's own house style. Read `style-config.json`, `STYLE.md` and `RULES.md`, then the short's captions (`Work/<short>-captions.json`, Roman-script) and the English meaning (`Work/<short>-phrases.json`).

## 0. Permissions first
Before collecting any picture, check `python3 Integrations/Tools/mr.py permission check <project> chrome-web` (and `canva-ai` for AI mood images). If not granted, ask the owner, then record their answer with `mr.py permission grant`. Without web permission, list what each beat needs and ask the owner to supply it.

## 1. Understand the short
Two lines: what is it about, and what is the twist the viewer should feel? Name the A/B choice if there is one.

## 2. Beat sheet (write it before collecting anything)
Walk the captions phrase by phrase. For each phrase decide one of:
- **P**: presenter (0.5-3 s). Use when the line is your opinion, a joke, a question, a turn ("Kaani...", "Nijam cheppu").
- **R**: real picture of the thing named: person, place, event, product, page, film or show frame. Write the search words and the chip text.
- **L**: logo plate (on R or on P) when a company is named.
- **S**: stamp on R: the number or key phrase said, with an optional red pill word ("APPU", "MOTHAM PACKAGE").
- **C**: light card (3-7 s) when a comparison or a set of figures needs context. Title (a short sentence), caps subtitle, data, source, asterisk note.
- **W**: full-screen logo word card (white, logo + one red word) for a company's reaction.
- **M**: montage (0.2-0.7 s per picture) for a spoken list.
- **A**: AI mood image (only if allowed; mood only).
Aim: about 60% of the runtime is R/L/S/C/W/M/A (your three edits: 60%, 61%, 60%), never two cards in a row, the presenter returns at least every 6 s.

## 2b. One label at a time
Per beat pick ONE: stamp (a number or key word said) or chip (what and when). On the presenter pick ONE: logo plate or pill. No captions under the title hook. Plain-background pictures: `"fit": "contain"`.

## 3. Hook (first 1.2-1.7 s, over the presenter)
Two lines, max about 4 words each, Roman-script Tinglish, the second line is the question or the twist in red: "IPL ki BYE BYE / PSL ki ENDUKU?", "$25M ki MARVEL / SONY: VADDU!". It must be true to the clip. Then cut to the first R beat within about 1.5 s.

## 4. Collect the pictures (skill 05)
For every R/L/W/M beat, search (Chrome, with permission) for the exact thing: official pages, press photos, broadcast stills, posters, film frames, product pages, logos (prefer a transparent PNG of the official logo). Save to `Projects/<id>/Assets/broll/<beat>-<slug>.<ext>` and log each one: `mr.py asset-log <project> --name ... --source <URL> --licence "editorial, owner-approved" --path ...`. Prefer pictures at least 1080 px on the short side; use `fit: blur` for landscape pictures that would lose the subject when cropped to 9:16. Show the owner the B-roll list (beat, picture, source) and get it approved before rendering.

## 5. Cards (Remotion, `render_graphic.py ... --style Styles/Style-01-ScaleUp-Master/style-config.json`)
Title as a short sentence ("Same player. Two offers."), `subtitle` in caps ("WEEKS OF WORK vs MONEY"), the figures said in the clip, `source` ("Source - ESPNcricinfo, Dec 2025"), an asterisk note for reported or derived figures.

## 6. Write `Work/<short>-Style-01-ScaleUp-Master-plan.json`
Times are seconds of the original clip (use the phrase times in `phrases.json`). Example (illustrative):
```json
{
 "hook": {"text": "IPL ki BYE BYE / PSL ki ENDUKU?", "seconds": 1.4},
 "keywords": ["auction", "PSL", "planning"],
 "broll": [
  {"start": 1.3, "end": 2.5, "file": ".../marsh.jpg", "kind": "footage", "chip": "Mitchell Marsh · Australia T20I captain"},
  {"start": 4.9, "end": 7.6, "file": ".../lsg.jpg", "kind": "footage", "fit": "blur", "logo": ".../lsg-logo.png"},
  {"start": 12.6, "end": 14.9, "file": ".../psl-opening.jpg", "kind": "footage", "chip": "PSL 11 opening · Lahore", "stamp": "DEC 8"},
  {"start": 10.2, "end": 17.0, "file": ".../two-offers.mp4", "kind": "graphic"},
  {"start": 50.0, "end": 52.0, "file": ".../vault.jpg", "kind": "footage", "stamp": {"big": "$525 MILLION", "pill": "APPU", "pill_color": "#E8202A"}},
  {"start": 21.0, "end": 22.8, "file": ".../wafer.jpg", "kind": "footage", "tag": "NVIDIA Blackwell Wafer"}
 ],
 "logos": [{"start": 2.5, "end": 4.9, "file": ".../ipl-logo.png", "pos": "center"}],
 "pills": [
  {"start": 77.8, "end": 82.0, "text": "CHINNA COMPANY", "color": "#1FA34A", "row": 1},
  {"start": 84.8, "end": 91.5, "text": "A · IPL · 11 weeks · ₹3.4 Cr", "color": "#1F5FD1", "row": 2, "upper": false},
  {"start": 86.6, "end": 91.5, "text": "B · PSL · 5 weeks · ₹ ekkuva", "color": "#1FA34A", "row": 1, "upper": false}
 ],
 "cover_at": 0.6
}
```

## 7. Render and look
`render_batch.py <project> --shorts S2 --styles Style-01-ScaleUp-Master --end-handle @account`. Make a contact sheet and compare it side by side with a frame of the reference edits: hook size, caption lane, chip position, stamp size. Fix the plan, not the style, unless the style is wrong for every short.
