#!/usr/bin/env python3
"""Render one styled short from a cut clip, a style-config.json and an optional edit plan, with FFmpeg only.

  render_short.py --clip Extracted-Shorts/S1.mp4 --style Styles/<id>/style-config.json --out Styled-Videos/S1-<id>.mp4
                  [--captions cues.json] [--plan plan.json] [--transcript transcript.json --offset 12.4] [--pauses pauses.json]
                  [--music file] [--sfx-dir Assets/Audio/SFX]

Order of work: (1) optionally tighten long pauses (style editing.tighten_pauses); (2) reframe to the style's aspect: crop-centre with
a zoom mode (alternate | push | none) and optional speaker-framing keyframes, or blur-fill; (3) colour grade, tints, grain, vignette,
letterbox; (4) B-roll / graphics in three layouts (full-screen, split, card); (5) captions, stamped words, hook and end-card text through one
ASS file; (6) voice clean-up, music with ducking, an arc and fades, sound effects; (7) two-pass loudness; (8) mux and a cover frame.
It writes <out>.meta.json and <out>.cover.jpg and never touches the input clip.

Times in plan.json and cues are relative to the ORIGINAL clip; if pauses are tightened, every time is remapped automatically.
plan.json: {"hook": {"text": "...", "seconds": 2.0},
            "keywords": ["FREE", "40%"],
            "broll": [{"start": 4.0, "end": 6.5, "file": "x.mp4", "stamp": "RENT / free GPUs", "layout": "full|split|card", "kind": "graphic|footage", "sfx": "impact_low"}],
            "framing": [{"start": 0, "end": 6.2, "x_pct": 30, "zoom_pct": 4}],
            "sfx": [{"at": 12.0, "kind": "impact_low", "gain_db": -12}],
            "music_drop": [{"start": 20.0, "end": 24.0}],
            "cover_at": 1.0}
House-style fields (the ScaleUp master style): hook "LINE ONE / LINE TWO" as a centred two-line title when intro_outro.hook_mode is "title";
broll[].chip (source label top-left), broll[].stamp (string "A / B" or {big, pill, pill_color}), broll[].tag (white lower-third label with an accent
underline), broll[].logo (a logo image put on a white rounded plate, pos top|center), broll[].fit (cover | blur: a landscape picture over its own
blurred copy), broll[].dim (0-1 darkening so white text reads; the style's broll.dim_under_text is the default when a stamp is on the beat);
stills get a slow push-in (broll.still_push_pct); plan.logos (logo plates over the presenter), plan.pills, plan.mono.
--end-handle @name appends the style's end card ("Follow @name") with Skills/06-Video-Editing/Scripts/end_card.py.
"""
from __future__ import annotations

import argparse, hashlib, json, math, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
SAFE_BOTTOM_PX = 310       # at 1920 px tall: the Reels/Shorts UI covers about the bottom 280-310 px
SAFE_TOP_PX = 210


# ------------------------------------------------------------------ helpers
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"ffmpeg step failed:\n{' '.join(map(str, cmd))[:300]}\n{r.stderr[-900:]}")
    return r


def probe(path: str) -> dict:
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path])
    j = json.loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    n, d = (v["r_frame_rate"].split("/") + ["1"])[:2]
    return {"w": int(v["width"]), "h": int(v["height"]), "duration": float(j["format"]["duration"]), "has_audio": a is not None,
            "fps": float(n) / float(d or 1)}


def ass_color(hex_: str, alpha: int = 0) -> str:
    h = hex_.lstrip("#")
    return f"&H{alpha:02X}{h[4:6]}{h[2:4]}{h[0:2]}".upper().replace("&H", "&H")


def ass_time(t: float) -> str:
    t = max(0.0, t)
    cs = int(round((t - int(t)) * 100))
    if cs == 100:
        t, cs = t + 1, 0
    return f"{int(t) // 3600}:{(int(t) // 60) % 60:02d}:{int(t) % 60:02d}.{cs:02d}"


