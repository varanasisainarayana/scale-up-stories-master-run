# Input schema: Content Distribution

| Input | Source |
|---|---|
| Approved renders | manifest `renders`, Gate 3 |
| Accounts | `Publishing/Accounts/<id>.json`: `account_id, platform, display_name, handle, niche, target_audience, preferred_styles, timezone, posting_windows, daily_limit, restrictions, caption_rules{language,tone,max_hashtags,always_hashtags,never_hashtags,cta}, auth{method,keychain,status}, platform_settings` |
| Mapping | `Publishing/Account-Style-Mapping/mapping.json`: `{"mapping": {"<Style-id>": ["<account_id>", …]}}` (many-to-many) |
| Transcript / analysis | for faithful copy |
| User notes | topic, links, mentions, campaign |
