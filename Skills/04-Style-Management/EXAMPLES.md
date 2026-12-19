# Examples: Style Management

**Request:** "Make a calm premium style, no B-roll, a short hook line at the top."
1. `scaffold_style.py "Calm Premium"` → `Style-01-ScaleUp-Master`.
2. Config: `reframe: blur-fill`, captions 4 words, `case: none`, `broll.enabled: false`, `intro_outro.hook_text: true`, `hook_seconds: 2.5`, `restrictions: ["no zooms", "no B-roll"]`.
3. `validate_style.py` → ok. Preview via `render_batch.py <project> --styles Style-01-ScaleUp-Master --preview`; contact sheet shown.
4. User: "captions a little higher." `typography.y_pct: 68 → 62`, version 2, new preview, user approves → `mr.py approve <project> style Style-01-ScaleUp-Master`.

<!-- business:v2 -->
## Example recommendation output
```
Clip: financial_insight | tone: analytical | presenter
*  16.0  Style-01-ScaleUp-Master        suits financial_insight; fits the analytical tone; made for presenter content; 28s is inside its 20-50s range
*  13.0  Style-01-ScaleUp-Master  suits business_fact...
   12.0  Style-01-ScaleUp-Master  ...
Distinct variation set (marked *): Style-01-ScaleUp-Master, Style-01-ScaleUp-Master
```
