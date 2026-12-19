#!/usr/bin/env python3
"""Validate a style folder or style-config.json. Exits 0 only when it is complete, safe for the platforms, and usable by the renderer.

  validate_style.py <Styles/<id>|style-config.json>

Required sections: format, typography, captions, editing, broll, audio, visuals, graphics, branding, intro_outro, fit, restrictions.
Checks: value ranges; hex colours; id equals the folder name; STYLE.md, RULES.md and EDITING_PROMPT.md exist; captions and the hook sit
inside the Reels/Shorts safe zone (bottom 310 px, top 210 px at 1080x1920); music and sound-effect names are ones MasterRun has; layouts and
zoom modes are known; `fit` uses the shared taxonomy (References/Business-Playbook/taxonomy.json); at least one restriction is written.
"""
import json, os, re, sys
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
p = Path(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__)
folder = p if p.is_dir() else p.parent
cfgp = folder / "style-config.json" if p.is_dir() else p
errs = []
try: c = json.load(open(cfgp))
except Exception as e: sys.exit(f"{cfgp}: {e}")
try: tax = json.load(open(ROOT / "References/Business-Playbook/taxonomy.json"))
except Exception: tax = {"categories": {}, "tones": [], "speaker_modes": ["presenter", "podcast"], "sfx_kinds": [], "music_categories": []}
for sec in ("format", "typography", "captions", "editing", "broll", "audio", "visuals", "graphics", "branding", "intro_outro", "fit", "restrictions"):
    if sec not in c: errs.append(f"missing section '{sec}'")
hexre = re.compile(r"^#[0-9a-fA-F]{6}$")
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items(): walk(v, f"{path}.{k}")
    elif isinstance(o, str) and o.startswith("#") and len(o) in (4, 7, 9) and not hexre.match(o): errs.append(f"{path}: '{o}' is not a #RRGGBB colour")
walk(c)
f = c.get("format", {})
H = f.get("height", 1920)
if f.get("aspect") not in ("9:16", "4:5", "1:1", "16:9"): errs.append("format.aspect must be 9:16, 4:5, 1:1 or 16:9")
if not (240 <= f.get("width", 0) <= 4320 and 240 <= H <= 7680): errs.append("format.width/height out of range")
if f.get("fps") not in (24, 25, 30, 50, 60): errs.append("format.fps must be 24, 25, 30, 50 or 60")
if f.get("reframe", "crop-center") not in ("crop-center", "blur-fill"): errs.append("format.reframe must be crop-center or blur-fill")
t = c.get("typography", {})
if not 20 <= t.get("caption_size", 0) <= 200: errs.append("typography.caption_size must be 20 to 200")
if not 0 <= t.get("y_pct", -1) <= 100: errs.append("typography.y_pct is % from the top of the frame, 0 to 100")
else:
    bottom_gap = H * (1 - t["y_pct"] / 100)
    if bottom_gap < 310 * H / 1920: errs.append(f"typography.y_pct {t['y_pct']} puts captions {int(bottom_gap)}px from the bottom, inside the platform UI zone (need >= {int(310 * H / 1920)}px: y_pct <= {int(100 * (1 - 310 / 1920))})")
    if t["y_pct"] < 45: errs.append("typography.y_pct below 45 puts captions over the speaker's face; use 55 or more")
