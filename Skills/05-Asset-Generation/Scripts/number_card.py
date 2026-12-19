#!/usr/bin/env python3
"""Draw a number card with FFmpeg only: a flat background, a title, one giant figure that counts up, and a small source line.

  number_card.py --value "40%" --title "Sales growth" --source "Source: bakery owner, 2025" --out card.mp4
                 [--seconds 3] [--bg #EEEEEE] [--fg #111111] [--accent #FFD400] [--size 1080x1920] [--font "Helvetica Neue"]

The figure is exact text (never AI-drawn). A value like "₹8,240 Cr", "$1.1T" or "40%" counts up from 0 in the first 1.2 s and then holds.
The source line is required: a number without a source is refused. Output has a silent audio track so it can be dropped into any edit.
"""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--value", required=True); ap.add_argument("--title", default=""); ap.add_argument("--source", default="")
ap.add_argument("--out", required=True); ap.add_argument("--seconds", type=float, default=3.0)
ap.add_argument("--bg", default="#EEEEEE"); ap.add_argument("--fg", default="#111111"); ap.add_argument("--accent", default="#FFD400")
ap.add_argument("--size", default="1080x1920"); ap.add_argument("--font", default="Helvetica Neue"); ap.add_argument("--allow-no-source", action="store_true")
a = ap.parse_args()
if not a.source and not a.allow_no_source:
    sys.exit("refused: a number card needs a source line (--source). Say where the figure comes from, or pass --allow-no-source for a figure the speaker states on camera.")
W, H = map(int, a.size.split("x"))
m = re.match(r"^(\D*?)([\d,]*\.?\d+)(.*)$", a.value.strip())
pre, num, suf = (m[1], m[2], m[3]) if m else ("", None, a.value)
col = lambda h: "&H00" + h[5:7] + h[3:5] + h[1:3]
def t(x):
    x = max(0, x); return f"0:00:{int(x):02d}.{int(round((x % 1) * 100)) % 100:02d}"
def fmt(v, like):
    dec = len(like.split(".")[1]) if "." in like else 0
    s = f"{v:,.{dec}f}" if "," in like else f"{v:.{dec}f}"
    return s
ev = []
size_main = int(W * 0.22) if len(a.value) <= 6 else int(W * 0.15)
if num:
    target = float(num.replace(",", ""))
    steps = 24
    for i in range(steps):
        p = 1 - (1 - (i + 1) / steps) ** 3
        st, en = 1.2 * i / steps, (1.2 * (i + 1) / steps if i < steps - 1 else a.seconds)
        ev.append(f"Dialogue: 1,{t(st)},{t(en)},Fig,,0,0,0,,{pre}{fmt(target * p, num)}{suf}")
else:
    ev.append(f"Dialogue: 1,{t(0)},{t(a.seconds)},Fig,,0,0,0,,{{\\fscx90\\fscy90\\t(0,200,\\fscx100\\fscy100)}}{a.value}")
if a.title: ev.append(f"Dialogue: 1,{t(0.1)},{t(a.seconds)},Title,,0,0,0,,{a.title}")
if a.source: ev.append(f"Dialogue: 1,{t(0.3)},{t(a.seconds)},Src,,0,0,0,,{a.source}")
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Fig,{a.font},{size_main},{col(a.fg)},&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1
Style: Title,{a.font},{int(W*0.065)},{col(a.fg)},&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,70,70,{int(H*0.2)},1
Style: Src,Menlo,{int(W*0.03)},{col(a.fg)},&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,1,60,60,{int(H*0.06)},1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
""" + "\n".join(ev) + "\n"
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "c.ass"; p.write_text(ass)
    bar = f"drawbox=x={int(W*0.2)}:y={int(H*0.5+size_main*0.62)}:w={int(W*0.6)}:h=14:color={a.accent}@1:t=fill"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={a.bg}:s={W}x{H}:r=30:d={a.seconds}", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={a.seconds}",
                        "-vf", f"{bar},ass={p}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-shortest", a.out], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-600:])
print(a.out)
