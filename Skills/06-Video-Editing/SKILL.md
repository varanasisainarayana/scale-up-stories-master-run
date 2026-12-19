---
name: mr-06-video-editing
description: "Render approved shorts in approved styles with FFmpeg (reframe, captions, B-roll, punch-ins, audio clean-up, loudness) into uniquely identified videos with metadata, skipping work already done. Use after shorts and styles are approved."
---

# 06 Video Editing

**Purpose:** turn each approved short × approved style into one finished, identified video, once.

**Use when:** Gate 1 (shorts) and Gate 2 (style) are approved and videos must be made or changed.
**Needs:** approved shorts, approved styles, `Analysis/transcript.json`, optional `Work/<short>-<style>-plan.json`, optional music.
**Makes:** `Extracted-Shorts/<id>.mp4`, `Styled-Videos/<render_id>.mp4` and `.meta.json`, manifest `renders` records.
**Depends on:** `ffmpeg` (with libass, loudnorm), skills 02, 04, 05; QA by skill 07.
**Approval:** none to render; the result goes to Gate 3. **Errors:** a failed render is recorded `render_failed` with the error; partial files are not used; the agent reports and fixes the cause (missing asset, bad style value).
