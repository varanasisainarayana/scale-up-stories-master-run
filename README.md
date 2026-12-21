# MasterRun

A portable, folder-based AI content workflow. Give Claude a master video (plus a script, references and style notes) and it extracts shorts, styles them, asks for your approval at each gate, schedules and publishes to Instagram and YouTube through their official APIs, and reports how each post performed. There is no app: the folder, its skills and a few small scripts do the work.

```
Master video → analysis → shorts → styles → assets → edit → QA → approval → account mapping → schedule → publish → analytics
```

**Start here:** open this folder in Claude Code (or the Claude desktop app's Code tab). **If you will run it by prompting only, read [Docs/USER_GUIDE.md](Docs/USER_GUIDE.md)** (permissions, the five gates, inputs, analytics, flowcharts in [Docs/FLOWCHARTS.md](Docs/FLOWCHARTS.md)). To install on a new Mac, follow [SETUP_GUIDE.md](SETUP_GUIDE.md). Claude reads [CLAUDE.md](CLAUDE.md) and [MASTER_PROMPT.md](MASTER_PROMPT.md) by itself. Then just ask, for example:

> Run a first MasterRun on this video. It is a case study with one presenter, Telugu-English. Analyse, find 3 shorts, style, caption, QA. Do not publish. Stop for my approval at each gate. Ask before using any outside tool.

More prompts: [Docs/PROMPT_COOKBOOK.md](Docs/PROMPT_COOKBOOK.md).

## What is inside

| Folder | What it is |
|---|---|
| `MASTER_PROMPT.md`, `CLAUDE.md` | The orchestrator: rules, folder map, skill order, approval gates, resume rules |
| `Skills/01…10` | The 10 master skills (each: SKILL, MASTER_PROMPT, INSTRUCTIONS, WORKFLOW, RULES, INPUT_SCHEMA, OUTPUT_SCHEMA, TOOLS, VALIDATION, EXAMPLES, Scripts/) |
| `Styles/` | Reusable looks as data. Today: one house style, `Style-01-ScaleUp-Master`. Add one without touching anything else |
| `Docs/` | **User documentation**: user guide, inputs checklist, prompt cookbook, flowcharts, analytics guide, troubleshooting, first-run report |
| `Inputs/`, `References/`, `Assets/` | What you provide, and the licensed assets collected |
| `Projects/<id>/` | One folder per project: manifest (state), analysis, shorts, styled videos, approvals, final exports |
| `Publishing/` | Accounts (each with its style), credential *references*, schedules, history |
| `Integrations/` | `Tools/mr.py` (state, approvals, secrets, doctor), the Remotion graphics project, notes on Chrome, MCP and desktop apps |
| `Analytics/`, `Logs/`, `Config/`, `Prompts/`, `Templates/` | Published-post registry, snapshots and reports; logs; settings; reusable prompts; templates |

## What was verified, and what was not

**Verified by a real run (2026-12-21, case study "V2 ISRO", 29 accounts):** transcription with Whisper large-v3 (MLX), shorts, the master style, captions, QA, per-account copy, the five approval gates, and **live publishing: 27 of 29 posts went live** (17 of 17 YouTube Shorts, 10 of 12 Instagram Reels), each link checked on its platform. Full account, with every defect found: [Docs/FIRST_RUN_REPORT_V2_ISRO.md](Docs/FIRST_RUN_REPORT_V2_ISRO.md).

Also checked with automated tests: project state and approvals (10 tests), the publishing engine against a fake network (11 tests), analytics collection against a fake network (5 tests). Run them: `bash Integrations/Tools/run_tests.sh`.

**Not verified yet:** real analytics collection (the collector has not run on live accounts for a full cycle), the scheduler job (launchd) running unattended, stock-footage downloads, any AI generation tool, podcasts (no speaker detection, no podcast style), and posting two Instagram accounts that failed every upload (`ig-scaleup-bites`, `ig-insights-by-satish`). Exact Telugu wording is never certain: captions are reviewed by a person.

**Known open defects** (details and fixes in the first-run report): Instagram uploads are intermittently refused on some accounts; Telugu listening cuts long phrases; no automatic check that stamps match the spoken words; no music is bundled, and a render without music still passes QA.

Rendering is not fast: about 2-3 minutes per 25-second video on this Mac (the full sample run, 4 videos, took 14 minutes).

End-to-end sample run: `bash Integrations/Tools/tests/e2e.sh`.

## Licences and policies

Remotion is free for individuals and teams of up to 3 people; a company licence is needed beyond that ([remotion.dev/license](https://www.remotion.dev/license)). Use only assets you have rights to; every external asset is logged with source and licence. Follow Instagram and YouTube policies; MasterRun uses their official APIs only.

## Business styles, assets and tools (v2)
- **One house style**, `Styles/Style-01-ScaleUp-Master`, measured shot by shot from the owner's own edits (Amazon Ergo, Marsh IPL vs PSL, Marvel vs Sony): two-line title hook, short presenter beats cut against the real thing, source chips, logo plates, stamped numbers with red pills, light cards with sources, A/B recap pills, a quiet music bed and a "Follow @handle" end card per account. The earlier twelve styles were removed on 2026-12-19 (moved to the Trash). Measurements: `References/User-Reference-Edits/MASTER-STYLE-SPEC.md`.
- **Distribution**: every account has one style (`account_styles.py`), and each case study posts ONE short per account (`distribution.py assign`). Only the short x style pairs the accounts need are rendered.
- **Permissions**: every outside tool (Chrome web pictures, Canva AI images, stock APIs, apps, MCPs) is used only after the owner's yes for that project, recorded with `mr.py permission`.
- **Playbook**: `References/Business-Playbook/` (12 content categories, storytelling, fact integrity, visual treatments, B-roll, sound design, podcasts, platforms, distribution) with the sources and their limits.
- **Choosing**: `Skills/04-Style-Management/Scripts/recommend_style.py` ranks styles with reasons and proposes a distinct variation set; the user approves or picks any style by hand.
- **Libraries**: `Assets/Audio/Music` (acquisition guide, licence catalogue, selector; no music is bundled), `Assets/Audio/SFX` (9 original CC0 effects), `Assets/Presets` (typography, caption presets, podcast layouts, graphic prop examples), `Assets/B-Rolls/<category>` (what to search for, what to avoid, when AI is acceptable).
- **Honest status**: see "What was verified" above and [Docs/FIRST_RUN_REPORT_V2_ISRO.md](Docs/FIRST_RUN_REPORT_V2_ISRO.md).
