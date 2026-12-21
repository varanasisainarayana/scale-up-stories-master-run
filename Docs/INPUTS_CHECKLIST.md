# What you need to run MasterRun on a podcast or a case study

Two lists: what must exist **once**, and what to prepare **for each video**. Anything marked *ask Claude* is something you can hand over in chat.

---

## A. Once per computer and account

| # | Item | Why | How to check |
|---|---|---|---|
| 1 | Apple Silicon Mac, macOS 15+, tens of GB free disk | the Whisper model alone is about 3 GB, and 4K masters and renders are large | ask Claude: "Run the setup check" |
| 2 | Claude Code or the Claude desktop app, with the MasterRun folder open | where you work | Claude can read `CLAUDE.md` |
| 3 | Claude in Chrome (or the built-in browser) | pictures and fact checks, only when you allow it | ask: "Is Chrome connected?" |
| 4 | Instagram: Meta access token in `.env`, `instagram_basic` and `instagram_content_publish` | Reels | ask: "Which credentials are found?" (shows found or missing, never the value) |
| 5 | YouTube: Google OAuth Desktop client file + one sign-in per channel; YouTube Data API v3 enabled | Shorts | same question |
| 6 | One account file per account: handle, niche, audience, time zone, daily limit, tone, hashtags, `style` | metadata and rules per account | ask: "List my accounts and their styles" |
| 7 | Music you may use commercially, in `Assets/Audio/Music/` with a licence entry | the master style has a music bed | without it, videos are voice only |
| 8 | Whisper model and `.venv` | transcription | the setup check shows "Whisper large-v3 (MLX) ready" |

---

## B. For every video

### Always required

| Item | Notes |
|---|---|
| **The master video** | Best: raw footage with no on-screen graphics. Put it in `Inputs/Master-Videos/` (or give a path). MasterRun never edits the original. |
| **What it is** | "Case study (one presenter)" or "podcast (two or more speakers)". Say so; do not make Claude guess. |
| **Language of speech** | Telugu, English or mixed. Captions are made in Roman-script Tinglish. |
| **How many shorts, and how long** | Default is 3 shorts, 20 to 60 seconds. |
| **Which accounts** | "Use all 29", "only YouTube", or a list. |
| **Whether Claude may publish** | "Do not publish yet" or "publish after I approve". |

### Strongly recommended

| Item | Why |
|---|---|
| **The script**, if one exists | Names, numbers and spellings come out right. If it differs from the video, the video wins and Claude tells you. |
| **Exact spelling** of every person, company and product | Whisper garbles proper names (it wrote "HIL" for HAL and "Israel" for ISRO in the ISRO test). |
| **Numbers that are certain** and a source for each | A figure only goes on screen if it was said in the clip or sourced. |
| **Anything that must not be published** | Sponsors, legal claims, private details. |
| **Hashtags that go on every post** | For example `#satishdecodes #scaleupstories`. Claude adds them to each account's standing rules. |

### Needed only if you want them

| Item | When |
|---|---|
| **Permission to use Chrome for pictures** | Case studies about real companies, people, places. Without it, you supply the pictures. |
| **Pictures or logos you own** | Put in `Assets/Images/`. Used first. |
| **A reference video** | If you want a new look from an example. |
| **Canva AI mood images** | Off by default; mood only, never proof of something real. |

---

## C. Case study versus podcast

| | Case study (one presenter) | Podcast (two or more speakers) |
|---|---|---|
| Works today | Yes, this is what the master style was built from. First live run: ISRO. | **Limited, untested.** |
| Shorts are | a mini-story, a lesson, a number with its cause | a question and its answer that makes sense cold |
| Extra things Claude needs | the story structure (hook, problem, strategy, result, lesson) | **who is who**, and when each person speaks (speaker detection is not built) |
| Framing | alternating punch-in on one face | someone has to decide who is on screen, per stretch |
| Style | Style-01-ScaleUp-Master | **none yet.** The earlier podcast styles were removed. Use the master style with care, or ask Claude to derive a podcast style from a reference first. |
| Risks | master footage with its own graphics showing through | cutting a guest's qualification away (meaning changes) |

**If your video is a podcast:** tell Claude first: *"This is a podcast with [names]. Before anything else, tell me what you can and cannot do with it."*

---

## D. A brief you can paste

```
Video: /path/to/video.mp4
Type: case study (one presenter) / podcast with [names]
Language: Telugu-English
Script: none / path
Spellings and facts to respect: ...
Shorts: 3, 30 to 45 seconds
Accounts: all
Hashtags on every post: #satishdecodes #scaleupstories
Outside tools allowed: Chrome for pictures (yes / no)
Do not publish until I say so.
```

A fillable version is in `Templates/project-brief.md`.
