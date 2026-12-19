# Examples: Content Distribution

**Setup:** 2 shorts, 4 styles, mapping gives 5 accounts per style.
`distribution.py plan P` → `{"unique_renders": 8, "publishing_tasks": 40, "accounts": [20 ids]}`. (The user's example: 2 × 4 = 8 renders, 2 × 4 × 5 = 40 tasks.)

**YouTube metadata:** title "How a bakery grew sales 40% by replying in 5 minutes" (52 chars); description: two lines of what the video says, "Follow for more case studies", `#shorts #smallbusiness`.
**Instagram caption:** first line "Reply faster, sell more." then the 3 steps in 3 short lines, CTA, 6 hashtags (account allows 8).

**Change:** the user moves Style-02 from `ig-main` to `ig-second`. Edit `mapping.json`, run `plan` again: old `…@ig-main` tasks for that style disappear from the plan, new `…@ig-second` tasks appear with empty metadata; only those need new copy and approval.
