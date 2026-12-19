---
name: mr-09-scheduling-publishing
description: "Build and run the publishing schedule for approved videos on YouTube and Instagram via official APIs, with a persistent local scheduler, duplicate prevention, retries and history. Use only after distribution is approved and the user asks to schedule or publish."
---

# 09 Scheduling & Publishing

**Purpose:** put approved videos on the user's accounts at the approved times, once each, and keep an honest record.

**Use when:** Gate 4 is approved and the user asks to schedule, publish now, reschedule, cancel, retry, or check status.
**Needs:** approved distribution tasks, connected accounts (secrets in Keychain), a proposed schedule. **Makes:** `Publishing/Schedules/<project>.json`, `Publishing/Publishing-History/{history,ledger}.jsonl`, the launchd job.
**Depends on:** skills 07-08; official APIs; macOS `launchd`. **Approval:** Gate 5 (the exact schedule) AND, separately, the user's yes to installing the background job and to turning live publishing on. **Errors:** see `WORKFLOW.md`; anything uncertain after an upload started becomes `needs_check` and is never retried blindly.

**Honest status:** the adapters and scheduler are tested against a *fake* network (11 tests). They have **not** been run against real YouTube or Instagram accounts yet; the first live post must be a test (private or unlisted on YouTube; a test Instagram account).
