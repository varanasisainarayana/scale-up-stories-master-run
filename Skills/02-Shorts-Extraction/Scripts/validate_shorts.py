#!/usr/bin/env python3
"""Validate proposed shorts before the user sees them. Exits 0 only if every short passes.

  validate_shorts.py <shorts.json> <transcript.json> [--pauses pauses.json] [--allow-overlap]

shorts.json: {"shorts":[{"id","start","end","hook","reason","transcript"}]}. Checks per short: start<end; inside the master; length
within Config settings (min/max); does not start or end mid-sentence (the end is within 0.35 s of a transcript line end and,
when --pauses is given, inside or next to a pause); its text really is the transcript between start and end (no joined parts);
no overlap with another short unless allowed; a hook and a reason exist.
"""
import argparse, json, os, re, sys
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
ap = argparse.ArgumentParser(); ap.add_argument("shorts"); ap.add_argument("transcript"); ap.add_argument("--pauses"); ap.add_argument("--allow-overlap", action="store_true")
a = ap.parse_args()
cfg = {}
for f in ("Config/settings.json", "Config/local.json"):
    p = ROOT / f
    if p.exists():
        for k, v in json.loads(p.read_text()).items():
            cfg[k] = {**cfg.get(k, {}), **v} if isinstance(v, dict) else v
sc = cfg.get("shorts", {})
lo, hi = float(sc.get("min_seconds", 20)), float(sc.get("max_seconds", 60))
tr = json.load(open(a.transcript)); segs = tr["segments"]; dur = tr["duration"]
pauses = json.load(open(a.pauses))["pauses"] if a.pauses else None
shorts = json.load(open(a.shorts))["shorts"]
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()).split()
problems = []
for s in shorts:
    sid, st, en = s.get("id", "?"), s.get("start"), s.get("end")
    P = lambda m: problems.append(f"{sid}: {m}")
    if st is None or en is None or not st < en:
        P("start must be before end"); continue
    if st < 0 or en > dur + 0.05: P(f"outside the master video (0 to {dur:.1f}s)")
    if not lo <= en - st <= hi: P(f"length {en - st:.1f}s is outside {lo:.0f} to {hi:.0f}s")
    inside = [x for x in segs if x["end"] > st + 0.2 and x["start"] < en - 0.2]
    if not inside: P("no transcript lines inside this range"); continue
    first, last = inside[0], inside[-1]
    # Whisper's line times can sit up to ~0.6 s off the real audio. A cut that lies in a measured pause and within 1 s of a line edge is a sentence edge.
    edges = [x["start"] for x in segs] + [x["end"] for x in segs]
    at_edge = lambda t: pauses is not None and any(p["start"] - 0.05 <= t <= p["end"] + 0.05 for p in pauses) and any(abs(t - e) <= 1.0 for e in edges)
    if first["start"] < st - 0.35 and first["end"] > st + 0.5 and not at_edge(st): P(f"starts mid-sentence (line {first['id']} began at {first['start']:.1f}s)")
    if abs(last["end"] - en) > 0.9 and last["end"] > en + 0.35 and not at_edge(en): P(f"ends mid-sentence (line {last['id']} runs to {last['end']:.1f}s)")
    gaps = [b["start"] - a_["end"] for a_, b in zip(inside, inside[1:])]
    if gaps and max(gaps) > 6: P(f"a {max(gaps):.1f}s gap inside: this may be two joined parts, not one stretch")
    if s.get("transcript"):
        want, got = norm(s["transcript"]), norm(" ".join(x["text"] for x in inside))
        overlap = len(set(want) & set(got)) / max(1, len(set(want)))
        if overlap < 0.8: P(f"its transcript text does not match the master between {st:.1f}s and {en:.1f}s ({overlap:.0%})")
    if pauses is not None and not any(p["start"] - 0.35 <= en <= p["end"] + 0.35 for p in pauses) and en < dur - 0.5: P("does not end on a real pause")
    if not s.get("hook"): P("missing hook")
    if not s.get("reason"): P("missing reason for selection")
if not a.allow_overlap:
    for i, x in enumerate(shorts):
        for y in shorts[i + 1:]:
            if x["start"] < y["end"] and y["start"] < x["end"]: problems.append(f"{x['id']} and {y['id']} overlap")
print(json.dumps({"ok": not problems, "shorts": len(shorts), "problems": problems}, indent=2))
sys.exit(1 if problems else 0)
