---
name: mr-02-shorts-extraction
description: "Pick engaging standalone short videos from an analysed master video, give each timestamps, hook and reason, validate them, and cut the approved ones. Use after content analysis when the user wants shorts."
---

# 02 Shorts Extraction

**Purpose:** choose the best standalone shorts from the master, show them with timestamps, transcript, context, hook and reason, get approval (Gate 1), then cut them.

**Use when:** the user asks for shorts, clips or reels from a master video that skill 01 has analysed.
**Needs:** `Analysis/transcript.json`, `pauses.json`, `analysis.json`; the user's count, duration and audience (defaults in `Config/settings.json`).
**Makes:** `Extracted-Shorts/shorts.json`, then `Extracted-Shorts/<id>.mp4` for approved shorts.
**Depends on:** skill 01, `ffmpeg`. **Approval:** Gate 1 (shorts). **Errors:** a short that fails validation is fixed or dropped, never shown as valid; fewer good moments than requested → say so, do not pad.

Files: see `INSTRUCTIONS.md` first, then `RULES.md` and `VALIDATION.md`.
