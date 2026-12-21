# Instructions: Content Distribution

1. **Check readiness.** `mr.py doctor` shows accounts; every account file in `Publishing/Accounts/` needs a `style` (`account_styles.py list`). If there are no accounts, tell the user to copy the templates in `Publishing/Accounts/templates/` and fill them (no secrets in those files), or offer to write them from the user's answers.
2. **Plan.** `python3 Skills/08-Content-Distribution/Scripts/distribution.py plan <project>`: one task per approved render × account mapped to that render's style, id `<render_id>@<account_id>`; prints `unique_renders` and `publishing_tasks`. Example: 2 shorts × 4 styles = 8 renders; each style mapped to 5 accounts → 40 tasks.
3. **Write metadata per task** into `manifest.distribution.<task>.metadata` (`mr.py record <project> distribution <task_id> --json '{"metadata": {...}}'`):
   - YouTube Shorts: `title` (≤ 100 chars, plain, specific, no clickbait the video does not deliver), `description` (what the video says, one CTA, hashtags), `tags`, `visibility` (account default), `cover` note.
   - Instagram Reels: `caption` (≤ 2,200 chars, hook first line, CTA, hashtags within the account's maximum), `cover` frame time, `share_to_feed`.
   Use the account's tone, language, niche, audience, always/never hashtags, restrictions, and the video's transcript. Different accounts get different wording, not the same text with swapped hashtags.
4. **Validate.** `distribution.py validate <project>` (limits, hashtag counts, banned hashtags, duplicate-looking text on one account). Fix every problem.
5. **Present Gate 4.** A table: account, platform, style, video, title or first line, hashtags. Lead with the counts (renders vs tasks). Ask: approve all, approve some, change an assignment, or edit copy.
6. **Record.** `mr.py approve <project> distribution <task_id>…` (`--all` for all). Any later edit to a task's account or metadata voids that task's approval.
7. **State.** After approval of every task: `Ready for distribution` → `Awaiting publishing approval` is set by skill 09 when a schedule is proposed.

<!-- business:v2 -->
## Business content (v2): distribution that stays original
The main channel carries the full stories; distribution accounts carry short-form repurposes that give a taste and point back honestly ("Full story on ScaleUpStories"). No logos on videos: account identity is the profile picture.
- **Variations.** One clip becomes *different* videos, not copies: at least 4 of hook line and placement, pacing and cut rhythm, caption design, visual treatment, grade, audio design, ending. `distribution.py validate` now **refuses**: more than one version of a clip on one account (unless the tasks say `allow_series`), the same video on two accounts of one platform, and two versions of a clip whose styles differ in fewer than 6 structural dimensions. `schedule.py build` keeps the same clip at least 24 h apart across accounts.
- **Account styles.** Each account posts in ONE style (`account_styles.py`); several accounts may share one. Each case study gives each account ONE short (`distribution.py assign`). Different accounts get different wording, hooks and hashtags.
- **Reels**: first line is the hook, one line of value, one CTA, 3-5 relevant hashtags, cover chosen from the cover frame at `plan.cover_at` and checked inside the profile-grid crop (centre 3:4); safe zones as in `References/Business-Playbook/08-platforms.md`. **Shorts**: title under 70 characters where possible, specific and honest, 1-3 hashtags incl. #Shorts only if useful; description says what the video covers and where the full story is.
- **Language**: Roman-script Telugu-English in the account's tone; no clickbait the video does not deliver; no misleading hooks; no copied captions across accounts; rotate CTAs.
- **Policy notes**: Instagram's originality ranking judges accounts over about a month and demotes near-duplicate posts; YouTube's reused-content rule is channel-level monetisation policy; label AI-generated visuals where the platform requires. Policies change: re-check before launch.


<!-- one-short-per-account:v1 -->
## One short per account (owner's rule, 2026-12-19)
A case study posts ONE short to each account, in that account's own style. Order: shorts approved (Gate 1) -> `distribution.py assign <project>` (show the owner the table: which short goes to which account; apply their changes with `--set`) -> `render_batch.py <project> --assigned` (only the needed short x style pairs) -> Gate 3 -> `distribution.py plan` (one task per account) -> metadata -> `validate` -> `finalize` (end card per handle) -> Gate 4.
Never plan several shorts or several styles for one account from one case study. The old style-to-accounts mapping file is gone; styles live on the accounts.

## Added after the first live run (2026-12-21)
- Hashtags that must be on every post are added to each account's `caption_rules.always_hashtags`; count them within `max_hashtags`.
- Run `finalize` before Gate 4 when possible; it did not void any approval when run after.
- Picture credits for Creative Commons or open-government licences go in the caption or description. Re-read every title and caption against the clip's transcript: claim only what the clip says.
