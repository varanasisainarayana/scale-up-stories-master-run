> **Superseded on 2026-12-19.** The owner judged that none of the styles matched their edits. The old styles were removed and one house style was measured shot by shot from the three presenter edits: see `MASTER-STYLE-SPEC.md` and `Styles/Style-01-ScaleUp-Master/`. This file is kept as the first, coarser reading.

# What your five edits have in common (the ScaleUp house look)

## 1. Two families
**A. Presenter case studies** (Amazon Ergo, IPL vs PSL, Marvel vs Sony): you on camera in one fixed room, with a story told through *evidence*. 60-92 s. Becomes **Style 11 Evidence Explainer**.
**B. Podcast highlights** (Araku, Dabbawala): the podcast frame, with cut-aways to what is being discussed and a red stamped headline. 36-52 s. Becomes **Style 12 Podcast Cutaway Highlights**.

## 2. Signature devices (the things that make it recognisably yours)
| Device | What you do | In MasterRun |
|---|---|---|
| Evidence first | The clip opens on a real picture or an AI atmosphere with a stamped number before you speak | Style 11: no hook overlay, `first_seconds_clear: 0` |
| **Source chip** | Small black label top-left naming what and when ("MARVEL COMICS - 1998 OFFER") | new `plan.broll[].chip` |
| **Number stamp with label pill** | Big white number mid-frame, coloured pill above ("MOTHAM PACKAGE" / "$25 MILLION") | new `plan.broll[].stamp` as `{big, pill, pill_color}` |
| **Label pills** | Green/black/blue tags above captions, stacked A/B recaps | new `plan.pills` (rows 1-2) |
| Logo plates | A real company logo on a white rounded plate | graphics: `LogoCard`; or image asset with a chip |
| Light data cards | Pale grey card, bold black title, caps mono subtitle, black bars + one red accent, mono source footer, asterisk caveat | graphics theme of Style 11 (`#E8E7E9`) |
| Captions | Heavy white sans, ~3 words, one line, ~72% from the top, key word coloured (red, yellow or orange-red), soft shadow, scrim over light cards | Style 11/12 typography, `typography.scrim` |
| Red condensed stamp | Impact-like red headline, small translucent white line under it | Style 12 stamp (`sub_scale`) |
| Black-and-white beat | Emphasis on one line | new `plan.mono` |
| Analogy | A familiar object turns a number into something felt ("₹100 biryani") | a pill + caption (writing task for the agent) |
| End | Presenter asks for comments; podcast clips end on a black wordmark card | not fully built (see below) |
| Loudness | -14 LUFS (-12.8 to -15.6) | already the target |

## 3. How it maps onto the original ten styles
None of the ten matches your look: the closest (09 Fast Business Shorts, 03 Data-Driven, 06 High-Retention Podcast) differ in typography, B-roll layout, card theme, and the absence of chips/pills. So two styles were added. All twelve stay structurally distinct (`variation_report.py`: every pair differs in at least 5 of 19 dimensions; 11 vs 12 differ in 6; 05 vs 12 in 5).

## 4. Differences from MasterRun's earlier assumptions
- **Branding.** Earlier you said accounts have no logos and use profile pictures. Your podcast end cards carry a **red "SCALE UP STORIES" wordmark** on black. Not decided: keep wordmark-free videos, or allow a text end card with the channel name? (Style 12 currently overlays a plain-text pointer on the last 3 s.)
- **AI imagery of real people.** The Araku edit includes a generated scene of its guest. MasterRun's rule forbids AI depictions of real people. Not decided: keep the rule, or allow it labelled and approved by the person shown.
- **Length.** Your presenter edits run 60-92 s; the original styles assumed 25-60 s. Style 11 allows 35-90 s. Platform length limits change, so check them before posting; retention at 60-90 s should be judged from your own analytics.

## 5. Not built yet (named so nothing is claimed that is not there)
Stacked three-panel montage; halftone and whip transitions; animated vault/3D scenes; a separate full-screen black end card with the wordmark; automatic speaker framing. Music and sound effects of your edits are **unknown** (cannot be measured from pictures): tell me which tracks or sounds you use, or send the project's audio, and the styles' audio sections will be set from facts.
