---
name: mr-10-analytics-insights
description: "Collect Instagram and YouTube performance numbers for posts MasterRun published and produce honest reports and proposals by style, account, short, hook and time. Use after posts are live or when the user asks for performance."
---

# 10 Analytics & Insights

**Purpose:** learn what worked, with numbers the platforms reported and honest caveats about small samples.

**Use when:** posts are published and the user wants metrics, a daily/weekly/monthly report, or a recommendation.
**Needs:** `Publishing-History/history.jsonl` (published rows), connected accounts. **Makes:** `Analytics/<Platform>/snapshots.jsonl`, `Analytics/Reports/<name>.md`.
**Depends on:** skill 09's history; YouTube Data and Analytics APIs; Instagram insights. **Approval:** none to read; recommendations are proposals and never change a style or schedule without the user's approval.
**Errors:** a metric a platform rejects is skipped and noted; no data yet → say so, never estimate.

**Honest status:** the report builder and collector are tested (5 tests, fake network, synthetic data); the live API calls are **not** run against real accounts yet.
