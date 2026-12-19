#!/usr/bin/env python3
"""Make a contact sheet (one JPG of evenly spaced frames with times) of a render for fast human review, and print its path.

  contact_sheet.py <video.mp4> <out.jpg> [--frames 12]
"""
import argparse, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--frames", type=int, default=12); a = ap.parse_args()
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", a.video], capture_output=True, text=True).stdout or 0)
if d <= 0: sys.exit("cannot read the video")
cols = 6 if a.frames > 8 else 4; rows = -(-a.frames // cols)
r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-vf", f"fps={a.frames / d:.5f},scale=240:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6,tile={cols}x{rows}", "-frames:v", "1", a.out], capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr[-400:])
print(a.out)
