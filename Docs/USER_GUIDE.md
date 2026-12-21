# MasterRun user guide (for people who only talk to Claude)

You do not need a terminal. You open this folder in Claude Code, type what you want in plain words, and answer Claude's questions. Claude runs the scripts, shows you the results, and **stops at five points where only you can decide**.

Diagrams for everything below: [FLOWCHARTS.md](FLOWCHARTS.md). Ready-to-paste prompts: [PROMPT_COOKBOOK.md](PROMPT_COOKBOOK.md). What to prepare: [INPUTS_CHECKLIST.md](INPUTS_CHECKLIST.md).

---

## 1. What MasterRun does

You give it **one long video** (a case study or a podcast). It gives you:

1. **Shorts** cut from that video, each starting and ending on real pauses.
2. **Edited vertical videos** (1080 x 1920) in your house style: title hook, captions in Roman-script Telugu-English, real pictures, stamped numbers, light cards, end card.
3. **A title, caption and hashtags for every account**, different wording on each.
4. **Live posts** on YouTube Shorts and Instagram Reels, with the links saved.
5. **Analytics** on how each post performed, and proposals for what to try next.

It never publishes, spends money, or uses an outside tool without your yes.

---

## 2. One-time setup (about an hour, once per computer)

Ask Claude: **"Run the MasterRun setup check and tell me what is missing."** Claude runs `mr.py doctor` and explains the result.

| Need | What it is for | Who does it |
|---|---|---|
| Apple Silicon Mac, macOS 15+ | Whisper large-v3 (MLX) runs only on Apple chips | you |
| Claude Code or the Claude desktop app (Code tab), signed in | where you type | you |
| FFmpeg, Node, Python 3.12, Whisper model, `.venv`, Remotion | transcription, rendering, cards | Claude installs after you say yes; see [SETUP_GUIDE.md](../SETUP_GUIDE.md) |
| Claude in Chrome extension (or the built-in browser) | finding pictures and checking facts | you install and sign in |
| Instagram access token (Meta) | posting Reels | you create it, put it in `.env` |
| Google OAuth client file + one sign-in per YouTube channel | posting Shorts | you create the client, sign in per channel |
| One file per account in `Publishing/Accounts/` | handle, niche, tone, hashtags, style | Claude drafts from your answers |

**Passwords and tokens:** you type or paste them into the private `.env` file or the Google sign-in page yourself. Claude never asks you to paste them into chat and never prints them.

---

## 3. The three kinds of permission

| Layer | What it is | When you will see it | What you do |
|---|---|---|---|
| **1. Claude Code** | Permission to run commands and edit files in the MasterRun folder | Claude Code asks before each new kind of action | Choose Allow. You can allow the `mr.py` and `python3 Skills/...` commands once so it stops asking |
| **2. MasterRun, per project** | Your yes to use an outside tool: Chrome (web pictures), Canva AI, stock sites, a font download, a desktop app, an MCP connector | Claude says what the tool is for and asks, before the first use in a project | Answer in plain words ("Allow Chrome for pictures"). Claude records it. Without a recorded yes the scripts refuse |
| **3. Accounts** | Meta token and Google sign-in | During setup, and when a token expires | You create them once. Claude tells you if one stops working |

Gate approvals (section 4) are a fourth thing: they are your decisions about the *content*, not permissions.

---

## 4. The five gates (where Claude stops and waits)

| Gate | You approve | Example answer |
|---|---|---|
| 1. Shorts | the clips, their timings and hooks | "Approve S1 to S3" |
| 2. Style | the look | "Approve the master style" |
| 3. Videos | each finished video | "Approve S1 to S3" |
| 4. Distribution | every post's account, title, caption, hashtags | "Approve all 29" |
| 5. Publishing | the exact schedule, and that it may go live | "Publish all now" |

An approval belongs to one exact item. If anything about it changes (a timing, a caption, a time), that approval is void and Claude asks again for that item only.

Not formal gates, but Claude will also stop for: **the list of outside pictures** (so you can see what will appear on screen) and **low-confidence captions** (lines Claude could not hear clearly).

---

## 5. A normal session, step by step

Each step shows what you say, what Claude does, and what you will be asked.

**Step 1. Start.** Say: *"Run a first MasterRun on this video: [path]. It is a [case study / podcast]. Analyse, find shorts, style, caption, QA. Do not publish."* Claude creates a project, transcribes with Whisper large-v3, and classifies the video. For one hour of audio, allow 15 to 20 minutes.

**Step 2. Shorts (Gate 1).** Claude lists proposed shorts with timings, a one-line reason each, who speaks, and what must be fact-checked. You approve, change a time, or reject.

**Step 3. Style (Gate 2).** Claude names the style it will use. You approve it.

