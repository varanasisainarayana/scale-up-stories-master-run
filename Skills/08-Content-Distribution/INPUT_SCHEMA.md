# Input schema: Content Distribution

| Input | Source |
|---|---|
| Approved renders | manifest `renders`, Gate 3 |
| Accounts | `Publishing/Accounts/<id>.json`: `account_id, platform, display_name, handle, niche, target_audience, preferred_styles, timezone, posting_windows, daily_limit, restrictions, caption_rules{language,tone,max_hashtags,always_hashtags,never_hashtags,cta}, auth{method,keychain,status}, platform_settings` |
| Account style | `style` in each account file: the ONE style that account posts in (`account_styles.py`) |
| Assignments | `Projects/<id>/Approvals/assignments.json`: `{"<account_id>": "<short id>"}`, one short per account (`distribution.py assign`) |
| (old) Mapping | removed 2026-12-19}` (many-to-many) |
| Transcript / analysis | for faithful copy |
| User notes | topic, links, mentions, campaign |
