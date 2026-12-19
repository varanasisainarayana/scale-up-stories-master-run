# Examples: Content Distribution

**Setup:** 2 shorts, 4 styles, mapping gives 5 accounts per style.
`distribution.py plan P` → `{"unique_renders": 8, "publishing_tasks": 40, "accounts": [20 ids]}`. (The user's example: 2 × 4 = 8 renders, 2 × 4 × 5 = 40 tasks.)

**YouTube metadata:** title "How a bakery grew sales 40% by replying in 5 minutes" (52 chars); description: two lines of what the video says, "Follow for more case studies", `#shorts #smallbusiness`.
**Instagram caption:** first line "Reply faster, sell more." then the 3 steps in 3 short lines, CTA, 6 hashtags (account allows 8).

**Change:** the user wants `ig-scaleup-bites` to get S3 instead: `distribution.py assign P --set ig-scaleup-bites=S3`, then `render_batch.py P --assigned` (renders S3 only if it is not rendered yet) and `plan` again: the old task for that account disappears, the new one is added.
