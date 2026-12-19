#!/usr/bin/env python3
"""Find real pauses in a video's audio with ffmpeg silencedetect, so cuts land on silence, never mid-word.

  pauses.py <video> [--min 0.22] [--noise -35] > pauses.json
Prints {"pauses":[{"start","end","length"}], "duration": s}.
"""
import argparse, json, re, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--min", type=float, default=0.22); ap.add_argument("--noise", type=float, default=-35)
a = ap.parse_args()
r = subprocess.run(["ffmpeg", "-v", "info", "-i", a.video, "-vn", "-af", f"silencedetect=n={a.noise}dB:d={a.min}", "-f", "null", "-"], capture_output=True, text=True)
starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
ends = [(float(e), float(d)) for e, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r.stderr)]
pauses = [{"start": round(max(0, e - d), 3), "end": round(e, 3), "length": round(d, 3)} for e, d in ends]
dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
duration = int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3]) if dur else None
print(json.dumps({"duration": duration, "pauses": pauses}, indent=2))