**Step 4. Pictures and graphics.** Claude lists what each short needs on screen. It asks: *may I use Chrome to find pictures?* You answer. Claude shows the picture list with sources. You approve it, or tell it what to swap.

**Step 5. Captions.** Claude writes Roman-script captions and shows the lines it is unsure about. You correct them, or say *"render as is"*.

**Step 6. Render and QA (Gate 3).** Claude renders, runs technical checks, and looks at the frames. It sends you the videos. You approve each, or say what to change.

**Step 7. Accounts (Gate 4).** Claude asks how to assign shorts to accounts (for example *"spread evenly"*), writes the title, caption and hashtags for each account, makes the end-card copies, and shows you everything.

**Step 8. Publish (Gate 5).** Claude proposes times. You say when and confirm it may go live. Claude posts **one Instagram and one YouTube test first**, then the rest, and sends every link.

**Step 9. Analytics.** Claude saves the links to `Analytics/Published-Posts/`. Two days later, ask for the report ([ANALYTICS_GUIDE.md](ANALYTICS_GUIDE.md)).

---

## 6. Publishing safely

- **Test first.** The first post on any new setup is one Instagram and one YouTube post. Claude checks the link works and is public before posting the rest.
- **Live mode is off by default.** Going live means setting `publishing.dry_run_default` to `false` in `Config/local.json`. Claude does it only when you say so.
- **Your Mac must stay on** while Instagram posts, and during any scheduled run. YouTube can be scheduled natively (the upload happens up to a day early as private).
- **YouTube limits.** Each upload costs quota. A new Google project allows about 6 uploads a day. If your quota is higher, set `publishing.youtube_daily_upload_cap` in `Config/local.json` to match.
- **Same short on several accounts.** By default MasterRun spaces the same short 24 hours apart across accounts. You can switch that off, knowing Instagram and YouTube may treat near-identical posts as low value.
- **If an upload fails,** Claude checks the account for a post before any retry, and never posts the same thing twice. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

---

## 7. Changing things after the fact

| You want | Say | What happens |
|---|---|---|
| Fix one caption | "Change S2 caption line 5 to ..." | Only S2 is re-rendered; its approvals are void |
| Move a short's start or end | "Start S1 at 38.0" | New clip, new render, Gate 1 and 3 again for S1 |
| Re-do one account's post | "Change the title for yt-scaleupbullet" | Only that post needs Gate 4 again |
| Stop a scheduled post | "Cancel the post for ig-x" | Cancelled. For a YouTube video already uploaded as scheduled, you delete it in YouTube Studio |
| Pick up after a break | "Continue project v2-isro" | Claude reads the project state and continues |

---

## 8. What MasterRun will never do

- Publish, schedule, or change a schedule without your yes for that exact item.
- Use Chrome, Canva, stock sites, fonts, apps or connectors without a recorded yes for the project.
- Show or store passwords and tokens in chat, logs or account files.
- Edit or delete your originals in `Inputs/` or `References/`.
- Put a number or name on screen that was not said in the clip or sourced.
- Use an AI image as proof of a real person, place or document.
- Claim "rendered", "published" or "scheduled" without checking the file or the platform.

---

## 9. Honest limits today

- **One style only** (the master style, measured from presenter case studies). Podcast support is thin: speaker detection is not built, and there is no podcast cut-away style. See the podcast branch in [FLOWCHARTS.md](FLOWCHARTS.md).
- **Telugu captions depend on a rough listen.** Claude writes Roman-script lines from a noisy Telugu transcription plus an English meaning. Always review the low-confidence lines before posting.
- **No music is bundled.** Add cleared tracks yourself (`Assets/Audio/Music/`), or the videos are voice only.
- **Instagram uploads can be flaky.** In the first live run, 2 of 12 accounts could not be posted.
- **Analytics are new.** The collector has not yet run against live accounts for a full cycle.
- **The master video should be raw footage.** If it already contains its own graphics, they can show through the "presenter" moments.

Full list of what went wrong in the first live run: [FIRST_RUN_REPORT_V2_ISRO.md](FIRST_RUN_REPORT_V2_ISRO.md).

---

## 10. Moving MasterRun to another computer

1. `git clone` the private repository, or copy the folder (without `Inputs/`, `Projects/`, `Logs/`).
2. **Copy privately** (they are not in git): `Publishing/Accounts/*.json`, `.env`, `Publishing/Credentials/youtube_client_secret.json`, `Config/local.json`.
3. Ask Claude: *"Run the MasterRun setup check."* Install what it lists.
4. Sign in to each YouTube channel again on the new Mac (each person connects their own accounts). Instagram uses the same token.
5. Do one test post before any real run.
