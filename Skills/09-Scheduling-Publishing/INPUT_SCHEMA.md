# Input schema: Scheduling & Publishing

| Input | Source |
|---|---|
| Approved tasks | manifest `distribution` (Gate 4) |
| Start time and spacing | user; ISO with offset, e.g. `2026-12-20T09:00+05:30` |
| Account files | `Publishing/Accounts/<id>.json` (`timezone`, `daily_limit`, `auth.keychain`, `ig_user_id`, `api_version`) |
| Secrets | Keychain service `MasterRun` or env `MR_SECRET_<NAME>` |
| Settings | `Config/settings.json` `publishing.{dry_run_default, poll_minutes, grace_hours, retry, youtube_daily_upload_cap}` |
| Live switch | `Config/local.json` `publishing.dry_run_default: false` AND `--live` |

Schedule file `Publishing/Schedules/<project>.json`: `{"project", "tasks":[{"task_id","render_id","account_id","platform","publish_at","status","attempts","retry_at","post_id","post_url","error"}]}`.
