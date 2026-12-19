# Input schema: Asset Generation

| Input | Source |
|---|---|
| Beats / edit plan | `Projects/<id>/Work/<short>-<style>-plan.json` (written by the agent) |
| Style rules | `Styles/<id>/style-config.json` `broll` |
| User assets | `Assets/Images`, `Assets/B-Rolls`, `Assets/Audio`, `Assets/Fonts` |
| API keys | Keychain: `pexels:api-key`, `pixabay:api-key` |
| Budget | `Config` `assets.ai_clips`, `assets.ai_spend_cap_usd_per_short` |

Plan entry: `{"start": 4.0, "end": 6.5, "file": "Assets/Generated-Assets/growth.mp4", "stamp": "40% / in 3 months"}` (times in seconds relative to the short).
