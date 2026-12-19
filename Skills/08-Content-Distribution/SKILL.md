---
name: mr-08-content-distribution
description: "Map approved videos to social accounts by style, write platform-specific metadata (YouTube titles/descriptions, Instagram captions/hashtags), and get distribution approval. Use after videos are approved and before scheduling."
---

# 08 Content Distribution

**Purpose:** decide which approved video goes to which account, and write the metadata for each, within each platform's limits and each account's rules.

**Use when:** Gate 3 is done and the user wants videos prepared for their accounts.
**Needs:** approved renders; `Publishing/Accounts/*.json`; each account's `style` (one per account) and the project's `Approvals/assignments.json` (one short per account). **Makes:** `Approvals/distribution-plan.json`, manifest `distribution` tasks with metadata, cover choices.
**Depends on:** skills 06-07; accounts configured. **Approval:** Gate 4 (distribution). **Errors:** no accounts or mapping → stop and show the template to copy; a post that breaks a limit or rule is fixed before it is shown.
