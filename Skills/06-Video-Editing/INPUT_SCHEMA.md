# Input schema: Video Editing

| Input | Source |
|---|---|
| Project id, shorts (approved) | manifest; Gate 1 |
| Styles (approved) | `Styles/<id>/style-config.json`; Gate 2 |
| Transcript | `Analysis/transcript.json` |
| Plan | `Work/<short>-<style>-plan.json`: `{hook:{text,seconds}, keywords:[…], broll:[{start,end,file,stamp}]}` |
| Captions override | `--captions cues.json`: `[{start,end,text}]` relative to the clip |
| Music | `--music <file>` (licensed, logged) |
| Flags | `--styles`, `--shorts`, `--force`, `--preview` |
