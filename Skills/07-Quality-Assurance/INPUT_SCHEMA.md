# Input schema: Quality Assurance

| Input | Source |
|---|---|
| Renders | manifest `renders` (status `rendered`) |
| Style configs | `Styles/<id>/style-config.json` (targets for size, fps, loudness) |
| Quality limits | `Config/settings.json` `quality.*` (black/freeze seconds, LUFS tolerance, attempts) |
| User decision | chat: approve / change / reject, per item or all, with a note or reason |
| Kinds | `shorts`, `style`, `video`, `distribution`, `publishing` |
