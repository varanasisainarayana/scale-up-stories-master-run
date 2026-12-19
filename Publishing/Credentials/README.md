# Credentials

**No secret ever goes in this folder, in a prompt, or in chat.** Secrets live in the macOS Keychain (service `MasterRun`) or in an environment variable named `MR_SECRET_<NAME>` (name upper-cased, non-letters become `_`).

| Keychain name | What | How to get it |
|---|---|---|
| `youtube:<account>:client-id` / `client-secret` | Google OAuth client (Desktop type) | Google Cloud Console → APIs → enable YouTube Data API v3 (and YouTube Analytics API) → Credentials |
| `youtube:<account>:refresh-token` | Long-lived login for that channel | `python3 Skills/09-Scheduling-Publishing/Scripts/connect_youtube.py <account>` (you sign in in the browser) |
| `instagram:<account>:access-token` | Long-lived Instagram access token | Meta developer app → Instagram API → generate token; the account must be Business or Creator |
| `pexels:api-key`, `pixabay:api-key` | Free stock APIs | Free sign-up on each site |

Store one: `python3 Integrations/Tools/mr.py secret set youtube:yt-main:client-id` (the value is typed hidden). Check: `... secret has <name>`.
Sharing MasterRun: `.gitignore` already excludes account files and schedules; each person connects their own accounts.
