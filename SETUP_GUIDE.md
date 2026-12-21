# Setup guide

For a new person on a new Mac. About 30 minutes, plus waiting for downloads.

## 1. Install the tools (Apple Silicon Mac, macOS 15 or later)

```bash
brew install ffmpeg whisper-cpp python@3.12 node git yt-dlp
```
`yt-dlp` is optional (reference videos from a link). Install Claude Code (`npm i -g @anthropic-ai/claude-code`, then sign in yourself) or use the Claude desktop app.

Telugu-English speech needs Whisper large-v3 on Apple silicon (the `small` model below cannot decode Telugu). Once: `python3 -m venv .venv && .venv/bin/pip install mlx-whisper==0.4.3`, and the model `mlx-community/whisper-large-v3-mlx` (about 3 GB) in the Hugging Face cache; `mr.py doctor` shows whether it is ready, and `transcribe.py` then uses it by itself. For English-only audio or a quick check, the fast `small` model:
```bash
mkdir -p ~/.whisper-models
curl -L -o ~/.whisper-models/ggml-small.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin
```
If your model is somewhere else: copy `Config/local.example.json` to `Config/local.json` and set `transcription.model_path`.

Optional graphics (number cards with charts, logo cards, mock pages): `cd Integrations/Tools/remotion && npm install`. The first render downloads Remotion's own browser (about 100-200 MB). FFmpeg-only fallback cards work without it.

## 2. Check the Mac

```bash
python3 Integrations/Tools/mr.py doctor
```
It lists what is installed and what is missing, why it matters, and the fix. "Required" items must be fixed; the rest unlock extra features. Run it again whenever something seems off.

## 3. Open the folder in Claude

Open `MasterRun` in Claude Code. Claude reads `CLAUDE.md` and `MASTER_PROMPT.md` and loads the 10 skills (`.claude/skills/`). You then work **only by prompting**: Claude runs every command and shows you the result. Read [Docs/USER_GUIDE.md](Docs/USER_GUIDE.md) next.

Three kinds of permission are involved (full table in the user guide):
1. **Claude Code** asks before running commands or editing files in this folder. Choose Allow.
2. **MasterRun, per project**: Claude asks before using any outside tool (Chrome pictures, Canva AI, stock sites, a font download, an app, a connector) and records your answer. Give Claude access to Chrome (the Claude in Chrome extension or the built-in browser) if you want it to find pictures or check facts: **you** grant that, Claude does not assume it.
3. **Accounts**: the Meta token and Google sign-ins below. You create them; Claude never sees a password.

## 4. Connect your accounts (you do this; Claude never sees a password)

Secrets live only in the private `.env` file and `Publishing/Credentials/` (both git-ignored). Check what is found at any time, without showing values: ask Claude, or `python3 Integrations/Tools/mr.py secret status`.

1. **Account files.** Copy `Publishing/Accounts/templates/account.template.json` (YouTube) or `instagram.template.json` to `Publishing/Accounts/<account_id>.json` and fill in the name, handle, niche, audience, time zone, daily limit, tone and hashtag rules (`always_hashtags` go on every post of that account). No tokens in these files. Or tell Claude your accounts and let it draft them.
2. **Style per account** (one style per account): `account_styles.py set <Style-id> --all` (see `Publishing/Account-Style-Mapping/README.md`).
3. **Instagram.** Each account must be a professional (Business or Creator) account connected through your Meta business portfolio. Create one **System User access token** with `instagram_basic` and `instagram_content_publish`, and put it in `.env` as `META_ACCESS_TOKEN=` (`cp .env.example .env`, `chmod 600 .env`). Each account file needs its `ig_user_id`.
4. **YouTube.** In Google Cloud Console create a project, enable **YouTube Data API v3**, and create an **OAuth client of type "Desktop app"**. Save its JSON as `Publishing/Credentials/youtube_client_secret.json`. Then connect each channel once: `python3 Skills/09-Scheduling-Publishing/Scripts/connect_youtube.py <account_id>` (you sign in with the Google account that owns the channel; its login is saved in `.env`). Or ask Claude to run it for you; **you** type the Google password in the browser.
5. **YouTube limits to know.** A new Google project gets about 6 uploads a day in total, and Google may keep videos from an unaudited project private. If your quota is higher, set it: in `Config/local.json`, `"publishing": {"youtube_daily_upload_cap": <your number>}`.
6. Check: `mr.py secret status`. Details: `Publishing/Credentials/README.md`.

The publishing path was **proven on a live run on 2026-12-21** (27 of 29 posts), but each new setup should still start with one test post per platform.

## 5. Add your material and run

Put the master video in `Inputs/Master-Videos/`, the script (optional) in `Inputs/Scripts/`, references in `References/Reference-Videos/`. Then tell Claude what you want in plain words. Claude will stop and ask at five points: shorts, style, final videos, distribution, publishing schedule.

No script? Claude transcribes the video and interviews you with a few targeted questions instead. The transcript wins when it differs from the script.

