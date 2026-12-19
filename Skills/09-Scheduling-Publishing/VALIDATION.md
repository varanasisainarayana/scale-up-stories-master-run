# Validation: Scheduling & Publishing

Run `python3 -m unittest Skills/09-Scheduling-Publishing/Scripts/test_publish.py` (all 11 pass: dry run changes nothing, approvals block, one publish only, native YouTube scheduling, failure after start → `needs_check`, auth failure retried then failed, caption or video change after approval blocks, daily limit, missed after sleep, Instagram flow).
Per real run:
- [ ] The user approved the schedule (`check-approval <project> publishing <task>` prints `yes`).
- [ ] A first live post was a test, and the user confirmed it on the platform.
- [ ] Each `published` task has a post id and a URL that the user (or the platform page) confirms.
- [ ] No task is `published` twice (`mr.py ledger`).
- [ ] The history row matches the schedule.
- [ ] You told the user what happens if the Mac sleeps, and that the live adapters were untested until the first confirmed post.
