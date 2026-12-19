# Instructions: Quality Assurance

1. **Technical checks.** `python3 Skills/07-Quality-Assurance/Scripts/qa_check.py <render.mp4> --style Styles/<id>/style-config.json --expect-seconds <n>` (render_batch already runs it). It checks: opens with video and audio; size and fps match the style; yuv420p; duration; loudness near target; true peak; no clipping; no silence; no long black frames; no frozen picture.
2. **Visual review.** `python3 Skills/07-Quality-Assurance/Scripts/contact_sheet.py <render.mp4> Projects/<id>/Approvals/<render_id>.jpg --frames 12` and open the sheet. Check: hook visible, text inside the frame and readable, no overlapping text, B-roll fits the words, numbers match the transcript or their source, captions spelled as spoken, nothing in the style's `restrictions`. Say what you could not judge (audio quality by ear, taste).
3. **Present Gate 3.** One short table per render: id, style, duration, QA result, path, sheet path, issues. Ask: approve, change, or reject, per render or all.
4. **Record.** `mr.py approve <project> video <render_id>… [--note "…"]` or `--all`; `mr.py reject <project> video <render_id> --reason "…"`. For a change request, record the reason, send it to skill 06 (re-render that item), and ask again for it only.
5. **Gate bookkeeping for other gates.** Whenever the user answers any gate (shorts, style, distribution, publishing), record it the same way and confirm what was recorded.
6. **Staleness.** Before any later step (distribution, scheduling, publishing) run `mr.py check-approval` for the items it uses. A `no: changed since it was approved` means the item needs approval again; tell the user which and why.
7. **State.** When every render of the project is approved: `Awaiting video approval` → `Ready for distribution`.

<!-- business:v2 -->
## Business content (v2)
After `qa_check.py` passes technical checks, the agent does the editorial QA that tools cannot:
1. **Fact check**: list every number, name, date and claim shown on screen or in the hook; match each to `facts[]` or its cited source; any mismatch blocks the video.
2. **Graphic integrity**: axes from zero; unit and period visible; no cropped or reordered data; the source line is legible for at least 1.5 s.
3. **Asset labels**: evidence/contextual/illustrative present in the asset log; AI assets approved; disclosure noted for the platform.
4. **Hook truth**: does the video deliver what the hook promised within the clip?
5. **Safe zone and legibility**: `.meta.json` has no warnings; look at the contact sheet for faces under captions; check Roman-script Telugu-English spelling consistency and keyword highlights.
6. **Audio**: voice clear at -22 dB music; effects not louder than the voice; no clipping; loudness -14 LUFS.
7. **Authenticity (podcast)**: guest qualifications intact; no meaning-changing cuts; speaker framing follows speaker turns.
8. **Distinctness**: where several versions of one clip exist, `variation_report` and the contact sheets show them as genuinely different.
Report each as pass/fail with evidence; do not summarise failures away. Gate 3 is the user's.
