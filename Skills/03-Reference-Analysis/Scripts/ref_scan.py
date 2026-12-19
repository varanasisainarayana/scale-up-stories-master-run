#!/usr/bin/env python3
"""Measure a reference video and make a contact sheet for the agent to read. Never copies or reuses the reference.

  ref_scan.py <reference.mp4> <out_dir> [--every 2.0] [--scene 0.3]

Writes <out_dir>/measures.json (resolution, fps, duration, cuts per minute and their times, loudness, mean brightness and
saturation) and <out_dir>/sheet-N.jpg (frames every N seconds, 5 across, with their times) plus frames/. Measures are facts;
captions, B-roll kinds, typography and mood must then be READ from the sheet by the agent and written into analysis.md.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--every", type=float, default=2.0); ap.add_argument("--scene", type=float, default=0.3)
a = ap.parse_args(); out = Path(a.out); (out / "frames").mkdir(parents=True, exist_ok=True)
sh = lambda c: subprocess.run(c, capture_output=True, text=True)
j = json.loads(sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", a.video]).stdout or "{}")
if not j: sys.exit("cannot read the video")
v = next(s for s in j["streams"] if s["codec_type"] == "video"); dur = float(j["format"]["duration"])
cuts = [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", sh(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", f"select='gt(scene,{a.scene})',showinfo", "-an", "-f", "null", "-"]).stderr)]
loud = sh(["ffmpeg", "-hide_banner", "-i", a.video, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr
try: lufs = float(json.loads(loud[loud.rindex("{"):loud.rindex("}") + 1])["input_i"])
except Exception: lufs = None
st = sh(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", "fps=1,signalstats,metadata=print:file=-", "-an", "-f", "null", "-"]).stdout
ys = [float(x) for x in re.findall(r"YAVG=([\d.]+)", st)]; ss = [float(x) for x in re.findall(r"SATAVG=([\d.]+)", st)]
r = v["r_frame_rate"].split("/")
m = {"file": a.video, "width": int(v["width"]), "height": int(v["height"]), "fps": round(int(r[0]) / int(r[1]), 2), "duration": round(dur, 2),
     "cuts": len(cuts), "cuts_per_minute": round(len(cuts) / dur * 60, 1), "cut_times": cuts[:200], "lufs": lufs,
     "mean_luma_0_255": round(sum(ys) / len(ys), 1) if ys else None, "mean_saturation": round(sum(ss) / len(ss), 1) if ss else None,
     "aspect": f"{int(v['width'])}:{int(v['height'])}"}
(out / "measures.json").write_text(json.dumps(m, indent=2))
sh(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-vf", f"fps=1/{a.every},scale=270:-2", str(out / "frames/f%04d.jpg")])
frames = sorted((out / "frames").glob("f*.jpg"))
for n, i in enumerate(range(0, len(frames), 15), 1):
    chunk = frames[i:i + 15]
    sh(["ffmpeg", "-y", "-v", "error", "-framerate", "1", "-start_number", str(i + 1), "-i", str(out / "frames/f%04d.jpg"), "-frames:v", str(len(chunk)),
        "-vf", f"drawtext=text='%{{eif\\:n*{a.every}\\:d}}s':x=6:y=6:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6,tile=5x3", "-frames:v", "1", str(out / f"sheet-{n}.jpg")])
print(json.dumps({k: m[k] for k in ("aspect", "fps", "duration", "cuts_per_minute", "lufs", "mean_luma_0_255", "mean_saturation")}), f"| {len(frames)} frames, sheets in {out}")
