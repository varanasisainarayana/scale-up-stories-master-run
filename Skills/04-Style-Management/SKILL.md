---
name: mr-04-style-management
description: "Create, edit, validate and apply reusable video styles stored in Styles/<id>/ (style-config.json, STYLE.md, RULES.md, EDITING_PROMPT.md), and get style approval. Use when a style is created from a reference or description, changed, or chosen for shorts."
---

# 04 Style Management

**Purpose:** keep every look as data. A style is a folder; adding one never changes the workflow.

**Use when:** the user describes a look, a reference analysis exists, a style needs a change, or styles must be chosen for a project (Gate 2).
**Needs:** a description and/or `References/…-analysis.json`; for choosing: the list of styles and the approved shorts.
**Makes:** `Styles/<Style-NN-Name>/` with `STYLE.md`, `RULES.md`, `EDITING_PROMPT.md`, `style-config.json`, and empty `References/ Fonts/ Music/ Effects/ Templates/`.
**Depends on:** `Templates/style-template/`, skill 03 (optional). **Approval:** Gate 2 per style per project. **Errors:** invalid config → `validate_style.py` lists the problem; unknown font → fall back and say so.
