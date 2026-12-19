"""Structural dimensions of a style, shared by variation_report.py and recommend_style.py. Colour and font are deliberately NOT dimensions."""

def lum(h):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4)); return (0.299 * r + 0.587 * g + 0.114 * b) / 255

def dims(c):
    e, t, cp, b, a, v = c["editing"], c["typography"], c["captions"], c["broll"], c["audio"], c["visuals"]
    sfx = a.get("sfx", {}); g = v.get("grade", {})
    return {
        "pace": ("fast" if (e.get("cut_every_seconds") or 99) <= 2.6 else "medium" if (e.get("cut_every_seconds") or 99) <= 4 else "slow"),
        "camera": e.get("zoom_mode", "none"),
        "pause handling": "tight" if 0 < e.get("tighten_pauses", 0) <= 0.5 else "light" if e.get("tighten_pauses", 0) else "kept",
        "caption size": "xl" if t["caption_size"] >= 80 else "l" if t["caption_size"] >= 62 else "m",
        "caption case": t.get("case", "none"),
        "caption grouping": "1-2 words" if cp["words_per_group"] <= 2 else "3-4 words" if cp["words_per_group"] <= 4 else "5+ words",
        "caption motion": cp.get("animation", "none"),
        "caption box": bool(t.get("box", {}).get("on")),
        "b-roll layout": b.get("layout", "full-screen") if b.get("enabled") else "none",
        "b-roll amount": "heavy" if b.get("max_cover_pct", 0) >= 55 else "medium" if b.get("max_cover_pct", 0) >= 30 else "light",
        "music": a.get("music", "none"),
        "arc": a.get("music_arc", "flat"),
        "sound effects": ("dense" if sfx.get("on") and sfx.get("min_gap_seconds", 1) <= 1.2 else "sparse" if sfx.get("on") else "off"),
        "grade": ("desaturated" if g.get("saturation", 1) <= 0.92 else "vivid" if g.get("saturation", 1) >= 1.1 else "natural") + ("+grain" if v.get("grain", 0) >= 3 else ""),
        "graphics theme": "light" if lum(c["graphics"]["bg"]) > 0.5 else "dark",
        "key-figure stamp": bool(b.get("stamp", {}).get("on")),
        "hook text overlay": bool(c["intro_outro"].get("hook_text", True)),
        "end card": "yes" if c["intro_outro"].get("cta_seconds") else "no",
        "hook weight": "loud" if t.get("hook_scale", 1) >= 1.25 else "quiet" if t.get("hook_scale", 1) <= 1.0 else "normal",
    }

MIN_DIMS = 5


def differing(a: dict, b: dict) -> int:
    return sum(a[k] != b[k] for k in a)
