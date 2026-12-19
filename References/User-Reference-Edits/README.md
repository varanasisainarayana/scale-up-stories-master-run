# Your own reference edits (analysed 2026-12-19)

Five vertical (2160x3840) edits you made for ScaleUpStories, read as *style references* by `Skills/03-Reference-Analysis/Scripts/ref_scan.py` (cuts, loudness, resolution, contact sheets) plus a frame-by-frame reading by the agent. They are your own work, so the look is learned directly; nothing here copies footage, music or logos. The video files and extracted frames are **not** stored in MasterRun.

| File | Kind | Length | Cuts / min* | Loudness |
|---|---|---|---|---|
| `01-amazon-ergo.md` | presenter case study (tech business) | 60.5 s | 32 | -14.3 LUFS |
| `02-araku-coffee-podcast.md` | podcast highlight | 52.3 s | 28 | -12.8 LUFS |
| `03-dabbawala-reel.md` | podcast highlight | 36.4 s | 41 | -15.6 LUFS |
| `04-marsh-ipl-vs-psl.md` | presenter case study (sport business) | 91.6 s | 20 | -14.3 LUFS |
| `05-marvel-vs-sony.md` | presenter case study (media business) | 86.1 s | 89 (many are animated transitions, not separate shots) | -14.3 LUFS |

*scene-change detector at 0.3 sensitivity: transitions, zooms and graphics animations count too.

`SYNTHESIS.md` turns the five into one house look, says how it maps to the style library, and lists what is **not** known (music, sound effects, exact fonts) because it cannot be measured from the pictures.

## What the tools could and could not tell
- Measured: resolution (all 2160x3840; two at 60 fps), duration, cuts, integrated loudness.
- Read from frames: layout, captions, chips, stamps, cards, B-roll kinds, grade, end cards.
- **Not determinable:** whether there is music or sound effects and at what level; transition types between frames; the exact typefaces.
- **Transcription limit found while doing this:** the local speech model (Whisper small) cannot decode Telugu: in automatic mode it produced looping noise on all five. Forced English mode gives a rough *English rendering* of the meaning (it misheard the Ergo size as 626 GB where your card says 210 GB, and "Ergo" as "Ego"). So MasterRun now flags this in `transcript.json`, and treats such text as understanding/timing only: never as caption text and never as a source for numbers.
