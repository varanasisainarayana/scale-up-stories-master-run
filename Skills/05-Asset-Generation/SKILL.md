---
name: mr-05-asset-generation
description: "Collect or create licensed B-roll, stock footage, images, number cards, logo cards, music and sound for an edit, with source and licence logged. Use when a style or edit plan needs creative assets."
---

# 05 Asset Generation

**Purpose:** get every picture, clip, card and sound an edit needs, legally, and record where each came from.

**Use when:** an edit plan has B-roll beats, a style needs music or graphics, or the user supplies their own graphics (for example Photoshop work or stock images) to be organised.
**Needs:** the B-roll beats from the edit plan (what is said, what is shown), the style's `broll.rules`, the user's own assets in `Assets/`.
**Makes:** files in `Assets/Stock-Footage`, `B-Rolls`, `Images`, `Audio`, `Generated-Assets`; `Projects/<id>/Analysis/assets.json` (licence log).
**Depends on:** Chrome (research), `Scripts/stock_search.py` (Pexels/Pixabay, needs a free key, **not verified live**), `Scripts/number_card.py`, the Remotion project (`Integrations/Tools/remotion`, if installed), `ffmpeg`.
**Approval:** a download needs the user's yes (file, source, size) unless it comes through a stock API the user already connected. Paid or AI generation needs a stated cost and a yes. **Errors:** nothing suitable found → say so and suggest alternatives; never fill a beat with an unrelated clip.