def sha_file(p: str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


# ------------------------------------------------------------------ pause tightening
def tighten_segments(duration: float, pauses: list[dict], threshold: float, keep: float) -> list[tuple[float, float, float]]:
    """Segments to keep as (src_start, src_end, out_start). Every pause longer than `threshold` is shortened to `keep`
    seconds by removing the middle of it (so a little silence stays on both sides of the cut)."""
    half = keep / 2
    segs, cur = [], 0.0
    for p in sorted(pauses, key=lambda x: x["start"]):
        s, e = max(0.0, p["start"]), min(duration, p["end"])
        if e - s > threshold and s > cur and e < duration:
            segs.append((cur, s + half)); cur = e - half
    segs.append((cur, duration))
    out, pos = [], 0.0
    for a, b in segs:
        if b - a < 0.05:
            continue
        out.append((round(a, 3), round(b, 3), round(pos, 3))); pos += b - a
    return out


def make_remap(segs: list[tuple[float, float, float]] | None):
    if not segs:
        return lambda t: t
    def tm(t: float) -> float:
        for s, e, o in segs:
            if t <= e:
                return o + max(0.0, t - s)
        s, e, o = segs[-1]
        return o + (e - s)
    return tm


def apply_tighten(clip: str, segs: list[tuple[float, float, float]], has_audio: bool, out: Path) -> None:
    parts, cc = [], []
    for i, (a, b, _o) in enumerate(segs):
        parts.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}]")
        d = max(0.0, b - a)
        if has_audio:
            parts.append(f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={max(0.0, d - 0.015):.3f}:d=0.015[a{i}]")
            cc.append(f"[v{i}][a{i}]")
        else:
            cc.append(f"[v{i}]")
    n = len(segs)
    parts.append("".join(cc) + f"concat=n={n}:v=1:a={1 if has_audio else 0}" + ("[vo][ao]" if has_audio else "[vo]"))
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", clip, "-filter_complex", ";".join(parts), "-map", "[vo]"] + (["-map", "[ao]", "-c:a", "aac", "-b:a", "192k"] if has_audio else ["-an"]) + \
          ["-c:v", "libx264", "-crf", "14", "-preset", "fast", str(out)]
    run(cmd)


# ------------------------------------------------------------------ captions
def group_words(s: float, e: float, text: str, words_per_group: int) -> list[dict]:
    """One phrase [s, e] split into small word groups; the time is shared among the groups by their letter counts."""
    words = text.split()
    groups = [words[i:i + words_per_group] for i in range(0, len(words), words_per_group)] or [[]]
    weights = [max(1, sum(len(w) for w in g)) for g in groups]
    cues, t = [], s
    for g, wt in zip(groups, weights):
        d = (e - s) * wt / sum(weights)
        if g:
            cues.append({"start": round(t, 3), "end": round(t + d, 3), "text": " ".join(g)})
        t += d
    return cues


def cues_from_transcript(transcript: dict, offset: float, duration: float, words_per_group: int) -> list[dict]:
    """Phrase cues for a short: transcript lines inside [offset, offset+duration], split into small word groups.
    Whisper gives line times, not word times, so each line's time is shared among its groups by their letter counts."""
    cues = []
    for seg in transcript["segments"]:
        s, e = seg["start"] - offset, seg["end"] - offset
        if e <= 0 or s >= duration:
            continue
        cues += group_words(max(0.0, s), min(duration, e), seg["text"], words_per_group)
    return cues


def cues_from_phrases(doc, words_per_group: int) -> list[dict]:
    """Written captions ({"phrases": [{start, end, text}]}, clip seconds) split by the style's group size. A plain list is already final cues."""
    if isinstance(doc, list):
        return doc
    out = []
    for ph in doc["phrases"]:
        out += group_words(float(ph["start"]), float(ph["end"]), ph["text"], words_per_group)
    return out


def is_number(word: str) -> bool:
    return bool(re.search(r"\d", re.sub(r"[^\w%$₹.]", "", word)))


def is_key(word: str, keywords: set[str]) -> bool:
    return is_number(word) or re.sub(r"[^\w%$₹.]", "", word).upper() in keywords


def apply_case(text: str, case: str) -> str:
    return {"upper": text.upper(), "lower": text.lower(), "title": text.title()}.get(case, text)


CARD_CAPTION_Y_PCT = 80   # default lane while a full-screen card is up, for styles that set captions.on_card_y_pct to true/a number


def card_lane(style: dict):
    """Caption lane (% from the top) over full-screen cards, or None to keep the normal lane (the house style keeps it and uses a scrim)."""
    v = style.get("captions", {}).get("on_card_y_pct")
    return None if v in (None, False) else (CARD_CAPTION_Y_PCT if v is True else float(v))


def _full_graphic_windows(style: dict, plan: dict, tm) -> list[tuple[float, float]]:
    """Output-time windows where a full-screen graphic card covers the picture."""
    default = style.get("broll", {}).get("layout", "full-screen")
    out = []
    for b in plan.get("broll", []):
        if b.get("kind") != "graphic": continue
        lay = b.get("layout") or ("full" if default == "card" else default)
        if {"full-screen": "full"}.get(lay, lay) == "full": out.append((tm(float(b["start"])), tm(float(b["end"]))))
    return out


def build_ass(style: dict, W: int, H: int, cues: list[dict], plan: dict, duration: float, tm=lambda t: t) -> tuple[str, list[str]]:
    """Returns (ass text, warnings). Warnings name anything that left the platform safe zone."""
    ty, cp, io = style.get("typography", {}), style.get("captions", {}), style.get("intro_outro", {})
    k = W / 1080
    warn: list[str] = []
    font = ty.get("font", "Helvetica Neue")
    size = int(ty.get("caption_size", 72) * k)
    outline = ty.get("outline", 5) * k
    main, hi = ass_color(ty.get("color", "#FFFFFF")), ass_color(ty.get("highlight", "#FFD400"))
    numc = ass_color(ty["number_color"]) if ty.get("number_color") else None
    ybase = int(H * (1 - ty.get("y_pct", 68) / 100))   # y_pct = where captions sit, % from the TOP; ASS wants the distance from the bottom
    if ybase < SAFE_BOTTOM_PX * H / 1920:
        warn.append(f"captions sit {ybase}px from the bottom, inside the platform UI zone (need >= {int(SAFE_BOTTOM_PX * H / 1920)}px)")
    box = ty.get("box") or {}
    bold = -1 if ty.get("weight", "bold") in ("bold", "heavy", "black") else 0
    spacing = ty.get("letter_spacing", 0)
    border_style, back = (3, ass_color(box.get("color", "#000000"), int(255 * (1 - box.get("alpha", 0.55))))) if box.get("on") else (1, "&H64000000")
    outl_col = back if box.get("on") else "&H00000000"
    pad = box.get("pad", 14) * k if box.get("on") else outline
    shadow = 0 if box.get("on") else ty.get("shadow", 2)
    stamp = style.get("broll", {}).get("stamp", {})
    hook_size = int(size * ty.get("hook_scale", 1.15))
    hook_font = io.get("hook_font", font)
    hook_margin = max(int(H * io.get("hook_y_pct", 11) / 100), int(SAFE_TOP_PX * H / 1920))
    head = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: Cap,{font},{size},{main},{main},{outl_col},{back},{bold},{-1 if ty.get('italic') else 0},0,0,100,100,{spacing},0,{border_style},{pad:.1f},{shadow},2,{int(90 * k)},{int(90 * k)},{ybase},1",
        f"Style: Stamp,{stamp.get('font', font)},{int(stamp.get('size', 150) * k)},{ass_color(stamp.get('color', '#FFFFFF'))},&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{outline * 1.2:.1f},3,5,50,50,0,1",
        f"Style: Chip,{ty.get('chip_font', font)},{int(ty.get('chip_size', 34) * k)},&H00FFFFFF,&H00FFFFFF,{ass_color('#000000', 90)},{ass_color('#000000', 90)},-1,0,0,0,100,100,0.5,0,3,{10 * k:.1f},0,7,{int(ty.get('chip_x', 60) * k)},{int(60 * k)},{int(ty.get('chip_y', 260) * k)},1",
        f"Style: Pill,{ty.get('pill_font', font)},{int(ty.get('pill_size', 38) * k)},&H00FFFFFF,&H00FFFFFF,{ass_color('#101010')},{ass_color('#101010')},-1,0,0,0,100,100,0.5,0,3,{12 * k:.1f},0,5,{int(40 * k)},{int(40 * k)},0,1",
        f"Style: Title,{hook_font},{int(io.get('hook_size', 104) * k)},{main},{main},&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,0,{max(2, int(ty.get('shadow', 3)))},5,{int(50 * k)},{int(50 * k)},0,1",
        f"Style: Tag,{ty.get('tag_font', font)},{int(ty.get('tag_size', 36) * k)},&H00101010,&H00101010,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,3,{14 * k:.1f},0,5,{int(40 * k)},{int(40 * k)},0,1",
        f"Style: Hook,{hook_font},{hook_size},{main},{main},{outl_col},{back},{bold},0,0,0,100,100,{spacing},0,{border_style},{pad:.1f},{shadow},8,{int(90 * k)},{int(90 * k)},{hook_margin},1",
        f"Style: Cta,{font},{int(size * 0.8)},{main},{main},{outl_col},{back},{bold},0,0,0,100,100,{spacing},0,{border_style},{pad:.1f},{shadow},2,{int(90 * k)},{int(90 * k)},{int(H * (1 - ty.get('y_pct', 68) / 100)) + int(size * 1.6)},1",
        "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
    ]
    keywords = {kw.upper() for kw in plan.get("keywords", [])}
    case = ty.get("case", "none")
    anim = cp.get("animation", "pop")
    cx, cy = W // 2, H - ybase
    pre = {"pop": "{\\fscx88\\fscy88\\t(0,110,\\fscx100\\fscy100)}", "fade": "{\\fad(90,60)}", "none": "",
           "slide": f"{{\\move({cx},{cy + int(28 * k)},{cx},{cy},0,140)\\fad(90,0)}}"}.get(anim, "")
    ev = []
    if cp.get("on", True):
        lane = card_lane(style)
        gfx_full = _full_graphic_windows(style, plan, tm) if lane else []
        minimal = bool(style.get("minimal_overlays"))
        hook_ = plan.get("hook") or {}
        hook_end = float(hook_.get("seconds", io.get("hook_seconds", 1.8))) if (hook_.get("text") and io.get("hook_mode") == "title") else 0.0
        for c in cues:
            if minimal and hook_end and c["start"] < hook_end - 0.05:   # the title hook is the only text while it is up
                if c["end"] <= hook_end + 0.05: continue
                c = {**c, "start": hook_end}
            on_card = any(c["start"] < e_ and c["end"] > s_ for s_, e_ in gfx_full)
            pre_c = pre
            if on_card:   # full-screen cards put their source line at ~72% of the height, where the caption lane usually is: drop the lane to 80%
                pre_c = ("{\\fscx88\\fscy88\\t(0,110,\\fscx100\\fscy100)}" if anim == "pop" else "{\\fad(90,60)}" if anim in ("fade", "slide") else "") + f"{{\\an2\\pos({cx},{int(H * (lane or CARD_CAPTION_Y_PCT) / 100)})}}"
            words = apply_case(c["text"], case).split()
            def paint(w):
                if cp.get("highlight_keyword", True) and is_key(w, keywords):
                    col = numc if (numc and is_number(w)) else hi
                    return f"{{\\c{col}}}{w}{{\\c{main}}}"
                return w
            txt = " ".join(paint(w) for w in words)
            ev.append(f"Dialogue: 1,{ass_time(c['start'])},{ass_time(c['end'])},Cap,,0,0,0,,{pre_c}{txt}")
    cap_y = H - ybase                                    # vertical centre line of the caption lane, from the top
    pill_events = []
    for b in plan.get("broll", []):
        minimal = bool(style.get("minimal_overlays"))
        has_stamp = bool(b.get("stamp")) and stamp.get("on", True)
        if b.get("chip") and not (minimal and has_stamp):  # a small source label top-left: says what the viewer is looking at ("MARVEL COMICS · 1998 OFFER")
            ev.append(f"Dialogue: 4,{ass_time(tm(b['start']) + 0.05)},{ass_time(tm(b['end']))},Chip,,0,0,0,,{{\\fad(80,60)}}{b['chip'].upper()}")
        st_ = b.get("stamp")
        if isinstance(st_, dict) and stamp.get("on", True):   # big number with an optional coloured label pill above it: {"big": "$25 MILLION", "pill": "MOTHAM PACKAGE", "pill_color": "#E8202A"}
            big, pill = st_.get("big", ""), st_.get("pill")
            yb = int(H * st_.get("y_pct", 59) / 100)
            ev.append(f"Dialogue: 2,{ass_time(tm(b['start']) + 0.1)},{ass_time(tm(b['end']))},Stamp,,0,0,0,,{{\\an5\\pos({W // 2},{yb})\\fscx90\\fscy90\\t(0,130,\\fscx100\\fscy100)}}{big.upper() if stamp.get('upper', True) else big}")
            if pill and not minimal:
                pill_events.append({"start": b["start"] + 0.1, "end": b["end"], "text": pill, "color": st_.get("pill_color", stamp.get("accent", "#E8202A")), "y": yb - int(stamp.get("size", 150) * k * 0.95)})
            continue
        if b.get("stamp") and stamp.get("on", True):
            lines = [l.strip() for l in b["stamp"].split("/") if l.strip()][:3]
            lines = [l.upper() for l in lines] if stamp.get("upper", True) else lines
            col_last, col = ass_color(stamp.get("accent", "#FFD400")), ass_color(stamp.get("color", "#FFFFFF"))
            sub = float(stamp.get("sub_scale", 1.0)); fs0 = int(stamp.get("size", 150) * k)
            parts = [(f"{{\\c{col_last}}}" if len(lines) > 1 and i == len(lines) - 1 else f"{{\\c{col}}}") + (f"{{\\fs{int(fs0 * sub)}}}" if i > 0 and sub != 1.0 else "") + l for i, l in enumerate(lines)]
            ev.append(f"Dialogue: 2,{ass_time(tm(b['start']) + 0.1)},{ass_time(tm(b['end']))},Stamp,,0,0,0,,{{\\fscx92\\fscy92\\t(0,120,\\fscx100\\fscy100)}}" + "\\N".join(parts))
    # label pills: coloured rounded labels, either free-standing at `y_pct` or stacked above the caption lane (`row` 1, 2, ...)
    plates = logo_items(plan) if style.get("minimal_overlays") else []
    for pl in list(plan.get("pills", [])) + pill_events:
        if any(float(pl["start"]) < float(li["end"]) and float(pl["end"]) > float(li["start"]) for li in plates):
            continue                                     # minimal: a logo plate on screen is the label; no pill on top of it
        y = pl.get("y") or (int(H * pl["y_pct"] / 100) if pl.get("y_pct") else int(cap_y - size * 1.05 * (1 + float(pl.get("row", 1)) * 0.95)))
        col = ass_color(pl.get("color", "#10161C"))
        ev.append(f"Dialogue: 4,{ass_time(tm(pl['start']))},{ass_time(tm(pl['end']))},Pill,,0,0,0,,{{\\an5\\pos({W // 2},{y})\\3c{col}\\4c{col}\\fad(70,50)}}{pl['text'].upper() if pl.get('upper', True) else pl['text']}")
        if y < SAFE_TOP_PX * H / 1920 or y > H - SAFE_BOTTOM_PX * H / 1920: warn.append(f"pill '{pl['text'][:24]}' sits in the platform UI zone")
    tag_y = int(H * ty.get("tag_y_pct", 82) / 100)
    tag_col = ass_color(ty.get("tag_accent", "#7AC943"))
    for b in plan.get("broll", []):
        if b.get("tag") and not (style.get("minimal_overlays") and b.get("stamp")):   # white lower-third label with a coloured underline ("GB200 Compute Tray | Foxconn")
            t0, t1 = ass_time(tm(b["start"]) + 0.08), ass_time(tm(b["end"]))
            ev.append(f"Dialogue: 4,{t0},{t1},Tag,,0,0,0,,{{\\an5\\pos({W // 2},{tag_y})\\fad(60,40)}}{b['tag']}")
            wpx = int(len(b["tag"]) * ty.get("tag_size", 36) * k * 0.56 + 28 * k); hpx = int(6 * k)
            x0, y0 = W // 2 - wpx // 2, tag_y + int(ty.get("tag_size", 36) * k * 0.62)
            ev.append(f"Dialogue: 4,{t0},{t1},Tag,,0,0,0,,{{\\an7\\pos({x0},{y0})\\bord0\\1c{tag_col}\\fad(60,40)\\p1}}m 0 0 l {wpx} 0 l {wpx} {hpx} l 0 {hpx}{{\\p0}}")
            if tag_y > H - SAFE_BOTTOM_PX * H / 1920: warn.append(f"tag '{b['tag'][:24]}' sits in the platform UI zone")
    hook = plan.get("hook")
    if hook and hook.get("text") and io.get("hook_text", True) and io.get("hook_mode") == "title":
        # the house hook: a two-line title over the presenter, first line white, second in the accent colour ("IPL ki BYE BYE / PSL ki ENDUKU?")
        lines = [l.strip() for l in hook["text"].split("/") if l.strip()][:3]
        acc = ass_color(io.get("hook_accent", ty.get("highlight", "#E8202A")))
        body = "\\N".join((f"{{\\c{acc}}}" if i == len(lines) - 1 and len(lines) > 1 else f"{{\\c{main}}}") + l for i, l in enumerate(lines))
        ev.append(f"Dialogue: 3,{ass_time(0)},{ass_time(min(duration, hook.get('seconds', io.get('hook_seconds', 1.8))))},Title,,0,0,0,,{{\\an5\\pos({W // 2},{int(H * io.get('hook_y_pct', 50) / 100)})\\fad(0,100)}}{body}")
    elif hook and hook.get("text") and io.get("hook_text", True):
        ev.append(f"Dialogue: 3,{ass_time(0)},{ass_time(min(duration, hook.get('seconds', io.get('hook_seconds', 2.0))))},Hook,,0,0,0,,{{\\fad(0,120)}}{apply_case(hook['text'], case)}")
    if io.get("cta_text") and io.get("cta_seconds", 0) > 0:
        ev.append(f"Dialogue: 3,{ass_time(max(0, duration - io['cta_seconds']))},{ass_time(duration)},Cta,,0,0,0,,{{\\fad(150,0)}}{apply_case(io['cta_text'], case)}")
    return "\n".join(head + ev) + "\n", warn


