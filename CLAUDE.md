# MasterRun: instructions for Claude

This folder is a portable, folder-based AI content workflow. **Read `MASTER_PROMPT.md` first and follow it.** It lists the rules, the folder map, the 10 skills, the approval gates and how to resume.

Quick start for every session:
1. `python3 Integrations/Tools/mr.py doctor` (what this Mac can do)
2. `python3 Integrations/Tools/mr.py status` (open projects and their state)
3. Pick the skill from `MASTER_PROMPT.md` section 3. Skills load from `.claude/skills/mr-*`.

There is one house style, `Styles/Style-01-ScaleUp-Master` (measured from the owner's own edits). Ask the owner before using any outside tool, browser, AI generator, app or MCP for a project, and record it (`mr.py permission grant`); check it before use. Never publish without an explicit approval recorded with `mr.py approve`. Secrets only in the private `.env` / `Publishing/Credentials/` (git-ignored) or the Keychain, never in account files, chat or commits (`Publishing/Credentials/README.md`). Never edit `Inputs/` or `References/`. Do not claim a render, schedule or post unless `mr.py` or the platform confirms it.

Users run you **by prompting only**. Never tell them to type terminal commands: run them yourself and explain the result. The user documentation is in `Docs/` (`USER_GUIDE.md`, `INPUTS_CHECKLIST.md`, `PROMPT_COOKBOOK.md`, `FLOWCHARTS.md`, `ANALYTICS_GUIDE.md`, `TROUBLESHOOTING.md`); the real status and open defects are in `Docs/FIRST_RUN_REPORT_V2_ISRO.md`. Read `MASTER_PROMPT.md` section 10 before publishing anything.
