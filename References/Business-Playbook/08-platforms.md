# Platforms: Instagram Reels and YouTube Shorts

## Format
1080x1920, 30 fps, H.264, AAC, -14 LUFS. Length 20-45 s target (hard range 15-60 s unless the user says otherwise); one clear point. Cover and thumbnail candidates are produced at 1080x1920 with a frame that already shows the hook.

## Safe zones (conservative; verify with a test post)
No official numbers were found. Third-party guides give: central area about 900-996 wide x 1400 tall; bottom 280-310 px blocked (caption, audio, buttons); right 90-100 px blocked (like/comment/share); top ~210 px blocked (status, camera/search). MasterRun's rule: **all text and every face inside x 90..990 and y 210..1610** (1080x1920), and **captions' bottom edge at or above y = 1600 minus the account's expected caption length** (default: caption block bottom <= 1610, lane between y 1120 and 1610). `validate_style.py` enforces this for caption placement; `qa_check.py` does not read pixels, so check graphics on the contact sheet.

## Titles, descriptions, hashtags
- **YouTube Shorts:** title <= 100 chars (first ~60 visible), specific, no clickbait the clip does not pay off; description = one-sentence summary, link/CTA to the main channel only if the account allows it, 3-5 hashtags (`#shorts` optional); no keyword stuffing.
- **Instagram Reels:** caption hook in the first line (125 chars show before "more"); value line(s); CTA; up to the account's max hashtags (default 5-8, relevant, not repeated across every post); no engagement-bait ("comment 'YES'") unless the user wants it.
- Language per account; Tenglish text in Latin script as spoken. Different wording per account and per variation.

## Policies that affect this system (read the official pages; wording changes)
- **Instagram originality (expanded April 2026; press coverage):** originality is assessed across an account's output (about a month); accounts that mostly post unoriginal content may be left out of recommendations to non-followers; watermarks, speed changes or credited re-uploads do not make content original. Your clips are your own source material, but **several accounts posting the same clip near-identically** looks like reposting. Hence: genuinely distinct variations per account, different hooks/metadata, no copy-paste cadence. Official: creators.instagram.com/original-content-guidelines.
- **YouTube reused content (monetisation):** channels are judged as a whole; content must be clearly transformed/added to (commentary, edits, analysis). Clips with new structure, graphics and hooks are better than raw cuts; repeated near-identical uploads put the whole channel at risk. Official: support.google.com/youtube/answer/1311392.
- **AI-generated content labels:** YouTube asks creators to disclose realistic altered or synthetic content; Instagram applies/asks for AI labels. MasterRun marks any AI asset and asks the user to apply the disclosure at upload; the adapters do not set it automatically (not verified).
- **Music/SFX licences:** only licensed or CC0/own-made audio; Content ID claims on stray music are a risk.
- **Rate and spam limits:** respect each account's daily limit (default 2-3 posts a day per account); do not post identical times across accounts.

## Cover images
`render_short.py` writes `<video>.cover.jpg` from the plan's `cover_at` (default 1.0 s, hook visible). Instagram cover upload and YouTube Shorts thumbnails are not wired in the adapters; the cover is supplied for manual use. Not verified live.

## Per-account branding
Videos carry **no logos or watermarks** (profile pictures carry identity; user decision 2026-12-19). Account-level difference comes from style choice, hook wording, captions language/tone and posting pattern.
