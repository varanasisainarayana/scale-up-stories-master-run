# Examples: Video Editing

**Request:** "Edit the two approved shorts in my three styles."
`render_batch.py P-… --styles Style-01-ScaleUp-Master Style-01-ScaleUp-Master Style-01-ScaleUp-Master` → 6 unique renders:
```
rendered   S1-Style-01-ScaleUp-Master3f2a9c1d
rendered   S1-Style-01-ScaleUp-Master-8b71e0aa
rendered   S1-Style-01-ScaleUp-Master0c44d2f9
... (S2 ×3)
```
Run again: all six print `skip`. The user changes Style-02's grade → only the two Style-02 renders get new ids and are re-rendered; the other four are skipped and keep their approvals.

**Verified sample on this Mac:** a 19.3 s sample short in Style-01 rendered at 1080x1920, 30 fps, -14.1 LUFS, QA passed.

<!-- business:v2 -->
## Example: one clip, three looks
The same 38 s clip rendered as 03 Data-Driven (graphic on top, speaker below, green numbers, ticks), 01 Cinematic Documentary (slow push, serif fade captions, archival photos, build music) and 09 Fast Business Shorts (1.8 s punch-ins, giant uppercase captions, number cards, whoosh). Different hooks, pacing, visuals, sound: three posts for three different accounts, not three copies.
