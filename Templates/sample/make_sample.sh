#!/bin/bash
# Makes a synthetic master video + script for testing, with no personal content: spoken by macOS `say`, 1920x1080, ~50 s.
# Usage: make_sample.sh <out_dir>
set -euo pipefail
OUT="${1:?usage: make_sample.sh <out_dir>}"; mkdir -p "$OUT"; cd "$OUT"
cat > script.txt <<'TXT'
Most small shops lose customers on the very first day. Here is why.
In twenty twenty five, one bakery in Hyderabad tried a simple idea. They answered every message within five minutes.
Their sales grew by forty percent in three months. That is not luck. That is a system.
The system has three steps. First, one phone number for everything. Second, a saved reply for the ten most common questions. Third, a daily check at closing time.
Most owners skip the third step. And the third step is the one that keeps the customers coming back.
If you do only one thing this week, answer faster. Your customers will notice before your competitors do.
TXT
python3 - <<'PY'
import subprocess
lines = [l.strip() for l in open("script.txt") if l.strip()]
subprocess.run(["say", "-v", "Samantha", "-r", "150", "-o", "voice.aiff", "[[slnc 600]]" + " [[slnc 900]] ".join(lines)], check=True)
PY
ffmpeg -y -v error -i voice.aiff -ar 44100 -ac 1 voice.wav
D=$(ffprobe -v error -show_entries format=duration -of default=nk=1:nw=1 voice.wav)
ffmpeg -y -v error -f lavfi -i "color=c=0x1d3557:s=1920x1080:r=30:d=$D" -f lavfi -i "color=c=0xe9c46a:s=400x700:r=30:d=$D" -i voice.wav \
  -filter_complex "[0:v][1:v]overlay=x='760+120*sin(2*t)':y='180+40*sin(3*t)',noise=alls=8:allf=t[v]" \
  -map "[v]" -map 2:a -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -shortest master.mp4
ffprobe -v error -show_entries format=duration -of default=nk=1:nw=1 master.mp4 | xargs printf "sample master.mp4 duration: %.1f s\n"