# ------------------------------------------------------------------ video graph
def piecewise(items: list[tuple[float, float, float]], default: float) -> str:
    expr = f"{default}"
    for a, b, v in reversed(items):
        expr = f"if(between(t,{a:.3f},{b:.3f}),{v},{expr})"
    return expr


def video_graph(style: dict, src: dict, plan: dict, ass_path: str, fonts_dirs: list[str], tm, duration: float, style_dir: Path) -> tuple[str, str]:
    fmt, ed, vis, bl = style.get("format", {}), style.get("editing", {}), style.get("visuals", {}), style.get("broll", {})
    W, H, fps = int(fmt.get("width", 1080)), int(fmt.get("height", 1920)), int(fmt.get("fps", 30))
    sw, sh = src["w"], src["h"]
    cover = max(W / sw, H / sh)
    cut, zoom = float(ed.get("cut_every_seconds", 0) or 0), float(ed.get("zoom_pct", 0)) / 100
    mode = ed.get("zoom_mode", "alternate" if cut > 0 else "none")
    framing = [(tm(f["start"]), tm(f["end"]), f) for f in plan.get("framing", [])]
    xs = piecewise([(a, b, f.get("x_pct", 50) / 100) for a, b, f in framing], 0.5)
    chain = []
    if fmt.get("reframe", "crop-center") == "blur-fill":
        chain.append(f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5[bg];"
                     f"[b]scale={W}:-2:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[base0]")
    else:
        if framing:
            base_z = {"alternate": f"{zoom}*mod(floor(t/{cut}),2)" if cut > 0 else "0", "push": f"{zoom}*mod(t,{cut or duration})/{cut or duration}", "none": "0"}.get(mode, "0")
            zs = piecewise([(a, b, f.get("zoom_pct", 0) / 100) for a, b, f in framing], 0.0)
            z = f"(1+{zs}+{base_z})" if mode != "none" else f"(1+{zs})"
        elif mode == "alternate" and zoom > 0 and cut > 0:
            z = f"(1+{zoom}*mod(floor(t/{cut}),2))"
        elif mode == "push" and zoom > 0:
            z = f"(1+{zoom}*mod(t,{cut or duration})/{cut or duration})"
        else:
            z = None
        if z is not None:
            chain.append(f"[0:v]scale=w='trunc({sw * cover:.2f}*{z}/2)*2':h='trunc({sh * cover:.2f}*{z}/2)*2':eval=frame:flags=bilinear,crop={W}:{H}:x='(iw-ow)*{xs}'[base0]")
        else:
            chain.append(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H}[base0]")
    last = "base0"
    grade = []
    g = vis.get("grade", {})
    if g.get("lut") and (style_dir / g["lut"]).is_file():
        grade.append(f"lut3d='{esc(str(style_dir / g['lut']))}'")
    if g:
        grade.append(f"eq=contrast={g.get('contrast', 1.0)}:saturation={g.get('saturation', 1.0)}:brightness={g.get('brightness', 0.0)}:gamma={g.get('gamma', 1.0)}")
        sh_, hl_ = g.get("shadows"), g.get("highlights")
        if sh_ or hl_:
            s3, h3 = sh_ or [0, 0, 0], hl_ or [0, 0, 0]
            grade.append(f"colorbalance=rs={s3[0]}:gs={s3[1]}:bs={s3[2]}:rh={h3[0]}:gh={h3[1]}:bh={h3[2]}")
        if g.get("sharpen"):
            grade.append(f"unsharp=5:5:{g['sharpen']}:5:5:0")
    for m_ in plan.get("mono", []):                       # black-and-white emphasis moments on the speaker: [{"start": 22.0, "end": 24.5}]
        grade.append(f"hue=s=0:enable='between(t,{tm(float(m_['start'])):.3f},{tm(float(m_['end'])):.3f})'")
    if vis.get("vignette", 0) > 0:
        grade.append(f"vignette=angle={min(1.2, 0.35 + vis['vignette']):.2f}")
    if vis.get("grain", 0) > 0:
        grade.append(f"noise=alls={int(vis['grain'])}:allf=t")
    if grade:
        chain.append(f"[{last}]{','.join(grade)}[graded]")
        last = "graded"
    # B-roll and graphics
    layout_default = bl.get("layout", "full-screen")
    split_h = int(H * bl.get("split_pct", 50) / 100) // 2 * 2
    pane = vis.get("panel_color", "#101010").lstrip("#")
    ba = plan.get("broll", [])
    need_alt = any((b.get("layout") or ("full" if b.get("kind") == "graphic" and layout_default == "card" else layout_default)) in ("split",) for b in ba)
    n_split = sum(1 for b in ba if (b.get("layout") or ("full" if b.get("kind") == "graphic" and layout_default == "card" else layout_default)) == "split")
    if need_alt:
        chain.append(f"[{last}]null[basemain]")
        chain.append(f"[0:v]scale={W}:{H - split_h}:force_original_aspect_ratio=increase,crop={W}:{H - split_h}:x='(iw-ow)*{xs}'[alt]")
        # a filter label can feed only one filter: give every split beat its own copy of the speaker picture (reusing one gave a black half)
        chain.append(f"[alt]split={n_split}" + "".join(f"[alt{j}]" for j in range(1, n_split + 1)) if n_split > 1 else "[alt]null[alt1]")
        last = "basemain"
    split_n = 0
    for i, b in enumerate(ba, start=1):
        s, e = tm(float(b["start"])), tm(float(b["end"]))
        lay = b.get("layout") or layout_default
        lay = {"full-screen": "full"}.get(lay, lay)
        fade = float(ed.get("broll_fade", 0) or 0)
        fadef = f",format=yuva420p,fade=t=in:st={s}:d={fade}:alpha=1,fade=t=out:st={max(s, e - fade)}:d={fade}:alpha=1" if fade > 0 and lay == "full" else ""
        if lay == "split":
            fit = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},crop={W}:{split_h}:0:(ih-{split_h})/2" if b.get("kind") == "graphic"
                   else f"scale={W}:{split_h}:force_original_aspect_ratio=increase,crop={W}:{split_h}")
            chain.append(f"[{i}:v]{fit},fps={fps},setpts=PTS-STARTPTS+{s}/TB[br{i}]")
            split_n += 1
            chain.append(f"[{last}][alt{split_n}]overlay=0:{split_h}:enable='between(t,{s},{e})'[sp{i}]")
            chain.append(f"[sp{i}][br{i}]overlay=0:0:enable='between(t,{s},{e})':eof_action=pass[ov{i}]")
        elif lay == "card":
            m = int(W * 0.06); cw = W - 2 * m; chh = int(cw * 9 / 16); cy = int(H * float(b.get("y_pct", 30)) / 100)   # y_pct lets a plan move the card off the speaker's face
            chain.append(f"[{i}:v]scale={cw}:{chh}:force_original_aspect_ratio=increase,crop={cw}:{chh},fps={fps},setpts=PTS-STARTPTS+{s}/TB[br{i}]")
            chain.append(f"[{last}]drawbox=x={m - 8}:y={cy - 8}:w={cw + 16}:h={chh + 16}:color=0x{pane}@0.9:t=fill:enable='between(t,{s},{e})'[bx{i}]")
            chain.append(f"[bx{i}][br{i}]overlay={m}:{cy}:enable='between(t,{s},{e})':eof_action=pass[ov{i}]")
        else:
            is_img = Path(str(b.get("file", ""))).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
            if b.get("fit") == "contain":                 # the whole picture on black (best for cards, posters and screenshots with a plain background)
                chain.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1[cm{i}]")
            elif b.get("fit") == "blur":                    # a landscape picture over its own blurred, darkened copy (no crop of the subject)
                chain.append(f"[{i}:v]split[bga{i}][fga{i}];[bga{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=60:8,eq=brightness=-0.32:saturation=0.7[bgb{i}];"
                             f"[fga{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[fgb{i}];[bgb{i}][fgb{i}]overlay=(W-w)/2:(H-h)/2[cm{i}]")
            else:
                chain.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[cm{i}]")
            post = []
            push = float(bl.get("still_push_pct", 0) or 0) / 100 if is_img else 0.0
            if push > 0:                                  # slow push-in on stills so a photo never sits dead
                ln = max(0.3, e - s)
                post.append(f"scale=w='trunc({W}*(1+{push}*t/{ln:.3f})/2)*2':h='trunc({H}*(1+{push}*t/{ln:.3f})/2)*2':eval=frame,crop={W}:{H}")
            dim = b.get("dim", bl.get("dim_under_text", 0) if (b.get("stamp") or b.get("tag")) else 0)
            if dim:
                post.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=black@{float(dim):.2f}:t=fill")
            chain.append(f"[cm{i}]{(','.join(post) + ',') if post else ''}fps={fps},setpts=PTS-STARTPTS+{s}/TB{fadef}[br{i}]")
            chain.append(f"[{last}][br{i}]overlay=enable='between(t,{s},{e})':eof_action=pass[ov{i}]")
        last = f"ov{i}"
    for li in plan.get("_logo_items", []):               # logo plates (white rounded plate made by main), over B-roll or the presenter
        s, e = tm(float(li["start"])), tm(float(li["end"]))
        y = int(H * float(li.get("y_pct", {"top": 19, "center": 46}.get(li.get("pos", "top"), 19))) / 100)
        chain.append(f"[{li['idx']}:v]fps={fps},setpts=PTS-STARTPTS+{s}/TB[lg{li['idx']}]")
        chain.append(f"[{last}][lg{li['idx']}]overlay=x=(W-w)/2:y={y}-h/2:enable='between(t,{s:.3f},{e:.3f})':eof_action=pass[lo{li['idx']}]")
        last = f"lo{li['idx']}"
    scr = style.get("typography", {}).get("scrim") or {}
    if scr.get("on") and ba:                              # a soft dark band behind the caption lane while a light graphic is on screen, so white captions stay readable
        n, band = 48, int(H * scr.get("height_pct", 22) / 100) // 48 * 48
        lane = card_lane(style)
        cy0 = int(H * (lane if lane else style.get("typography", {}).get("y_pct", 70)) / 100)
        if lane: band = min(band, int(H * 0.15) // 48 * 48)   # keep the band below the card's source line
        wins = _full_graphic_windows(style, plan, tm)
        for w_i, (s_, e_) in enumerate(wins):
            for r in range(n):
                a_ = scr.get("alpha", 0.55) * (1 - abs(r - (n - 1) / 2) / (n / 2))
                chain.append(f"[{last}]drawbox=x=0:y={cy0 - band // 2 + r * band // n}:w=iw:h={band // n + 1}:color=black@{a_:.3f}:t=fill:enable='between(t,{s_:.3f},{e_:.3f})'[sc{w_i}_{r}]")
                last = f"sc{w_i}_{r}"
    lb = vis.get("letterbox_pct", 0)
    if lb:
        bar = int(H * lb / 100) // 2 * 2
        chain.append(f"[{last}]drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill[lbx]")
        last = "lbx"
    fd = ":".join(["fontsdir=" + d.replace(":", "\\:") for d in fonts_dirs[:1]])
    chain.append(f"[{last}]ass={ass_path.replace(':', chr(92) + ':')}{(':' + fd) if fd else ''},fps={fps},format=yuv420p[vout]")
    return ";".join(chain), "[vout]"


# ------------------------------------------------------------------ audio
def sfx_events(style: dict, plan: dict, tm, sfx_dir: Path) -> tuple[list[dict], list[str]]:
    """Sound-effect placements (output time, file, gain). Auto cues from the style plus any the plan names."""
    au = (style.get("audio", {}) or {}).get("sfx") or {}
    if au is False:
        au = {}
    on = isinstance(au, dict) and au.get("on", False)
    gain = float(au.get("gain_db", -14)) if isinstance(au, dict) else -14
    ev, missing = [], []
    def add(kind, at, g=None):
        f = sfx_dir / f"{kind}.wav"
        if f.is_file():
            ev.append({"at": max(0.0, round(at, 3)), "file": str(f), "kind": kind, "gain_db": g if g is not None else gain})
        elif kind not in missing:
            missing.append(kind)
    if on:
        for b in plan.get("broll", []):
            kind = b.get("sfx") or (au.get("graphic_in") if b.get("kind") == "graphic" else au.get("broll_in"))
            if kind:
                add(kind, tm(float(b["start"])) - 0.08, au.get("gains", {}).get(kind))
    for s in plan.get("sfx", []):
        add(s["kind"], tm(float(s["at"])), s.get("gain_db"))
    # density guard: no two effects closer than min_gap
    gap = float(au.get("min_gap_seconds", 0.8)) if isinstance(au, dict) else 0.8
    ev.sort(key=lambda x: x["at"]); kept = []
    for e in ev:
        if kept and e["at"] - kept[-1]["at"] < gap and e["kind"] == kept[-1]["kind"]:
            continue
        kept.append(e)
    return kept, missing


def build_audio(clip: str, style: dict, music: str | None, tmp: Path, has_audio: bool, duration: float, sfx: list[dict], plan: dict, tm) -> tuple[Path, dict]:
    au = style.get("audio", {})
    lufs, tp = float(au.get("lufs", -14)), float(au.get("true_peak_db", -1.5))
    pre = tmp / "pre.wav"
    voice = ["highpass=f=80", "afftdn=nf=-28", "acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120"] if au.get("voice_enhance", True) else ["anull"]
    inputs, fc, mix = ["-i", clip], [], []
    idx = 1
    if has_audio:
        fc.append(f"[0:a]{','.join(voice)}[voice]")
    else:
        fc.append(f"anullsrc=r=48000:cl=stereo:d={duration}[voice]")
    use_music = bool(music and Path(music).is_file())
    if use_music:
        inputs += ["-i", music]
        db = float(au.get("music_db", -22)); duck = float(au.get("duck_db", 8)); arc = au.get("music_arc", "flat")
        fi, fo = float(au.get("music_fade_in", 0.5)), float(au.get("music_fade_out", 1.0))
        vol = f"volume={db}dB"
        if arc == "build":
            vol = f"volume='pow(10,({db}-5*(1-t/{duration}))/20)':eval=frame"
        elif arc == "swell_end":
            vol = f"volume='pow(10,({db}+3*between(t,{duration * 0.8:.2f},{duration}))/20)':eval=frame"
        drops = "".join(f",volume=0.12:enable='between(t,{tm(d['start']):.2f},{tm(d['end']):.2f})'" for d in plan.get("music_drop", []))
        ratio = max(2.0, min(14.0, 2 + duck * 1.2))
        fc.append(f"[voice]asplit=2[v1][v2];[{idx}:a]aloop=loop=-1:size=2e9,atrim=0:{duration},{vol}{drops},afade=t=in:d={fi},afade=t=out:st={max(0.0, duration - fo):.2f}:d={fo}[m];"
                  f"[m][v2]sidechaincompress=threshold=0.03:ratio={ratio:.1f}:attack=20:release=350[md]")
        mix += ["[v1]", "[md]"]
        idx += 1
    else:
        mix.append("[voice]")
    for k, e in enumerate(sfx):
        inputs += ["-i", e["file"]]
        ms = int(e["at"] * 1000)
        fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={e['gain_db']}dB,adelay={ms}|{ms}[sx{k}]")
        mix.append(f"[sx{k}]"); idx += 1
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{duration}[aout]" if len(mix) > 1 else f"{mix[0]}anull[aout]")
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[aout]", "-ar", "48000", str(pre)])
    m = run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", f"loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    final = tmp / "final.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af",
         f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",
         "-ar", "48000", str(final)])
    return final, {"target_lufs": lufs, "measured_input_lufs": float(j["input_i"]), "music_used": use_music, "sfx_events": len(sfx)}


