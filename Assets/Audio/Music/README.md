# Music library

MasterRun ships **no music** (licences must be yours). This folder is where tracks go, in one sub-folder per category:
`cinematic documentary corporate inspirational podcast suspense upbeat`, each with its own README (what to look for, what to avoid, a prompt for AI generation).

## Where to get tracks (check each licence yourself; terms change)
| Source | Typical licence | Notes |
|---|---|---|
| Pixabay Music | Pixabay Content Licence (free commercial use, no attribution required) | Good first stop; read the licence on each track; do not use if Content ID claims appear |
| YouTube Audio Library | Mostly free for YouTube; some need attribution; some *not* usable on other platforms | Check the track's licence column before using on Instagram |
| Free Music Archive | Mixed Creative Commons | Only CC0 and CC BY are usable here; **CC BY-NC (non-commercial) and CC BY-ND are rejected** |
| Freesound / ccMixter | CC0 / CC BY | CC BY needs a credit line in the caption/description |
| Paid libraries (Artlist, Epidemic Sound, Musicbed, ...) | Subscription licences | Check whether the licence covers *every* account and platform you post to and survives if you cancel |
| AI music tools | Tool-specific | You need the tool's commercial terms; label in the log; see each category README |

Instagram's own music library is for in-app use and licensed differently: not usable for rendered files.

## The catalog (`catalog.json`)
Every track you want MasterRun to choose from needs an entry; `select_music.py` only uses catalogued tracks.
```json
{"tracks": [{
  "file": "corporate/clean-start.mp3", "title": "Clean Start", "artist": "Example",
  "category": "corporate", "bpm": 100, "duration": 142.0, "moods": ["calm", "modern"],
  "instrumental": true, "loopable": false,
  "source": "pixabay", "source_url": "https://...", "licence": "Pixabay Content Licence", "licence_url": "https://...",
  "commercial_ok": true, "attribution": "", "added": "2026-12-19", "notes": ""
}]}
```
`file` is relative to this folder. `attribution` is the exact credit line if the licence requires one (the agent adds it to the caption and the publishing log).

## How a track is chosen (`Skills/05-Asset-Generation/Scripts/select_music.py`)
1. Category = the style's `audio.music` (or the user's override).
2. Only tracks with `commercial_ok`, `instrumental`, an allowed licence, and `duration` at least the clip length (or `loopable`).
3. Prefer a tempo near the style's pace and a mood that matches the content tone; avoid the track used in the last N renders for the same account (variety), using the usage log.
4. Present the top 3 with the reason; the user may choose; the pick is logged per render in the asset log.

`assets/Audio/Music/_test/` holds a synthetic test bed for testing the mix only; it is not catalogued and never selected.
