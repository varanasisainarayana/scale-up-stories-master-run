# Tools: Asset Generation

| Tool | Used for | Status |
|---|---|---|
| `Scripts/number_card.py` | exact number cards with FFmpeg | tested |
| `Scripts/stock_search.py` | Pexels / Pixabay search and download | written from the APIs' docs; **not run live**, needs free keys |
| `Integrations/Tools/remotion/` | richer graphics (chart, ring, versus, logo card, mock page) | optional; needs `npm install` |
| Chrome (Claude in Chrome or the built-in browser) | research, brand kits, stock sites | needs the user's grant |
| `ffmpeg` | crop, scale, trim, frame grabs | installed |
| Blender, image or video generators | advanced scenes | optional; ask before using; may be absent |
| `mr.py asset-log` | licence log | tested |

<!-- business:v2 -->
## Business content tools (v2)
| Tool | Use |
|---|---|
| `Integrations/Tools/remotion/render_graphic.py` | 11 business graphics with data-integrity refusals. |
| `Scripts/select_music.py` | Catalogue-only, licence-checked music selection with variety per account. |
| `Scripts/make_sfx.py` | Generates the 9 original CC0 effects (and a test music bed for mix tests only). |
| `Skills/01-Content-Analysis/Scripts/plan_beats.py` | Which visual each sentence may need and which data is missing. |
| `Assets/Presets/` | typography, caption presets, podcast layouts, graphic prop examples. |

- `Scripts/fetch_web_asset.py` (`image`, `shot`): saves one web picture or a phone-sized page screenshot for a beat, verifies it, logs the source. Gated on `mr.py permission check <project> chrome-web`. Tested: refuses without permission (unit test); live downloads not yet run.
- `Scripts/stock_search.py` now needs `--project` and the `stock-api` permission.