## 6. Scheduled publishing: what happens when the Mac sleeps

Publishing is off (dry run) by default. **To post now** you do one thing on purpose: set `"publishing": {"dry_run_default": false}` in `Config/local.json` (Claude does this when you say "go live"), then Claude posts task by task with `publish_runner.py --live --once-task ...`, after your Gate 5 approval. **To post on a schedule while you are away** you also approve installing the background job (`install_scheduler.py install --approved --live`); that job has not been tried unattended yet. Always post **one Instagram and one YouTube test first**.

| Mac state | What happens |
|---|---|
| Awake and online | Posts at the approved time. YouTube posts are uploaded up to a day early as private with YouTube's own `publishAt`, so they publish even if the Mac is then off. Instagram has no native scheduling here: the Mac must be on. |
| Asleep | The job runs when the Mac wakes. A post overdue by up to 6 hours (setting `publishing.grace_hours`) is sent on wake; later than that it is marked `missed` and waits for you. |
| Offline | The login step fails before any upload, so it is safe: it retries (2 times, 10 minutes apart), then stops as `failed`. |
| Powered off | Nothing runs. Same rules apply when it next starts. |
| Upload started but no confirmation, or the platform refused it | Marked `needs_check`; never retried automatically. Claude checks the account for a post first, then releases the claim and retries only if there is none. |

For posting while your Mac is off, a hosted scheduler would be needed; that is not set up and would need your approval first.

## 7. Troubleshooting

| Problem | Try |
|---|---|
| `whisper model not found` | Step 1 model download; check `Config/local.json` path |
| Captions in a box of squares | The font is missing; the style falls back to Helvetica Neue; put a licensed `.ttf` in `Styles/<id>/Fonts/` |
| `QA failed: no frozen picture` on a real video | A talking head with a still frame for over a second is flagged; check the clip or relax `quality.max_freeze_seconds` |
| `refused: a number card needs a source` | Give the figure's source, or say it is spoken on camera |
| `blocked: approval missing or changed` | Something changed after you approved it; ask Claude to show the item and approve again |
| `needs_check` | An upload may have succeeded. Open the channel, then tell Claude what you found |
| YouTube posts come out private | Google keeps unverified API projects private until audited |
| Run the tests | `bash Integrations/Tools/run_tests.sh` |

## 8. Moving or sharing MasterRun

`git clone` the repository, or copy the folder without `Inputs/`, `Projects/`, `Logs/`. These are **not** in git and must be copied privately if you want them: `Publishing/Accounts/*.json`, `.env`, `Publishing/Credentials/youtube_client_secret.json`, `Config/local.json`. A teammate should connect their own YouTube channels (sign in again on their Mac). See "Moving MasterRun to another computer" in [Docs/USER_GUIDE.md](Docs/USER_GUIDE.md).

## Business content setup (v2)
1. **Music**: nothing is bundled. Download or generate instrumental tracks you may use commercially into `Assets/Audio/Music/<category>/` and add each to `Assets/Audio/Music/catalog.json` (see that folder's README). Without any, videos render without music and say so.
2. **Fonts**: the styles use Georgia, Avenir Next (+Condensed), Helvetica Neue, Menlo, DIN Alternate (installed on macOS). On another computer check `fc-list | grep -i "<name>"`.
3. **Graphics**: `cd Integrations/Tools/remotion && npm install`; the first render downloads Remotion's browser (about 100-200 MB). Remotion needs a company licence for teams larger than 3 people.
4. **Accounts**: one style per account (`account_styles.py`); each case study posts ONE short per account (`distribution.py assign`), see `Publishing/Account-Style-Mapping/README.md`.
5. **AI visuals/music** are off by default (`assets.ai_clips: "off"`); each AI asset needs your approval and is labelled illustrative.

### Verified and not verified (2026-12-19; **superseded**: see README "What was verified" and Docs/FIRST_RUN_REPORT_V2_ISRO.md, which cover the live run of 2026-12-21)
Verified on this Mac with sample material: transcription pipeline, classification/beat/moment tools, the house style's validation, renderer features (title hook, chips, logo plates, stamps, tags, blur-fit and push-in stills, pills, end card; rendered on a 14 s piece of real presenter footage with placeholder pictures; the look with real B-roll has not been judged yet), the per-project permission gate, graphics integrity checks, approvals bound to content hashes, a dry-run publishing and scheduling run. **Not verified**: real YouTube/Instagram API publishing and OAuth, the launchd job on your account, stock-site downloads, any AI generation tool, real analytics, exact Telugu words (the small model cannot decode Telugu; Whisper large-v3 in English mode gave a coherent English rendering with timestamps on your five edits, 3 to 4 times faster than real time, but its figures are not checked against the audio and it is a rendering, not what was said, so it is never shown on screen: Roman-script captions are made per short from the Telugu heard phrase by phrase plus that meaning, written by the agent and reviewed by the owner, and their accuracy on your real footage is not yet verified), automatic speaker detection (not built), real founder photos and real map data in graphics.
