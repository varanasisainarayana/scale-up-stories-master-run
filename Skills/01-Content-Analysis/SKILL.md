---
name: mr-01-content-analysis
description: "Analyze a master video, script, transcript or case study: transcribe, compare with the script, extract facts and strong moments, and interview the user when there is no script. Use at the start of every MasterRun project."
---

# 01 Content Analysis

**Purpose:** understand what the master video says before anything is cut. Produce a trustworthy transcript, a script check, the key messages and facts, and a ranked list of strong moments.

**Use when:** a master video, script, transcript or case study arrives; or a script is missing and the user must be interviewed.

**Needs:** a master video (required); script, transcript, case study, brief (optional). **Makes:** `Projects/<id>/Analysis/` files listed in `OUTPUT_SCHEMA.md`.
**Depends on:** `whisper-cli` + a model, `ffmpeg` (see `mr.py doctor`). **Approval:** none to analyse; the findings are shown to the user, and open questions must be answered before facts are used on screen.
**Errors:** missing tool or model → say what and how to install; unreadable video → stop and report; poor transcript → mark the weak lines, ask the user, never guess.

Files: `MASTER_PROMPT.md` (role), `INSTRUCTIONS.md` (steps), `WORKFLOW.md` (order, state, errors), `RULES.md`, `INPUT_SCHEMA.md`, `OUTPUT_SCHEMA.md`, `TOOLS.md`, `VALIDATION.md`, `EXAMPLES.md`.
