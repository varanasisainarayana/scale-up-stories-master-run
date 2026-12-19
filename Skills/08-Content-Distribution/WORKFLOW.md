# Workflow: Content Distribution

```
accounts + mapping ok → distribution plan → write metadata → validate → present counts + table → record Gate 4
```
| Situation | Action |
|---|---|
| Style mapped to an unknown account | Warning printed; ask the user to fix mapping or add the account. |
| Account has `daily_limit` below its task count | Not an error here; scheduling spreads posts over days (skill 09). |
| User moves a video to another account | Edit the mapping or add/remove the task; re-validate; re-ask approval for the moved task only. |
| User wants a different style on some accounts | `account_styles.py set <Style-id> <accounts…>` (never code). |
| User wants a specific short on an account | `distribution.py assign <project> --set ACCOUNT=SHORT`. |
| New account added later | Add its file and mapping; re-run `plan`; existing tasks and metadata are kept. |
