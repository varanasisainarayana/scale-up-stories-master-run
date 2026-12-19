#!/usr/bin/env python3
"""Pick background music from the catalog by style category, licence, length, tempo and variety. Never invents a track.

  select_music.py --category corporate [--seconds 38] [--tone analytical] [--bpm 100] [--account ig-data] [--avoid-last 3] [--top 3] [--log-use <track> --render <id>]

Reads Assets/Audio/Music/catalog.json. Rejects: not commercial_ok, not instrumental, licence containing NC or ND, missing file, too short unless loopable.
Scores: tempo near --bpm, mood overlap with tone words, not used recently on this account (Assets/Audio/Music/usage.jsonl).
Exit 1 with a clear message when nothing qualifies (the renderer then renders without music; the agent tells the user what to add).
--log-use appends to the usage log after a track is actually used.
"""
import argparse, json, os, sys, time
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
M = ROOT / "Assets/Audio/Music"
ap = argparse.ArgumentParser(); ap.add_argument("--category"); ap.add_argument("--seconds", type=float, default=0); ap.add_argument("--tone", default=""); ap.add_argument("--bpm", type=float)
ap.add_argument("--account", default=""); ap.add_argument("--avoid-last", type=int, default=3); ap.add_argument("--top", type=int, default=3); ap.add_argument("--log-use"); ap.add_argument("--render")
a = ap.parse_args()
usage = M / "usage.jsonl"
if a.log_use:
    with open(usage, "a") as f: f.write(json.dumps({"track": a.log_use, "account": a.account, "render": a.render, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")
    print("logged"); sys.exit(0)
if not a.category: sys.exit("--category is required")
if a.category == "none": print(json.dumps({"ok": True, "choices": [], "note": "this style uses no music"})); sys.exit(0)
try: cat = json.load(open(M / "catalog.json"))["tracks"]
except Exception as e: sys.exit(f"cannot read the music catalog: {e}")
recent = []
if usage.is_file() and a.account:
    recent = [json.loads(l)["track"] for l in open(usage) if l.strip() and json.loads(l).get("account") == a.account][-a.avoid_last:]
rej, ok = [], []
tone = {w for w in a.tone.replace(",", " ").lower().split() if w}
for t in cat:
    if t.get("category") != a.category: continue
    lic = (t.get("licence") or "").upper().replace("-", " ")
    why = None
    if not t.get("commercial_ok"): why = "not cleared for commercial use"
    elif not t.get("instrumental", False): why = "not instrumental"
    elif " NC" in f" {lic}" or "NONCOMMERCIAL" in lic or " ND" in f" {lic}" or "NODERIV" in lic: why = f"licence '{t.get('licence')}' not usable (NC/ND)"
    elif not (M / t["file"]).is_file(): why = "file missing on disk"
    elif a.seconds and t.get("duration", 0) < a.seconds and not t.get("loopable"): why = f"{t.get('duration', 0):.0f}s is shorter than the clip and it does not loop"
    elif not t.get("licence") or not t.get("source_url") and t.get("source") != "ai": why = "licence or source not recorded"
    if why: rej.append({"track": t["file"], "why": why}); continue
    sc, reasons = 10.0, []
    if a.bpm and t.get("bpm"): d = abs(t["bpm"] - a.bpm); sc += max(0, 6 - d / 5); reasons.append(f"{t['bpm']} bpm")
    m = tone & {x.lower() for x in t.get("moods", [])}
    if m: sc += 3 * len(m); reasons.append("mood: " + ", ".join(sorted(m)))
    if t["file"] in recent: sc -= 8; reasons.append("used recently on this account")
    ok.append({"file": str(M / t["file"]), "track": t["file"], "title": t.get("title"), "score": round(sc, 1), "reasons": reasons, "attribution": t.get("attribution", ""), "licence": t.get("licence")})
ok.sort(key=lambda x: -x["score"])
res = {"ok": bool(ok), "category": a.category, "choices": ok[:a.top], "rejected": rej}
if not ok: res["note"] = f"No usable '{a.category}' track in the catalog. Add one (see Assets/Audio/Music/README.md) or render without music."
print(json.dumps(res, indent=2)); sys.exit(0 if ok else 1)
