# Tools: Scheduling & Publishing

| Tool | Used for | Status |
|---|---|---|
| `Scripts/schedule.py` | build, list, cancel, reschedule | tested via the runner tests |
| `Scripts/publish_runner.py` | the due-task engine; dry run by default | tested with a fake network |
| `Scripts/adapters.py` | YouTube Data API v3 resumable upload (`publishAt`), Instagram Graph API Reels resumable upload + `media_publish` | **not run live** |
| `Scripts/connect_youtube.py` | OAuth sign-in (PKCE, loopback), token to Keychain | **not run live** |
| `Scripts/install_scheduler.py` | launchd job; refuses without `--approved` | writes a plist; not installed here |
| `mr.py publish-claim / ledger / schedule-status / secret` | safety and status | tested |

API notes: Meta documents several Graph API versions; the version is a setting per account (`auth.api_version`). Instagram needs a Business or Creator account and may require app review for production use. YouTube's upload cost and quotas have changed recently; check the Google Cloud console for the project's real limits.