if t.get("case", "none") not in ("upper", "lower", "title", "none"): errs.append("typography.case must be upper, lower, title or none")
if t.get("box", {}).get("on") and not 0 < t["box"].get("alpha", 0.5) <= 1: errs.append("typography.box.alpha must be above 0 and at most 1")
ed = c.get("editing", {})
if ed.get("zoom_mode", "none") not in ("alternate", "push", "none"): errs.append("editing.zoom_mode must be alternate, push or none")
if not 0 <= ed.get("zoom_pct", 0) <= 25: errs.append("editing.zoom_pct must be 0 to 25")
if ed.get("zoom_mode") in ("alternate", "push") and ed.get("zoom_pct", 0) > 0 and ed.get("zoom_mode") == "alternate" and not ed.get("cut_every_seconds"): errs.append("editing.cut_every_seconds is required for zoom_mode alternate")
if not 0 <= ed.get("tighten_pauses", 0) <= 3: errs.append("editing.tighten_pauses must be 0 (off) to 3 seconds")
if ed.get("tighten_pauses", 0) and not 0.05 <= ed.get("tighten_to", 0.2) < ed["tighten_pauses"]: errs.append("editing.tighten_to must be at least 0.05 and shorter than tighten_pauses")
a = c.get("audio", {})
if not -24 <= a.get("lufs", 0) <= -9: errs.append("audio.lufs must be between -24 and -9")
if not -40 <= a.get("music_db", -99) <= 0: errs.append("audio.music_db must be between -40 and 0")
if not 0 <= a.get("duck_db", 0) <= 20: errs.append("audio.duck_db must be 0 to 20")
if a.get("music", "none") not in tax["music_categories"] + ["optional"]: errs.append(f"audio.music '{a.get('music')}' must be one of {tax['music_categories']}")
if a.get("music_arc", "flat") not in ("flat", "build", "swell_end"): errs.append("audio.music_arc must be flat, build or swell_end")
sx = a.get("sfx", {})
if isinstance(sx, dict) and sx.get("on"):
    for k in ("broll_in", "graphic_in"):
        if sx.get(k) and sx[k] not in tax["sfx_kinds"]: errs.append(f"audio.sfx.{k} '{sx[k]}' is not a known effect {tax['sfx_kinds']}")
    if not -30 <= sx.get("gain_db", -14) <= -6: errs.append("audio.sfx.gain_db must be between -30 and -6 (effects stay under the voice)")
    if sx.get("gain_db", -14) > -10 and False: pass
b = c.get("broll", {})
if b.get("layout", "full-screen") not in ("full-screen", "split", "card"): errs.append("broll.layout must be full-screen, split or card")
if b.get("enabled") and not 0 < b.get("max_cover_pct", 0) <= 100: errs.append("broll.max_cover_pct must be 1 to 100 when B-roll is on")
if b.get("layout") == "split" and not 30 <= b.get("split_pct", 50) <= 70: errs.append("broll.split_pct must be 30 to 70")
io = c.get("intro_outro", {})
if io.get("hook_y_pct", 11) * H / 100 < 210 * H / 1920: errs.append("intro_outro.hook_y_pct puts the hook inside the top UI zone (need >= 11)")
if io.get("cta_seconds", 0) and not io.get("cta_text"): errs.append("intro_outro.cta_seconds is set but cta_text is empty")
g = c.get("graphics", {})
for k in ("bg", "fg", "accent", "panel"):
    if k not in g: errs.append(f"graphics.{k} is required (the theme graphics are drawn with)")
ft = c.get("fit", {})
for cat in ft.get("categories", []):
    if cat not in tax["categories"]: errs.append(f"fit.categories: '{cat}' is not in the taxonomy")
if not ft.get("categories"): errs.append("fit.categories must name at least one content category")
for tn in ft.get("tones", []):
    if tn not in tax["tones"]: errs.append(f"fit.tones: '{tn}' is not in the taxonomy")
for sm in ft.get("speaker_modes", []):
    if sm not in tax["speaker_modes"]: errs.append(f"fit.speaker_modes: '{sm}' must be presenter or podcast")
d = ft.get("duration", [])
if not (len(d) == 2 and 10 <= d[0] < d[1] <= 180): errs.append("fit.duration must be [min, max] seconds, 10 to 180")
if not ft.get("summary"): errs.append("fit.summary is required (one sentence the user sees when choosing)")
if not c.get("restrictions"): errs.append("restrictions: write at least one thing this style must never do")
if c.get("branding", {}).get("logo") or c.get("branding", {}).get("watermark"): errs.append("branding: videos carry no logo or watermark (decision 2026-12-19); leave null")
if p.is_dir() or cfgp.parent.name.startswith("Style-"):
    if c.get("id") != folder.name: errs.append(f"id '{c.get('id')}' must equal the folder name '{folder.name}'")
    for fn in ("STYLE.md", "RULES.md", "EDITING_PROMPT.md"):
        if not (folder / fn).is_file(): errs.append(f"missing {fn}")
print(json.dumps({"ok": not errs, "style": c.get("id"), "errors": errs}, indent=2)); sys.exit(1 if errs else 0)
