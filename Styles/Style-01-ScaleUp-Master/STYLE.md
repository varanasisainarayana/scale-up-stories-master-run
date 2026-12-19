# ScaleUp Master (presenter case study)

The one house style of MasterRun. It was measured shot by shot from the owner's own edits: **Amazon Ergo**, **Marsh IPL vs PSL** and **Marvel vs Sony** (all 9:16, 60-92 s, Telugu-English in Roman script). The measurements are in `References/User-Reference-Edits/MASTER-STYLE-SPEC.md`.

## The look in one paragraph
You on camera in short beats (0.5-3 s), cut against the real thing you are talking about: a photo of the person, the broadcast still, the film frame, the page screenshot, the company's logo on a white plate. Every number you say becomes a big white stamp with the money word in red, or a light grey data card with its source at the foot. It opens on a two-line title over your face ("IPL ki BYE BYE / PSL ki ENDUKU?"), keeps a quiet music bed under the voice, recaps the choice as two stacked A/B pills, asks the viewer a question, and ends on a black "Follow @handle" card.

## Measured numbers
| What | Measured in the edits | Set in this style |
|---|---|---|
| Length | 60.5 / 91.6 / 86.1 s | fit 35-95 s |
| Cut-aways share of runtime | 60% / 61% / 60% (counted shot by shot) | target 60%, `min_cover_pct` 50, `max_cover_pct` 66 |
| Presenter beats | 0.4-3 s, most 1-2.5 s | `editing.presenter_beat_seconds` [0.5, 3] |
| Picture beats | 0.3-3 s; montage runs of 0.2-0.7 s on lists | `broll_beat_seconds` [0.3, 3], `montage_beat_seconds` [0.2, 0.7] |
| Data cards | 3-7 s (they build up) | `card_seconds` [3, 7] |
| Captions | bold grotesk, about 56-58 px at 1080 wide, one line, 2-3 words, centre at 71-72% from the top, soft shadow, no box | Helvetica Neue Bold 58, 3 words, y 71.5% |
| Key word colour | red #E8202A (IPL, Marvel), orange (Ergo) | red; orange is the alternative accent |
| Hook | two-line title, about 100 px, white then red, centred near 50%, 1.2-1.7 s | `hook_mode: title`, 1.6 s |
| Source chip | tiny white caps on a dark box, top-left at about 13% from the top | chip size 24, x 44, y 250 px |
| Stamps | white heavy caps about 110 px, a red pill above ("APPU", "MOTHAM PACKAGE"), picture darkened behind | stamp 112, `dim_under_text` 0.28 |
| Logo plates | logo on a white rounded plate, top centre (on pictures) or mid-frame (on you) | `plan.logos`, `broll[].logo` |
| Lower-third tag | white box, black bold text, green underline ("GB200 Compute Tray / Foxconn") | `broll[].tag` |
| Cards | off-white #EFEEEA, bold black title, caps mono subtitle, animated build, mono source line at the foot, asterisk caveats | graphics theme, `layout: house` |
| Captions over cards | the normal lane at 71%, a dark soft scrim behind them | `typography.scrim` |
| Presenter | fixed vertical framing, a jump in scale between beats | alternate zoom 7% every 2.2 s |
| Pauses | none left: tight jump cuts | tighten pauses over 0.25 s to 0.08 s |
| Sound | a quiet music bed the whole way (quietest moments -34 to -40 dBFS), no regular whooshes | music bed -18 dB, ducked 6; no SFX |
| Loudness | -14.3 LUFS | -14 LUFS |
| End | question to the comments; Ergo adds a 2 s black "Follow @handle" card | end card on, per account handle |

## Minimal by rule
The owner found stacked labels clumsy, so this style shows **one label at a time**: no captions under the title hook, a stamp *or* a chip on a picture (never both, and no pill above the stamp), a logo plate *or* a pill on the presenter. Source chips still go on every real picture that has no stamp; the source of every picture is always in the asset log.

## Devices and when to use them
| Device | Use it when | Example from your edits |
|---|---|---|
| Title hook | always, first 1.2-1.7 s, over you | "$25M ki MARVEL / SONY: VADDU!" |
| Source chip | every full-screen picture of a real thing | "MITCHELL MARSH · AUSTRALIA T20I CAPTAIN" |
| Logo plate | a company is named | Sony plate over the Spider-Man frame; IPL plate on you |
| Big stamp | a number or a key word is said | "$525 MILLION" with "APPU" pill; "DEC 8" |
| Stacked stamp build | a list that adds up | "CLOUD Amazon / CHIP Amazon / BILL Amazon" |
| Full-screen logo word card | a company's reaction or move | SONY "ABBA CHA!", DISNEY "VACHINDI" |
| Light data card | a comparison or figure that needs context | "Same player. Two offers."; "Spider-Man 1 + 2: who got what?" |
| Page screenshot | proof on a website | Claude pricing page, Hugging Face page |
| Lower-third tag | a product or object that needs naming | "NVIDIA Blackwell Wafer" |
| Montage | a list of names | comic panels for "Iron Man, Thor, Hulk" |
| AI atmosphere | mood only, never proof | Ergo's night city, glowing servers, coins |
| Pills on you | a label for the idea | "CHINNA COMPANY" (green), "FLOP AITHE?" (red) |
| A/B recap pills | the closing choice | "A · IPL · 11 weeks · ₹3.4 Cr" / "B · PSL · 5 weeks · ₹ ekkuva" |
| Black-and-white beat | rare emphasis | (available; not seen in these three) |
| End card | every post | "Follow @satishdecodes" |

## What is not the same yet
- Font: Helvetica Neue Bold stands in for the Inter-like font of the edits until Inter is added to `Fonts/`.
- Animated scenes (the vault, the money stacks moving) and animated card builds are partly approximated: cards build with Remotion; scene animations need a video clip as B-roll.
- Music: the bed exists in every edit, but the tracks are unknown until you add yours to the catalogue.
