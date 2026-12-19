# Input schema: Content Analysis

| Input | Required | Where | Notes |
|---|---|---|---|
| `master_video` | yes | any path, usually `Inputs/Master-Videos/` | `.mp4 .mov .m4v .mkv`; must contain audio |
| `script` | no | `Inputs/Scripts/` | `.txt`, `.md`; the user may have changed it after filming |
| `transcript` | no | `Inputs/Scripts/` | If the user supplies one it is used instead of Whisper, but spot-checked against the audio |
| `case_study` | no | `Inputs/Case-Studies/` | background facts; text or PDF converted to text |
| `instructions` | no | `Inputs/User-Instructions/` | free text: audience, tone, number and length of shorts |
| `--lang` | no | command line | `auto` (default), `en`, `te` |

Settings read: `Config/settings.json` → `transcription.model_path`, `shorts.*`.
