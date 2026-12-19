# Output schema: Scheduling & Publishing

- Schedule file (above). Statuses: `scheduled, retry, blocked, missed, needs_check, failed, published, cancelled`.
- `Publishing/Publishing-History/history.jsonl` rows: `{task_id, project, render_id, account_id, platform, scheduled_at, actual_at, status, post_id, post_url, failure}`.
- `Publishing/Publishing-History/ledger.jsonl`: `{at, task, event: claimed|released}`.
- `~/Library/LaunchAgents/com.masterrun.publisher.plist` (only after the user's yes); logs in `Logs/publisher.*.log`.
- Manifest `tasks.<task_id>` mirror of time and metadata for approval binding.
