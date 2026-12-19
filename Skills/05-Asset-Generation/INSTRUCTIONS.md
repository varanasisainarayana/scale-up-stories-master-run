# Instructions: Asset Generation

1. **Start from the beats.** Read `Work/<short>-<style>-plan.json` (or draft beats: for each stretch of speech, the words, the idea, the candidate visual kind). Apply the style's `broll.rules` and `max_cover_pct`, `first_seconds_clear`, `last_seconds_clear`.
2. **Choose the kind per beat**
   - A figure said aloud → **number card**: `python3 Skills/05-Asset-Generation/Scripts/number_card.py --value "40%" --title "Sales growth" --source "Source: …" --out Assets/Generated-Assets/<name>.mp4`. A source line is required (or `--allow-no-source` only for a number the speaker states on camera). If the Remotion project is installed, richer cards (chart, ring, versus) can be rendered from it; otherwise this fallback is used.
   - A company named → **logo card**: use the user's supplied logo from `Assets/Images/`; otherwise fetch the company's own press-kit logo with Chrome (note URL; official brand pages state their usage terms) and ask the user to confirm use. Do not have AI draw a real company's logo.
   - A scene described → **stock footage**: `stock_search.py "<query>" --source pexels --kind video --dry-run` to list; then without `--dry-run` to download the chosen result into `Assets/Stock-Footage` (logs licence). No key → say how to add one (`mr.py secret set pexels:api-key`). Or search in Chrome and download only with the user's yes.
   - The user's own graphic (Photoshop file, image) → copy into `Assets/Images/`, never alter the original; make a vertical version with `ffmpeg` if needed.
   - AI-generated clip → only if `Config` `assets.ai_clips` is on and the user stated a cost cap; say the estimated cost first. Default is off.
3. **Check fit.** Open a frame of each candidate (`ffmpeg -ss 1 -i f -frames:v 1 f.png`) and look. Reject anything that does not match the words, has visible watermarks or text in another language, shows a recognisable private person, or is lower than the style's resolution.
4. **Log.** `mr.py asset-log <project> --name <file> --source <url> --licence "<terms>" --path <file>` for every external asset.
5. **Write the plan.** Update `Work/<short>-<style>-plan.json` `broll` entries `{start, end, file, stamp}` with times relative to the short, then hand to skill 06.
6. **Music:** from `Styles/<id>/Music/` or `Assets/Audio/` with a logged licence, or the user's file; never from a streaming service or a reference video.

<!-- business:v2 -->
## Business content (v2)
Assets are chosen by *meaning*: for each beat, write what the viewer must see to believe the claim, and what would be misleading to show.
1. **Beats.** `python3 Skills/01-Content-Analysis/Scripts/plan_beats.py <transcript> --start S --end E --style Styles/<id>/style-config.json` lists candidate treatments, the data each needs, what the speaker said, what is missing. Keep a beat only if the sentence's meaning calls for it **and** its data are stated or sourced. Table: `References/Business-Playbook/04-visual-treatments.md`.
2. **Label every asset** `evidence` (it shows the real thing), `contextual` (real but generic stock/atmosphere) or `illustrative` (AI or metaphor). Evidence is required wherever a named company, person, product, place, document or event is claimed; illustrative never stands in for evidence.
3. **Graphics** (numbers, charts, comparisons, timelines, shares, flows, lesson cards, founder cards, route maps, logo cards, redrawn pages): `Integrations/Tools/remotion/render_graphic.py <Template> --props props.json --style Styles/<id>/style-config.json --out Work/<name>.mp4` (examples in `Assets/Presets/graphics/`, all marked EXAMPLE). The tool refuses unsourced figures, one-value charts, negative bars, shares above 100%, photos without a credit.
4. **B-roll** by category (`Assets/B-Rolls/<category>/README.md`: when to use, search phrases, what to avoid, AI allowed or not). Stock via `stock_search.py` (needs the user's API key in Keychain; unverified until used once). Look at three candidates before choosing; slow, steady, on-locale, no third-party brand marks, 9:16 or cropped safely.
5. **AI-generated visuals or music** are allowed only where stock does not exist, only for atmosphere, abstract or metaphor, and only with the user's approval of each asset: prompt written in the plan, tool and cost stated, result inspected for artefacts and fake text/logos, labelled `illustrative`, logged with tool, prompt, date and terms, and platform AI-disclosure applied. Never AI for real people, companies, products, historical events, documents or data. A generation tool (for example a Canva or image-model connector) is **unverified until used once**.
6. **Music**: `select_music.py --category <style's audio.music> --seconds <clip length> --account <id>` chooses only catalogued, commercially cleared, instrumental tracks (NC/ND rejected); with none available the video renders without music and the user is told what to add. **SFX**: 9 original CC0 sounds from `make_sfx.py` in `Assets/Audio/SFX/`.
7. **Log everything** with `mr.py asset-log <project> --name ... --source URL --licence ... [--path ...]`; add the label and any attribution text the licence requires.

<!-- master-style:v1 -->
## B-roll for the house style (from 2026-12-19)
The house style (`Styles/Style-01-ScaleUp-Master`) shows the real thing for about 60% of the runtime. Order of work per project:
1. **Ask first.** `mr.py permission check <project> chrome-web` (web pictures) and `canva-ai` (AI mood images). If not granted, ask the owner in chat, say what for, and record their answer with `mr.py permission grant <project> <tool> --note "<their words>"`. Without web permission, give the owner the beat list and ask them to supply the pictures.
2. **Beat list** from the editing prompt (section 2): per beat, what must be shown, search words, chip text.
3. **Find** each picture with Claude in Chrome (official sites, press pages, news photos, film and trailer frames, product pages, logo files; prefer large files and transparent PNG logos). Never sign in anywhere, never use the owner's accounts, never click through paywalls.
4. **Save and log** with `Scripts/fetch_web_asset.py image <image URL> --page <page URL> --project <id> --beat b07 --what "<what it shows>"` or, for proof on a website, `fetch_web_asset.py shot <page URL> ...` (headless Chrome with a throwaway profile). Both refuse without the permission, check the file is a real image of usable size, and log the source.
5. **AI mood images** (Canva, only with `canva-ai` permission): moods only (city at night, servers, money, light), prompt logged with the asset, labelled illustrative in the B-roll list.
6. **Show the owner the B-roll list** (beat, picture, source) and get it approved before rendering.
