# Output schema: Content Distribution

`Approvals/distribution-plan.json` and manifest `distribution.<render_id>@<account_id>`:
```json
{"render_id": "S1-Style-01-…", "account_id": "yt-main", "platform": "youtube",
 "metadata": {"title": "...", "description": "...", "tags": ["..."], "visibility": "public"}}
```
Instagram metadata: `{"caption": "...", "share_to_feed": true, "cover_at": 1.5}`.
Counts line: `{"unique_renders": 8, "publishing_tasks": 40, "accounts": ["…"]}`. Approvals of kind `distribution`, one per task.
