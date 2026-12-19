#!/usr/bin/env python3
"""Compare the user's script with the transcript of what was actually said. The transcript is the truth; the script may have changed.

  script_diff.py <script.txt|.md> <transcript.json> [--threshold 0.55]

Prints JSON: {"coverage": 0-1, "matched":[{script_line, transcript_id, ratio}], "script_only":[...], "spoken_only":[...]}.
script_only = scripted lines never said (possibly cut or reworded); spoken_only = said but not scripted (ad-libs).
"""
import argparse, difflib, json, re

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("transcript"); ap.add_argument("--threshold", type=float, default=0.55)
a = ap.parse_args()
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).strip()
text = open(a.script).read()
lines = [l.strip() for l in re.split(r"(?<=[.!?])\s+|\n+", text) if len(l.strip()) > 3]
segs = json.load(open(a.transcript))["segments"]
matched, used = [], set()
for ln in lines:
    best, bid = 0.0, None
    for s in segs:
        r = difflib.SequenceMatcher(None, norm(ln), norm(s["text"])).ratio()
        if r > best:
            best, bid = r, s["id"]
    if best >= a.threshold:
        matched.append({"script_line": ln, "transcript_id": bid, "ratio": round(best, 2)}); used.add(bid)
matched_lines = {m["script_line"] for m in matched}
script_only = [l for l in lines if l not in matched_lines]
spoken_only = [{"id": s["id"], "text": s["text"]} for s in segs if s["id"] not in used]
print(json.dumps({"coverage": round(len(matched) / max(1, len(lines)), 2), "script_lines": len(lines), "matched": matched, "script_only": script_only, "spoken_only": spoken_only}, indent=2, ensure_ascii=False))
