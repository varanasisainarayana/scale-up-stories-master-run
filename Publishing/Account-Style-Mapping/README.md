# Which style each account posts in

Each distribution account has exactly **one style**, stored as `style` in its own file `Publishing/Accounts/<id>.json`.
Several accounts can share a style (for example 3 accounts on style A, 5 on style B). Today there is one style, so every account uses
`Style-01-ScaleUp-Master`.

```
python3 Skills/08-Content-Distribution/Scripts/account_styles.py list
python3 Skills/08-Content-Distribution/Scripts/account_styles.py set Style-02-Something ig-scaleup-bites yt-scaleupsnap
python3 Skills/08-Content-Distribution/Scripts/account_styles.py set Style-01-ScaleUp-Master --all --platform instagram
```

## How one case study is distributed
1. The shorts are cut and approved (Gate 1).
2. `distribution.py assign <project>` gives **each account ONE short** from that case study. Shorts are spread evenly; on one platform,
   accounts get different shorts before any short repeats. Change any choice with `--set ACCOUNT=SHORT`; limit to some accounts with `--accounts`.
3. `render_batch.py <project> --assigned` renders only the (short, style) pairs the accounts need: with one style and 4 shorts that is 4 renders,
   however many accounts there are.
4. `distribution.py plan` makes one post per account; `finalize` adds each account's "Follow @handle" end card.

An account never gets several shorts or several styles from one case study. When the same short goes to two accounts on the same platform,
`Config/settings.json` `distribution.same_video_same_platform` decides: `warn` (default; the schedule spaces them at least 24 h apart), `allow`, or `refuse`.
