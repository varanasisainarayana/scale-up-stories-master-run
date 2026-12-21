# Analytics guide

How MasterRun finds out how your posts performed, where the data lives, and what to ask Claude.

Status: **the collector has not yet run against live accounts for a full cycle.** Treat the first runs as a test and expect small fixes.

---

## 1. Where the data lives

| What | Where |
|---|---|
| **Which posts exist** (links, post IDs) | `Analytics/Published-Posts/<project>.csv` and `.json` (saved after publishing). The same facts are also in `Publishing/Publishing-History/history.jsonl`, which is what the collector reads. |
| **Numbers over time** | `Analytics/YouTube/snapshots.jsonl` and `Analytics/Instagram/snapshots.jsonl` (created by the first collection; one dated line per post per collection; old lines are never overwritten) |
| **Reports** | `Analytics/Reports/<name>.md` |
| **Posts that failed** | not in analytics; they are `failed` or `needs_check` in `Publishing/Schedules/` |

The registry in `Analytics/Published-Posts/` records, for each post: short, hook, style, clip length, platform, account, handle, title or first line, hashtags, publish time, post ID, link.

---

## 2. How the numbers are collected

For each published post, MasterRun uses that account's own login and asks the platform's official API.

| Platform | Always | With "deep" collection |
|---|---|---|
| **YouTube** | views, likes, comments | watch minutes, average view duration, subscribers gained, shares (YouTube Analytics API; **2 to 3 days behind**) |
| **Instagram** | views, reach, likes, comments, shares, saves, total interactions | the same metrics; Meta changes metric names between versions, so a rejected metric is skipped and noted |

A number a platform does not return is left out. MasterRun never estimates it.

---

## 3. How to get the latest analytics (by prompting)

1. **Baseline (right after posting):** "Take a baseline snapshot of every published post for v2-isro."
2. **After 48 hours:** "Collect the latest numbers for v2-isro and build the report."
3. **After 3 to 7 days:** "Collect the deep YouTube analytics for v2-isro and update the report."
4. **Weekly:** "Build this week's analytics report for all projects."

Claude runs the collector and the report builder, then reads the result **critically** before showing you:

- **Sample size.** Fewer than 3 posts in a group is low confidence.
- **Freshness.** A post under 48 hours old is incomplete.
- **Fairness.** A "winning" style may only have had the best account or the best time.

What Claude runs for you (you do not type these):
```
python3 Skills/10-Analytics-Insights/Scripts/fetch_analytics.py --project <id> [--deep]
python3 Skills/10-Analytics-Insights/Scripts/report.py --project <id> --since <date> --name <report-name>
```

---

## 4. What the report tells you

By style, by account, by short, and by posting hour. The best and weakest posts with their hooks. Proposals (hooks to repeat, lengths, times, styles to try). Proposals are **never applied automatically**; you decide.

## 5. What it cannot tell you yet

For the ISRO run (one style, 27 posts, all published within the same hour):

| Question | Answerable? |
|---|---|
| Which **short** (S1, S2 or S3) did best? | Yes, 9 to 10 posts each |
| Which **account** did better on the same short? | Yes, but accounts differ in size |
| Which **style** wins? | **No.** Only one style was used |
| Best **time of day**? | **No.** Everything went out at about the same time |
| Which **hook** works? | Only 3 hooks, so only a first hint |

To learn more, vary one thing on purpose in the next project (a second style, different posting hours).

## 6. When something looks wrong

| You see | Meaning | Ask Claude |
|---|---|---|
| All zeros | The post is minutes old, or the platform has not reported yet | "Wait 48 hours and collect again" |
| "no analytics rows yet" | YouTube Analytics lag | try again in 2 to 3 days |
| "Instagram rejected metric X" | Meta renamed or removed it | "Update the Instagram metric list in Config" |
| A post is missing | It was never published (failed or cancelled), or its record is not in the history | "Compare the registry with the platform" |
| Login error | A token expired | "Which account's login failed? Tell me how to reconnect it" |

## 7. Good habits

- Save the links to the registry **right after publishing**, while the facts are fresh.
- Collect on a fixed rhythm (48 hours, 7 days, then weekly).
- Keep the registry and the snapshots; they are the only history of what you tried.