def logo_items(plan: dict) -> list[dict]:
    """Logo plates: plan.logos plus any broll[].logo (a path, or {file, pos, h, y_pct}) shown for that beat."""
    out = [dict(x) for x in plan.get("logos", [])]
    for b in plan.get("broll", []):
        lg = b.get("logo")
        if lg:
            d = {"file": lg} if isinstance(lg, str) else dict(lg)
            out.append({"start": b["start"], "end": b["end"], "pos": "top", **d})
    return out


def plain_border(path: str) -> bool:
    """True when the picture's outer 6% is nearly one flat colour (its blurred copy would show only smudges)."""
    try:
        from PIL import Image, ImageStat
        im = Image.open(path).convert("L"); w, h = im.size; m = max(2, int(min(w, h) * 0.06))
        strips = [im.crop((0, 0, w, m)), im.crop((0, h - m, w, h)), im.crop((0, 0, m, h)), im.crop((w - m, 0, w, h))]
        return all(ImageStat.Stat(x).stddev[0] < 12 for x in strips)
    except Exception:
        return False


def make_plate(logo: str, out: Path, h: int) -> None:
    """The house logo plate: the logo, fitted inside a white rounded rectangle with even padding."""
    from PIL import Image, ImageDraw
    im = Image.open(logo).convert("RGBA")
    bbox = im.getbbox()
    if bbox: im = im.crop(bbox)
    inner_h = int(h * 0.62); w = max(1, int(im.width * inner_h / im.height))
    maxw = int(h * 3.2)
    if w > maxw: w, inner_h = maxw, int(im.height * maxw / im.width)
    im = im.resize((w, inner_h), Image.LANCZOS)
    pad_x, pad_y = int(h * 0.28), (h - inner_h) // 2
    plate = Image.new("RGBA", (w + 2 * pad_x, h), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle([0, 0, plate.width - 1, h - 1], radius=int(h * 0.2), fill=(255, 255, 255, 255))
    plate.alpha_composite(im, (pad_x, pad_y))
    plate.save(out)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True); ap.add_argument("--style", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--captions"); ap.add_argument("--plan"); ap.add_argument("--transcript"); ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--pauses", help="pauses.json of the MASTER video (times in master seconds)")
    ap.add_argument("--music"); ap.add_argument("--sfx-dir"); ap.add_argument("--render-id", default="")
    ap.add_argument("--end-handle", help="append the style's end card for this account handle (e.g. @scaleup_bites)")
    a = ap.parse_args()
    style = json.load(open(a.style))
    plan = json.load(open(a.plan)) if a.plan else {}
    src0 = probe(a.clip)
    fmt = style.get("format", {})
    W, H, fps = int(fmt.get("width", 1080)), int(fmt.get("height", 1920)), int(fmt.get("fps", 30))
    for b in plan.get("broll", []):
        if not Path(b["file"]).is_file():
            sys.exit(f"B-roll file missing: {b['file']}. Collect it with skill 05 or remove it from the plan.")
    for li in logo_items(plan):
        if not Path(li["file"]).is_file():
            sys.exit(f"logo file missing: {li['file']}")
    for b in plan.get("broll", []):                      # a picture with a plain border (a card, a poster, a screenshot) looks better whole on black than over a blur of itself
        if b.get("fit") == "blur" and Path(b["file"]).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and plain_border(b["file"]):
            b["fit"] = "contain"
    ed = style.get("editing", {})
    thr = float(ed.get("tighten_pauses", 0) or 0)
    sfx_dir = Path(a.sfx_dir) if a.sfx_dir else ROOT / "Assets/Audio/SFX"
    style_dir = Path(a.style).parent
    fonts = [str(d) for d in (style_dir / "Fonts", ROOT / "Assets/Fonts") if d.is_dir()]
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        segs = None
        clip, src = a.clip, src0
        if thr > 0 and a.pauses:
            pj = json.load(open(a.pauses))["pauses"]
            rel = [{"start": p["start"] - a.offset, "end": p["end"] - a.offset} for p in pj if p["end"] - a.offset > 0 and p["start"] - a.offset < src0["duration"]]
            segs = tighten_segments(src0["duration"], rel, thr, float(ed.get("tighten_to", 0.2)))
            if len(segs) > 1:
                clip = str(td / "tight.mp4"); apply_tighten(a.clip, segs, src0["has_audio"], Path(clip)); src = probe(clip)
            else:
                segs = None
        tm = make_remap(segs)
        if a.captions:
            cues = [{**c, "start": tm(c["start"]), "end": tm(c["end"])} for c in cues_from_phrases(json.load(open(a.captions)), int(style.get("captions", {}).get("words_per_group", 3)))]
        elif a.transcript:
            cues = [{**c, "start": tm(c["start"]), "end": tm(c["end"])} for c in cues_from_transcript(json.load(open(a.transcript)), a.offset, src0["duration"], int(style.get("captions", {}).get("words_per_group", 3)))]
            cues = [c for c in cues if c["end"] - c["start"] >= 0.05]
        else:
            cues = []
        ass, warns = build_ass(style, W, H, cues, plan, src["duration"], tm)
        (td / "s.ass").write_text(ass)
        plan["_logo_items"] = logo_items(plan)
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", clip]
        for b in plan.get("broll", []):
            is_img = Path(b["file"]).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
            ln = float(tm(b["end"])) - float(tm(b["start"])) + 0.1
            cmd += (["-loop", "1", "-framerate", str(fps), "-t", str(ln)] if is_img else ["-stream_loop", "-1", "-t", str(ln)]) + ["-i", b["file"]]
        idx = len(plan.get("broll", [])) + 1
        for n_, li in enumerate(plan.get("_logo_items", [])):
            plate = td / f"plate{n_}.png"; make_plate(li["file"], plate, int(li.get("h", 130) * W / 1080))
            ln = float(tm(li["end"])) - float(tm(li["start"])) + 0.1
            cmd += ["-loop", "1", "-framerate", str(fps), "-t", str(ln), "-i", str(plate)]; li["idx"] = idx; idx += 1
        graph, vmap = video_graph(style, src, plan, str(td / "s.ass"), fonts, tm, src["duration"], style_dir)
        vtmp = td / "v.mp4"
        run(cmd + ["-filter_complex", graph, "-map", vmap, "-an", "-t", str(src["duration"]), "-c:v", "libx264", "-crf", str(fmt.get("crf", 18)),
                   "-maxrate", f"{fmt.get('maxrate_mbps', 16)}M", "-bufsize", f"{2 * fmt.get('maxrate_mbps', 16)}M",   # delivery cap: noisy sources otherwise reach 50+ Mbps
                   "-preset", "medium", "-r", str(fps), str(vtmp)])
        sfx, sfx_missing = sfx_events(style, plan, tm, sfx_dir)
        wav, loud = build_audio(clip, style, a.music, td, src["has_audio"], src["duration"], sfx, plan, tm)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(vtmp), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-movflags", "+faststart", "-shortest", str(out)])
    end_card = None
    ec = style.get("intro_outro", {}).get("end_card") or {}
    if a.end_handle and ec.get("on"):
        sys.path.insert(0, str(Path(__file__).parent)); import end_card as EC
        tmp_out = out.with_suffix(".body.mp4"); out.replace(tmp_out)
        EC.append(str(tmp_out), a.end_handle, str(out), style); tmp_out.unlink(); end_card = a.end_handle
    outp = probe(str(out))
    cover = Path(str(out) + ".cover.jpg")
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(min(float(plan.get("cover_at", 1.0)), max(0.0, outp["duration"] - 0.2))), "-i", str(out), "-frames:v", "1", "-q:v", "2", str(cover)])
    meta = {"render_id": a.render_id, "source_clip": a.clip, "source_sha256": sha_file(a.clip), "style": style.get("id"), "style_sha256": hashlib.sha256(Path(a.style).read_bytes()).hexdigest(),
            "duration": round(outp["duration"], 3), "expected_seconds": round(src["duration"] + (float(ec.get("seconds", 2.0)) if end_card else 0.0), 3), "tightened_seconds": round(src0["duration"] - src["duration"], 3),
            "width": outp["w"], "height": outp["h"], "fps": round(outp["fps"], 2), **loud,
            "captions": len(cues), "broll": len(plan.get("broll", [])),
            "broll_beats": [{"start": round(float(tm(b["start"])), 2), "end": round(float(tm(b["end"])), 2), "kind": b.get("kind", "footage")} for b in plan.get("broll", [])], "layouts": sorted({(b.get("layout") or style.get("broll", {}).get("layout", "full-screen")) for b in plan.get("broll", [])}),
            "sfx_missing": sfx_missing, "safe_zone_warnings": warns, "end_card": end_card, "logo_plates": len(logo_items(plan)), "cover": str(cover), "status": "rendered", "file": str(out)}
    Path(str(out) + ".meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
