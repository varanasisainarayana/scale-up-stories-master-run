# Examples: Quality Assurance

**Gate 3 message:** "Six videos are ready. All passed the technical checks (1080x1920, 30 fps, -14 LUFS). I looked at the sheets: S1 in Fast Explainer has the hook clipped at the left edge; I fixed it and re-rendered. I can't judge sound or taste. Files and sheets: …. Approve all, or tell me which to change?"
User: "Approve all except S2 cinematic: captions too low."
→ `mr.py approve P video <5 ids>`; `mr.py reject P video <id> --reason "captions too low"`; skill 06 changes `y_pct` and re-renders that one; asked again for that one only.

**Staleness:** the user edits S1's end time after approval. `check-approval P shorts S1` → `no: changed since it was approved`; every render of S1 is stale; the agent says so and re-opens Gate 1 for S1.
