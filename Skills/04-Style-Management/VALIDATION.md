# Validation: Style Management

- [ ] `validate_style.py Styles/<id>` prints `ok: true`.
- [ ] The id equals the folder name.
- [ ] `restrictions` is non-empty (every style names at least one thing to avoid).
- [ ] A preview was rendered with this exact config and shown (the preview's `style_sha256` in its `.meta.json` equals the config's current hash).
- [ ] Gate 2: `mr.py check-approval <project> style <id>` prints `yes` before skill 06 makes final renders.
- [ ] No licensed asset is in the folder without an `asset-log` entry.

<!-- business:v2 -->
## Business content (v2)
All of: `validate_style.py` passes for every style; `variation_report.py` exits 0; a test render of the new or changed style exists and its contact sheet was looked at; `fit.categories` use the taxonomy.
