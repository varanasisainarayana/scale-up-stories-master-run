# Examples: Scheduling & Publishing

**Request:** "Schedule these for tomorrow 9 am, two a day per account."
1. `schedule.py build P --start "2026-12-20T09:00+05:30" --spacing-minutes 180 --per-account-per-day 2` → "proposed 40 task(s)".
2. Agent shows the table and the YouTube-early-upload / Instagram-needs-Mac-on note. User: "approved". `mr.py approve P publishing --all`.
3. Agent asks: "May I install the background job (checks every 5 minutes, dry-run only until you switch live)?" User: "yes" → `install_scheduler.py install --approved`.
4. Dry runs show "would publish". User flips `dry_run_default: false`, says yes to live → reinstall with `--live`; first post is a private YouTube test the user checks.

**Failure:** Instagram upload returns 500 after the file went up → `needs_check`; the agent tells the user to look at the account, does nothing else automatically.
