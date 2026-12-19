# MasterRun

A portable, folder-based AI content workflow. Give Claude a master video (plus a script, references and style notes) and it extracts shorts, styles them, asks for your approval at each gate, schedules and publishes to Instagram and YouTube through their official APIs, and reports how each post performed. There is no app: the folder, its skills and a few small scripts do the work.

```
Master video → analysis → shorts → styles → assets → edit → QA → approval → account mapping → schedule → publish → analytics
```

**Start here:** open this folder in Claude Code (or the Claude desktop app's Code tab), then follow [SETUP_GUIDE.md](SETUP_GUIDE.md). Claude reads [CLAUDE.md](CLAUDE.md) and [MASTER_PROMPT.md](MASTER_PROMPT.md) by itself. Then just ask, for example:

> Analyze this master video and script, extract two engaging shorts, convert both into four styles, and prepare them for publishing based on my configured accounts.

## What is inside

| Folder | What it is |
|---|---|
| `MASTER_PROMPT.md`, `CLAUDE.md` | The orchestrator: rules, folder map, skill order, approval gates, resume rules |
| `Skills/01…10` | The 10 master skills (each: SKILL, MASTER_PROMPT, INSTRUCTIONS, WORKFLOW, RULES, INPUT_SCHEMA, OUTPUT_SCHEMA, TOOLS, VALIDATION, EXAMPLES, Scripts/) |
| `Styles/` | Reusable looks as data (3 starters). Add one without touching anything else |
| `Inputs/`, `References/`, `Assets/` | What you provide, and the licensed assets collected |
| `Projects/<id>/` | One folder per project: manifest (state), analysis, shorts, styled videos, approvals, final exports |
| `Publishing/` | Accounts, credential *references*, style-to-account mapping, schedules, history |
| `Integrations/` | `Tools/mr.py` (state, approvals, secrets, doctor), the Remotion graphics project, notes on Chrome, MCP and desktop apps |
| `Analytics/`, `Logs/`, `Config/`, `Prompts/`, `Templates/` | Reports, logs, settings, reusable prompts, templates |

## What was verified, and what was not

Checked on this Mac with automated tests and a generated sample video:
- project state, approvals (voided when anything changes), duplicate-publish ledger, secrets from environment: 10 tests
- publishing engine against a **fake** network (dry run, approvals, claim-once, failure after upload start, retries, daily limit, missed-after-sleep, Instagram flow): 11 tests
- analytics collection against a fake network and report building: 5 tests
- transcription (whisper-cli), pause detection, cutting, a full styled render (reframe, punch-in, captions, hook, loudness), QA checks, number card, Remotion cards: run on the sample

**Not verified (needs your accounts):** uploading to real YouTube or Instagram accounts, the Google sign-in script, the launchd job installed and running, stock-footage downloads from Pexels/Pixabay, real analytics calls, exact Telugu wording (large-v3 gives an English rendering with timing, which is what the pipeline uses). Treat the first live post as a test.

Rendering is not fast: about 2-3 minutes per 25-second video on this Mac (the full sample run, 4 videos, took 14 minutes).

Run everything: `bash Integrations/Tools/run_tests.sh`. End-to-end sample run: `bash Integrations/Tools/tests/e2e.sh`.

## Licences and policies

Remotion is free for individuals and teams of up to 3 people; a company licence is needed beyond that ([remotion.dev/license](https://www.remotion.dev/license)). Use only assets you have rights to; every external asset is logged with source and licence. Follow Instagram and YouTube policies; MasterRun uses their official APIs only.

## Business styles, assets and tools (v2)
- **One house style**, `Styles/Style-01-ScaleUp-Master`, measured shot by shot from the owner's own edits (Amazon Ergo, Marsh IPL vs PSL, Marvel vs Sony): two-line title hook, short presenter beats cut against the real thing, source chips, logo plates, stamped numbers with red pills, light cards with sources, A/B recap pills, a quiet music bed and a "Follow @handle" end card per account. The earlier twelve styles were removed on 2026-12-19 (moved to the Trash). Measurements: `References/User-Reference-Edits/MASTER-STYLE-SPEC.md`.
- **Distribution**: every account has one style (`account_styles.py`), and each case study posts ONE short per account (`distribution.py assign`). Only the short x style pairs the accounts need are rendered.
- **Permissions**: every outside tool (Chrome web pictures, Canva AI images, stock APIs, apps, MCPs) is used only after the owner's yes for that project, recorded with `mr.py permission`.
- **Playbook**: `References/Business-Playbook/` (12 content categories, storytelling, fact integrity, visual treatments, B-roll, sound design, podcasts, platforms, distribution) with the sources and their limits.
- **Choosing**: `Skills/04-Style-Management/Scripts/recommend_style.py` ranks styles with reasons and proposes a distinct variation set; the user approves or picks any style by hand.
- **Libraries**: `Assets/Audio/Music` (acquisition guide, licence catalogue, selector; no music is bundled), `Assets/Audio/SFX` (9 original CC0 effects), `Assets/Presets` (typography, caption presets, podcast layouts, graphic prop examples), `Assets/B-Rolls/<category>` (what to search for, what to avoid, when AI is acceptable).
- **Honest status**: see "Verified and not verified" in `SETUP_GUIDE.md`.
