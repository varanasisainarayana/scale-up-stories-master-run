# Troubleshooting (written from the first live run, ISRO, 2026-12-21)

You can paste any symptom to Claude and say "fix this". The right-hand column says what Claude does, and what only you can do.

## Publishing

| Symptom | Cause | What Claude does / what you do |
|---|---|---|
| Instagram: `Request processing failed` (HTTP 400) on **every** Instagram upload | A bug in the upload helper rewrote HTTP header names (`file_size` became `File_size`). **Fixed** in `Skills/09-Scheduling-Publishing/Scripts/adapters.py`. | Nothing, if you have the fixed version. If you copied an older folder, update it. |
| Instagram: the same error on **some** accounts, some of the time | Instagram's upload server is intermittently slow or refuses a request (about 33 s then 400). Cause not found. Two accounts failed every attempt in the first run. | Claude checks the account has no post, tests with a tiny file, retries a few times with a pause, then stops. **You** decide whether to leave the account out or try later. |
| Status `needs_check` | An upload may have started and nothing confirmed it. MasterRun never retries these on its own, so a post cannot be doubled. | Claude looks at the account through the platform's API. If there is no post, it releases the claim, reschedules, and you re-approve that one post. If there is one, it records it. |
| `blocked: approval missing or changed` | Something changed after you approved it | Claude shows the item and asks again |
| `missed` | The post was more than 6 hours overdue (Mac off or asleep) | Reschedule or cancel; **you** decide |
| YouTube: videos upload but are private | Google keeps API projects private until they pass an audit | **You** apply for the audit; Claude checks visibility after the first upload. In the first run, uploads were public. |
| YouTube: quota exceeded after ~6 uploads in a day | Default Google quota allows about 6 uploads a day | Raise the quota with Google, then set `publishing.youtube_daily_upload_cap` in `Config/local.json`. Or spread the posts over several days. |
| Instagram token or Google login rejected | Token expired or revoked | **You** create a new token or sign in again; Claude tells you which account |

## Making the videos

| Symptom | Cause | What Claude does |
|---|---|---|
| `does not end on a real pause` when proposing shorts | The master has a music bed, so the default silence level misses real gaps (91 pauses found against 238 to 396 with a looser setting) | Claude measures pauses again at a looser level, from the extracted audio, then validates |
| A caption is rebuilt from the English because the Telugu looks cut off | The Telugu listening step stops after 96 tokens, which cuts long phrases mid-letter (7 of 54 phrases in the ISRO run). **Open.** | Claude marks those lines low confidence and shows them to you. You correct them. |
| A stamp or picture appears **before** the word is spoken | The plan was timed from the English meaning, not the Telugu order. No automatic check yet. **Open.** | Claude looks at every second of each render and re-times. Ask for it: "check every second against the captions". |
| A graphic you did not add shows during a "presenter" stretch | The master video already contains its own graphics (the ISRO master had a "MOVE 04" title card) | Claude covers it with a picture, or you supply raw footage |
| A render has no music | The style has a music bed but the catalogue is empty. QA still passes. **Open.** | Tell Claude to add a cleared track, or accept voice-only |
| A red stamp word is hard to read on a bright picture | Default darkening is too light for bright images | Claude raises the darkening for that beat. Ask: "check legibility on bright pictures". |
| A card title overlaps its subtitle | Long card titles wrap in the card template. **Open.** | Claude shortens the title |
| The render is slow | 4K HEVC source, 3 shorts took 8 to 21 minutes each in the first run | Let it run; Claude works in the background |

## Pictures and licences

| Symptom | Cause | What Claude does |
|---|---|---|
| Wikimedia answers 429 "too many requests" | Pulling many full-size originals quickly | Claude switches to standard thumbnail sizes and spaces the requests |
| A web page capture says "Access Denied" | The site blocks the headless browser (the government press site did) | Claude captures it with Claude in Chrome, which is ordinary browsing |
| No free picture exists for a film or product | Only tiny posters are free | Claude drops the beat, uses a card, or asks you to supply one |
| A picture needs credit | Creative Commons attribution | Claude puts the credit line in the caption or description. Note: share-alike licences may also apply to the adapted picture. Ask Claude to avoid them if that worries you. |

## Approvals and bookkeeping

| Symptom | Cause | Fix |
|---|---|---|
| "style is not recorded under styles" when approving | The style must be registered in the project before it can be approved | Claude registers it, then approves. (Documented now.) |
| The project lists old renders as `rendered` | Superseded renders are never marked. **Open.** | Only renders with an approval can publish. Ask Claude "which renders are current?" |
| Approval says "changed since approved" | You or Claude edited the item | Approve again |

## Safety

| Situation | Rule |
|---|---|
| Claude must debug a platform with raw API calls | Never print a response that can contain a token. In the first run a paging link containing an Instagram token was printed once, by mistake. If you think it was shared, **regenerate the token**. |
| Claude wants to test a live account | It uses small, unpublished test uploads only, and tells you. The first run created a few dozen unpublished Instagram upload containers; they never become posts and expire. |
| A post is wrong after it is live | You delete it on the platform yourself. MasterRun does not delete posts. |

## Still stuck

Say: "Explain what went wrong in plain words, what you verified, and what you need from me." For setup problems see [SETUP_GUIDE.md](../SETUP_GUIDE.md).
