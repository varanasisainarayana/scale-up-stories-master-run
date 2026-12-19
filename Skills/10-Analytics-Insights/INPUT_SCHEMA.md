# Input schema: Analytics & Insights

| Input | Source |
|---|---|
| Published posts | `Publishing/Publishing-History/history.jsonl` (`status: published`; dry-run rows are ignored) |
| Account auth | `Publishing/Accounts/<id>.json` + Keychain |
| Period | `--since`, report name |
| Metric list | `Config` `analytics.instagram_metrics` |
| Joins | manifest `renders` (style, short) and `shorts` (hook) |
