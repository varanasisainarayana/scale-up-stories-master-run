# Visual treatments: from what is said to what is shown

The agent reads *context* (the sentence, the paragraphs around it, the category and tone), not keywords. `plan_beats.py` offers first-pass candidates from patterns; the agent confirms each, fills the data, and drops weak ones. A beat the agent cannot support with real data is dropped, and the speaker stays on screen.

| What is said (meaning) | Treatment | Template | Data required (all from the clip/script/approved source) |
|---|---|---|---|
| Revenue / users / sales grew | Growth chart (bars or line) | `BarGrowth` | 2+ dated values, unit, source |
| One striking figure | Number card with count-up | `NumberCard` | value, unit, what it measures, source |
| Losses, decline, shutdown | Decline chart (same honesty rules; no dramatic red zoom) | `BarGrowth` (`tone: decline`) | 2+ values, unit, source |
| A founder started a company | Founder photo with Ken Burns, name and year text | `FounderCard` + user/press photo | name, year, photo with licence |
| Expanded to country/city | Route/market map | `RouteMap` | places (lat/long), order, optional GeoJSON |
| Two companies/options compared | Side-by-side bars | `Comparison` | two labels, comparable values, same unit, source |
| Strategy changed / key dates | Timeline | `Timeline` | 3-6 dated milestones |
| Market share / split | Share bar or donut | `Share` | parts summing to <= 100% with a label for the rest |
| How the business makes money / a process | Flow diagram | `Flow` | 3-5 steps, optional per-step figure |
| Product launched | Product footage/photo; logo card | `LogoCard` + stock/real asset | company, product, real asset if claim is factual |
| A rule or lesson | Highlighted typography | `LessonCard` | the sentence (verbatim from the speaker) |
| A place is described | Contextual B-roll or map pin | stock / `RouteMap` | location |
| An abstract idea (trust, growth) | Illustrative or stock B-roll, brief | stock / AI-approved | none, labelled illustrative |
| Emotional peak | Speaker only, hold | - | - |

## Placement rules
- A graphic appears when the speaker *starts* the idea and leaves when the idea ends (typically 2.5-5 s); numbers count up in the first 1.2 s and then hold so they can be read.
- Reading time: 1 s per 3 words of on-screen text plus 0.5 s; a chart gets at least 3 s.
- Not in the first/last seconds the style keeps clear. Total cover within the style's `max_cover_pct`.
- One idea per graphic. No chart that repeats the caption without adding information (e.g. a chart of one number).
- Graphics stay inside the platform safe zone (central ~900x1400 px) and never sit under the caption lane.
- After a graphic, return to the speaker for at least 1 s before the next one (breathing room), except in Data-Driven and Fast Business styles where graphics may chain.

## Choosing between graphic and B-roll
Graphic when the information is *numeric, relational, sequential or geographic*. B-roll when the information is *scene, mood or object*. Speaker when it is *a person's conviction, emotion or personality*.
