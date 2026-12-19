# Example: feeding several accounts with one house style

MasterRun has one style, `Style-01-ScaleUp-Master`. Posting the same video to two Instagram accounts would be duplicate content,
so `distribution.py validate` refuses it: **each short goes to one account per platform.** To fill more accounts, cut more shorts
from each case study (a 3-4 minute case study usually gives 3-5 self-contained shorts).

Each account's copy gets its own end card ("Follow @<that account's handle>") from `distribution.py finalize`.

```json
{"mapping": {"Style-01-ScaleUp-Master": ["ig-scaleup-bites", "ig-60secscaleup", "ig-satishkumar-insights", "yt-main"]}}
```
Then, per project, choose which short goes to which account in the distribution plan (one Instagram account per short; the same short may also go to one YouTube channel). Space the same short at least 24 hours apart across platforms (`schedule.py build --stagger-hours 24`).
