# Credentials

Only two things are needed, and both stay private on this Mac:

| What | Where it goes |
|---|---|
| **Meta access token** (Instagram, all accounts) | `.env` -> `META_ACCESS_TOKEN=...` |
| **Google OAuth client JSON** (YouTube, all channels) | this folder, as `youtube_client_secret.json` (or any path, set in `.env` as `YOUTUBE_CLIENT_SECRET_FILE`) |

Setup:
1. `cp .env.example .env` in the MasterRun folder, then `chmod 600 .env`.
2. Paste the Meta token after `META_ACCESS_TOKEN=`.
3. Save the Google JSON here as `Publishing/Credentials/youtube_client_secret.json`.
4. Connect each YouTube channel once (you sign in with the Google account that owns it; its login is saved in `.env` by itself):
   `python3 Skills/09-Scheduling-Publishing/Scripts/connect_youtube.py yt-scaleupsnap`
5. Check: `python3 Integrations/Tools/mr.py secret status` (shows found / missing, never the values).

Account details (names, handles, channel and Instagram ids, style) stay in `Publishing/Accounts/<id>.json`; those files hold no secrets, only the names of the credentials they use.
`.env`, `.env.*` (except `.env.example`) and every `*.json` in this folder are git-ignored, so nothing here reaches GitHub. Never paste these values into chat.
Advanced: environment variables `MR_SECRET_<NAME>` override `.env`; `mr.py secret set <name> --keychain` uses the macOS Keychain instead.
