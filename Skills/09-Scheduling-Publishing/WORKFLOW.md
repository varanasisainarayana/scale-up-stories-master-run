# Workflow: Scheduling & Publishing

```
Gate 4 ok → propose schedule → Gate 5 → (installer yes) → job runs: due? approvals valid? limit ok? claim → upload → confirm → history
```
State: `Ready for distribution` → `Awaiting publishing approval` → `Scheduled` → `Published` (when every task is published).

| Outcome | Task status | Next |
|---|---|---|
| Not due yet | `scheduled` | waits (YouTube: uploads up to 24 h early, with `publishAt`) |
| Approval changed after approval | `blocked` | re-approve |
| Daily limit reached | `scheduled` (moved +1 day) | automatic |
| Login/auth refused before any upload | `retry` (then `failed` after `retry.max`) | user reconnects the account |
| Upload started, no confirmation | `needs_check` | user checks; never auto-retried |
| Overdue > `grace_hours` | `missed` | user chooses reschedule or cancel |
| Confirmed | `published` + history row (post id, URL, times) | analytics later |

**Mac asleep / offline / off:** launchd does not run during sleep; it runs after wake. Tasks overdue by up to `grace_hours` (default 6) post on wake; later ones are `missed` rather than posting at a surprising time. Offline: auth fails before any upload → retried. Off: nothing runs; same rule on next start. For unattended reliability a hosted scheduler would be needed; that needs the user's approval and is not set up.
