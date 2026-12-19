# Tools: Style Management

| Tool | Used for |
|---|---|
| `Scripts/scaffold_style.py` | new style folder from the template |
| `Scripts/validate_style.py` | schema and range checks |
| `render_batch.py --preview` (skill 06) | preview render |
| `contact_sheet.py` (skill 07) | preview sheet |
| `mr.py asset-log` | licences for fonts, music, effects |

<!-- business:v2 -->
## Business content tools (v2)
| Tool | Use |
|---|---|
| `Scripts/validate_style.py` | Complete, safe and renderable? Exit 0 only when yes. |
| `Scripts/variation_report.py` | Matrix of differing structural dimensions per pair; exit 1 when two styles are too similar. |
| `Scripts/recommend_style.py` | Ranks styles for a clip, explains why, and proposes a distinct variation set. |
| `Scripts/style_dims.py` | The 19 structural dimensions (shared module). |
