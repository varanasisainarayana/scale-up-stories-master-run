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

Open `MasterRun` in Claude Code. Claude reads `CLAUDE.md` and `MASTER_PROMPT.md` and loads the 10 skills (`.claude/skills/`). Give Claude access to Chrome (the Claude in Chrome extension or the built-in browser) if you want it to research stock footage, logos or facts: **you** grant that access; Claude does not assume it.

## 4. Connect your accounts (you do this; Claude never sees a password)

1. Copy `Publishing/Accounts/templates/account.template.json` (YouTube) or `instagram.template.json` to `Publishing/Accounts/<account_id>.json` and fill in the name, niche, audience, time zone, daily limit, hashtag rules. No tokens in these files.
2. Give each account its style (one style per account): `python3 Skills/08-Content-Distribution/Scripts/account_styles.py set <Style-id> --all` (see `Publishing/Account-Style-Mapping/README.md`).
3. Store secrets in the macOS Keychain (typed hidden): `python3 Integrations/Tools/mr.py secret set <name>` for the names in your account file. Details and where to get each value: `Publishing/Credentials/README.md`.
4. YouTube sign-in: `python3 Skills/09-Scheduling-Publishing/Scripts/connect_youtube.py <account_id>` (opens your browser).
5. Credentials (private, never in git): `cp .env.example .env`, `chmod 600 .env`, put the Meta access token in `META_ACCESS_TOKEN=`, save the Google OAuth client JSON as `Publishing/Credentials/youtube_client_secret.json`, then connect each YouTube channel once with `connect_youtube.py <account_id>`. Check with `mr.py secret status`. Details: `Publishing/Credentials/README.md`.
Until a post has gone out successfully as a test, treat the publishing path as unproven.

## 5. Add your material and run

Put the master video in `Inputs/Master-Videos/`, the script (optional) in `Inputs/Scripts/`, references in `References/Reference-Videos/`. Then tell Claude what you want in plain words. Claude will stop and ask at five points: shorts, style, final videos, distribution, publishing schedule.

No script? Claude transcribes the video and interviews you with a few targeted questions instead. The transcript wins when it differs from the script.

## 6. Scheduled publishing: what happens when the Mac sleeps

Publishing is off (dry run) by default. To go live you do two things on purpose: set `"publishing": {"dry_run_default": false}` in `Config/local.json`, and approve installing the background job (`install_scheduler.py install --approved --live`).

| Mac state | What happens |
|---|---|
| Awake and online | Posts at the approved time. YouTube posts are uploaded up to a day early as private with YouTube's own `publishAt`, so they publish even if the Mac is then off. Instagram has no native scheduling here: the Mac must be on. |
| Asleep | The job runs when the Mac wakes. A post overdue by up to 6 hours (setting `publishing.grace_hours`) is sent on wake; later than that it is marked `missed` and waits for you. |
| Offline | The login step fails before any upload, so it is safe: it retries (2 times, 10 minutes apart), then stops as `failed`. |
| Powered off | Nothing runs. Same rules apply when it next starts. |
| Upload started but no confirmation | Marked `needs_check`; never retried automatically. Look at the account first. |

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

## 8. Sharing MasterRun with a teammate

Copy the folder without `Inputs/`, `Projects/`, `Logs/` and your account files (the `.gitignore` already excludes them). Never copy Keychain items; each person connects their own accounts.

## Business content setup (v2)
1. **Music**: nothing is bundled. Download or generate instrumental tracks you may use commercially into `Assets/Audio/Music/<category>/` and add each to `Assets/Audio/Music/catalog.json` (see that folder's README). Without any, videos render without music and say so.
2. **Fonts**: the styles use Georgia, Avenir Next (+Condensed), Helvetica Neue, Menlo, DIN Alternate (installed on macOS). On another computer check `fc-list | grep -i "<name>"`.
3. **Graphics**: `cd Integrations/Tools/remotion && npm install`; the first render downloads Remotion's browser (about 100-200 MB). Remotion needs a company licence for teams larger than 3 people.
4. **Accounts**: one style per account (`account_styles.py`); each case study posts ONE short per account (`distribution.py assign`), see `Publishing/Account-Style-Mapping/README.md`.
5. **AI visuals/music** are off by default (`assets.ai_clips: "off"`); each AI asset needs your approval and is labelled illustrative.

### Verified and not verified (2026-12-19)
Verified on this Mac with sample material: transcription pipeline, classification/beat/moment tools, the house style's validation, renderer features (title hook, chips, logo plates, stamps, tags, blur-fit and push-in stills, pills, end card; rendered on a 14 s piece of real presenter footage with placeholder pictures; the look with real B-roll has not been judged yet), the per-project permission gate, graphics integrity checks, approvals bound to content hashes, a dry-run publishing and scheduling run. **Not verified**: real YouTube/Instagram API publishing and OAuth, the launchd job on your account, stock-site downloads, any AI generation tool, real analytics, exact Telugu words (the small model cannot decode Telugu; Whisper large-v3 in English mode gave a coherent English rendering with timestamps on your five edits, 3 to 4 times faster than real time, but its figures are not checked against the audio and it is a rendering, not what was said, so it is never shown on screen: Roman-script captions are made per short from the Telugu heard phrase by phrase plus that meaning, written by the agent and reviewed by the owner, and their accuracy on your real footage is not yet verified), automatic speaker detection (not built), real founder photos and real map data in graphics.
