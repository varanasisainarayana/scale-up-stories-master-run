# Instructions: Style Management

**Create:** `python3 Skills/04-Style-Management/Scripts/scaffold_style.py "<Name>"` → `Styles/Style-NN-<Name>/`. Fill `style-config.json` from the user's words and the reference analysis (`format`, `typography`, `captions`, `editing`, `broll`, `audio`, `visuals`, `branding`, `intro_outro`, `restrictions`; field meanings in `OUTPUT_SCHEMA.md`). Write `STYLE.md` (feel, look, source, best for), `RULES.md` (do, never, numbers) and `EDITING_PROMPT.md` (how to plan an edit in this style).
**Validate:** `python3 Skills/04-Style-Management/Scripts/validate_style.py Styles/<id>`; fix every error.
**Fonts, music, effects:** put only licensed files into `Fonts/`, `Music/`, `Effects/`, each logged with `mr.py asset-log` (source and licence). A font that is not installed falls back to Helvetica Neue; say so.
**Preview:** render one approved or sample short with `--preview` through skill 06 (`render_batch.py <project> --styles <id> --preview`), make a contact sheet (skill 07), and show it. Do not ask for approval without a preview.
**Edit an existing style:** change `style-config.json` and bump `version`; the style's hash changes, so earlier approvals for it are void and affected renders must be redone (the render id changes with the style bytes). Tell the user which renders this affects.
**Choose styles for a project (Gate 2):** list styles with their feel; record the chosen ones: `mr.py record <project> styles <Style-id> --json '{}'`; after the preview, `mr.py approve <project> style <Style-id>`.
**Compose and clone:** to merge two styles or derive a variant, scaffold a new one and copy values; never edit a style in place when the user wants to keep the original.

<!-- business:v2 -->
## Business content (v2): the style library
**Current state (from 2026-12-19): only `Style-01-ScaleUp-Master` exists.** The twelve styles described below were removed; keep the text as a description of how styles were built. There is no podcast style today. Register a style in the project before approving it (`mr.py record <project> styles <id> --json '{}'`).

`Styles/` holds twelve business styles (01-10 general, 11-12 derived from the user's own reference edits: see `References/User-Reference-Edits/`). They differ in *structure* (pace, camera, pause handling, caption design and motion, B-roll layout and amount, music, sound effects, grade, graphics theme), not only colour or font. Each has `style-config.json` (executable rules), `STYLE.md` (identity, experience, when to use/avoid, a table of what makes it different), `RULES.md` and `EDITING_PROMPT.md` (what to do for a clip in this style). The twelve:
01 Cinematic Documentary, 02 Premium Editorial, 03 Data-Driven, 04 Entrepreneurial Story, 05 Professional Podcast, 06 High-Retention Podcast, 07 Motion-Graphics Explainer, 08 Minimal Corporate, 09 Fast Business Shorts, 10 Investigative, 11 Evidence Explainer (presenter, evidence-led), 12 Podcast Cutaway Highlights.

### Choosing styles for a clip (Gate 2)
1. `python3 Skills/04-Style-Management/Scripts/recommend_style.py --profile Analysis/content-profile.json --duration <s> [--account Publishing/Accounts/<id>.json] [--assets graphics,broll,photos] [--count 3]`
   Scores each style on category, tone, speaker mode, clip length, account preference, missing assets, the user's prefer/exclude flags, and (only with at least 3 published posts per style on that account) a small analytics nudge marked low-confidence. It also proposes a **variation set** whose members differ from each other in at least 6 structural dimensions.
2. Show the user the ranking with the reasons in plain words, and the variation set. The user approves, swaps or chooses any style manually (`--prefer`, `--exclude`, or just naming it). A manual choice is never overridden; if it is a poor fit, say why once.
3. Record: `mr.py record <project> styles <id> --json '{}'` then `mr.py approve <project> style <id>`.

### Adding or changing a style
`scaffold_style.py "<Name>"` copies the template; fill `style-config.json`, `STYLE.md`, `RULES.md`, `EDITING_PROMPT.md`; run `validate_style.py` (ranges, hex colours, safe zones, music and effect names, taxonomy), then `variation_report.py` (every pair must differ in at least 5 structural dimensions; the matrix shows where a new style is too close). Render one test short in it before presenting it.
