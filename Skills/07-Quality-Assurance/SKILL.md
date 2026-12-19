---
name: mr-07-quality-assurance
description: "Validate rendered videos (technical checks plus a visual review sheet), present them for approval, and record approvals, rejections and change requests. Use after renders exist and before distribution."
---

# 07 Quality Assurance

**Purpose:** make sure what the user is asked to approve is technically sound, then record their decisions faithfully. Owns Gate 3 (video) and records every gate's decision.

**Use when:** renders exist; the user approves, rejects or requests changes at any gate; something changed after approval.
**Needs:** renders with files, style configs. **Makes:** QA results in the manifest, contact sheets in `Approvals/`, approval records `Approvals/<kind>.jsonl`.
**Depends on:** `ffmpeg`, `mr.py`. **Approval:** this skill *records* the user's decisions; it never decides for them. **Errors:** a failed check blocks the approval request until fixed or the user explicitly accepts the known issue (recorded in the note).
