# Validation: Content Distribution

- [ ] `distribution.py validate` exits 0.
- [ ] `publishing_tasks` equals the number of (approved render, mapped account) pairs; `unique_renders` equals the number of approved renders used.
- [ ] Each task has complete metadata for its platform; none is a copy of another on the same account.
- [ ] Every task's render is approved now (`check-approval … video`).
- [ ] The user saw the counts and the full assignment table before approving; `check-approval … distribution <task>` prints `yes` for each approved task.

<!-- business:v2 -->
## Business content (v2)
`distribution.py validate` returns ok; each task has hook-first text; Gate 4 table shows renders vs tasks and the variation basis per clip.
