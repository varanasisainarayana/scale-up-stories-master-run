# Output schema: Analytics & Insights

- `Analytics/YouTube/snapshots.jsonl`, `Analytics/Instagram/snapshots.jsonl`: `{at, task_id, account_id, platform, post_id, metrics:{views, likes, comments, shares, saved, reach, watch_minutes, avg_view_seconds, subscribers_gained, …}}` (only metrics the platform returned).
- `Analytics/Reports/<name>.md`: sections Overview, By style, By account, By short, By posting hour, Best and worst posts, Proposals; each table with Posts, Avg views, Avg likes, Like rate, Confidence.
