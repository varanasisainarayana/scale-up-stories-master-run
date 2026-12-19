# Rules: Style Management

1. One style per folder; the folder name is the style id and must equal `style-config.json` `id`.
2. A style holds no project content (no names, numbers or case-study text).
3. Every value is explicit; no field is left implied. Use `restrictions` for what must never appear.
4. Fonts, music and effects must be licensed for commercial use and logged with their source.
5. Do not copy a reference's artwork, logos or music into a style.
6. Show a preview before approval. Approval applies to the exact config hash; any edit voids it.
7. New styles must not require changes to scripts or skills. If one needs a capability the renderer lacks, say so and list it as a limitation, do not fake it.

<!-- business:v2 -->
## Business content (v2)
- No logos or watermarks in any style (decision 2026-12-19); account identity comes from profile pictures.
- Captions stay out of the platform UI zone (bottom 310 px, top 210 px at 1080x1920); `validate_style.py` enforces it.
- A style that cannot be told apart from another in at least 5 structural dimensions is not added.
- Each style states what it must never do (`restrictions`); the validator requires at least one.
- Fonts must be installed; check with `fc-list` before using a new one.
