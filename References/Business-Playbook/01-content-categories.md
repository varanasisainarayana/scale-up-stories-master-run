# Content categories

Skill 01 labels each source video (and each moment inside it) with one primary category and up to two secondary ones, then writes `content-profile.json`. The deterministic helper `Skills/01-Content-Analysis/Scripts/classify_content.py` gives a first guess from the transcript; the agent confirms by reading the context. A video can change category midway: a podcast guest tells a failure story; label *segments*, not just the file.

| # | Category | Signals in the words | What a good short is | Visual needs | Best-fit styles |
|---|---|---|---|---|---|
| 1 | Business case study | "case study", a company named with a timeline, problem -> strategy -> result | One decision and its consequence | Charts for results, logos, timeline | Documentary, Editorial, Data-Driven |
| 2 | Company success / failure | "collapsed", "bankrupt", "went from X to Y", "biggest mistake" | The turning point, not the whole arc | Decline/growth charts, headlines, archival | Documentary, Investigative, Entrepreneurial |
| 3 | Startup / entrepreneurial journey | "started in a garage", "first customer", "ran out of money" | A struggle and one specific action | Founder photos, early product, places | Entrepreneurial, Documentary |
| 4 | Business model / revenue strategy | "makes money by", "margin", "subscription", "unit economics" | One mechanism explained simply | Flow diagram, price/revenue graphics | Motion Graphics Explainer, Data-Driven |
| 5 | Marketing / branding | "campaign", "brand", "positioning", "customers think" | A tactic with a before/after | Ads, packaging, product, screenshots (redrawn) | Editorial, Fast Business |
| 6 | Founder / CEO story | "he", "she" + career moments, personal turning points | A human moment with a lesson | Portrait, hometown, early photos | Entrepreneurial, Documentary |
| 7 | Business podcast / interview | question-answer turns, two voices, "you said" | One self-contained answer | Speakers; light B-roll | Professional Podcast, High-Retention Podcast |
| 8 | Industry / market analysis | "market size", "share", "industry", "competitors" | One trend with its evidence | Market-share charts, maps | Data-Driven, Editorial, Explainer |
| 9 | Financial / business insight | "revenue", "profit", "valuation", "crore", "billion" | One number that changes how you see something | Number cards, comparisons | Data-Driven, Minimal Corporate |
| 10 | Business lesson / education | "lesson", "rule", "the mistake most people make" | A rule + the reason it works | Highlighted typography, simple diagram | Minimal Corporate, Explainer, Editorial |
| 11 | Business fact / statistic | surprising number, "did you know", "most people don't realise" | One fact, a surprise, a source | Number card + proof | Fast Business Shorts |
| 12 | Corporate history / transformation | "in 1990", "renamed", "acquired", "pivoted" | One transformation with dates | Timeline, archival, logo evolution | Documentary, Investigative, Explainer |

## Tone labels (second axis)
`emotional` (struggle, loss, gratitude), `analytical` (numbers, comparisons), `instructional` (steps, rules), `investigative` (hidden, controversy, "what they didn't tell"), `conversational` (podcast turns), `inspirational` (resilience, outcome).

## Why one editing style does not fit all
- **Emotional founder journey:** hold on the face, let pauses breathe, slow push-ins, music that builds; few graphics.
- **Financial analysis:** the graphic *is* the story; speaker small or alternating; numbers highlighted and counted up; no emotional music swell.
- **Podcast answer:** the person is the product; frame the active speaker, tighten dead air, clean audio, minimal effects.
- **Investigative:** restraint and evidence: documents, dates, sources on screen, low tense music, no accusation beyond what the source says.

## Output: `content-profile.json`
```json
{"title": "...", "primary": "business_case_study", "secondary": ["company_failure"], "tone": ["analytical", "emotional"],
 "entities": {"companies": ["..."], "people": ["..."], "places": ["..."]},
 "facts": [{"id": "F1", "claim": "revenue fell 40% in 2019", "kind": "stat", "value": 40, "unit": "%", "at": 132.4, "source": "spoken", "verified": false}],
 "structure": [{"label": "hook", "start": 0, "end": 18}, {"label": "background", "start": 18, "end": 75}],
 "segments": [{"start": 0, "end": 240, "category": "business_case_study", "tone": "analytical"}],
 "lessons": [{"at": 410.2, "text": "..."}], "needs_confirmation": ["spelling of company X"]}
```
