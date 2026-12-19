#!/usr/bin/env python3
"""Cut one approved short from the master video, losslessly in content, re-encoded for frame-accurate edges.

  cut_short.py <master> <start> <end> <out.mp4> [--snap pauses.json]

--snap moves start/end to the nearest real pause within 0.3 s (ends go to the END of the pause nearest after the
last word, starts to the end of the pause before the first word), so the short neither starts nor stops mid-word.
HDR masters (iPhone HLG or PQ) are converted to normal SDR (bt709) here with a tone-map, because everything after this step assumes SDR; without it the colours come out
flat and grey. The clip is also brought to 30 fps. The master is never modified.
Prints the final {"start","end","duration","hdr"} as JSON.
"""
import argparse, json, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("master"); ap.add_argument("start", type=float); ap.add_argument("end", type=float); ap.add_argument("out")
ap.add_argument("--snap")
a = ap.parse_args()
s, e = a.start, a.end
if a.snap:
    ps = json.load(open(a.snap))["pauses"]
    near = lambda t, pts: min(pts, key=lambda p: abs(p - t)) if pts else t
    ns = near(s, [p["end"] for p in ps]); ne = near(e, [p["start"] for p in ps])
    s = ns if abs(ns - s) <= 0.3 else s
    e = ne if abs(ne - e) <= 0.3 else e
if e - s < 1:
    sys.exit("the short is shorter than 1 second after snapping; check its timestamps")
tf = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "default=nk=1:nw=1", a.master], capture_output=True, text=True).stdout.strip()
hdr = tf in ("arib-std-b67", "smpte2084")
vf = ["fps=30"]
if hdr:   # linear light -> bt709 primaries -> tone-map -> bt709 video range
    vf = ["fps=30", "zscale=t=linear:npl=100", "format=gbrpf32le", "zscale=p=bt709", "tonemap=tonemap=hable:desat=0", "zscale=t=bt709:m=bt709:r=tv", "format=yuv420p"]
r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", a.master, "-vf", ",".join(vf), "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], capture_output=True, text=True)
if r.returncode:
    sys.exit(r.stderr[-600:])
print(json.dumps({"start": round(s, 3), "end": round(e, 3), "duration": round(e - s, 3), "hdr": hdr, "file": a.out}))
