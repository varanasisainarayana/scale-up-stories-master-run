# Workflow: Content Distribution

```
accounts + mapping ok → distribution plan → write metadata → validate → present counts + table → record Gate 4
```
| Situation | Action |
|---|---|
| Style mapped to an unknown account | Warning printed; ask the user to fix mapping or add the account. |
| Account has `daily_limit` below its task count | Not an error here; scheduling spreads posts over days (skill 09). |
| User moves a video to another account | Edit the mapping or add/remove the task; re-validate; re-ask approval for the moved task only. |
| User wants one style on one account only | Edit `mapping.json` (never code). |
| New account added later | Add its file and mapping; re-run `plan`; existing tasks and metadata are kept. |
