#!/usr/bin/env python3
"""Recommend styles for a clip, explain why, and pick a set of genuinely different variations.

  recommend_style.py --profile Projects/<id>/Analysis/content-profile.json [--segment 0] [--account Publishing/Accounts/ig-stories.json]
                     [--duration 38] [--assets graphics,broll,photos] [--prefer Style-xx ...] [--exclude Style-xx ...] [--count 3] [--analytics Analytics] [--json]

Scores every style on: content category (primary 5, secondary 2), tone (2 each, max 4), speaker mode (2), clip length inside the style's range (+2, else -3),
the account's preferred styles (+2), assets the style needs but you do not have (-3 each), the user's preferences (+3 / excluded -100) and, when the analytics folder
holds at least 3 published posts per style on that account, a small performance nudge (max +/-2, flagged low confidence). Then it chooses --count styles that each
differ from the others in at least 6 structural dimensions (colour and font do not count), so one clip becomes truly distinct videos.
The agent shows the ranking and reasons to the user, who approves or overrides: Gate 2.
"""
import argparse, json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from style_dims import dims, differing

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or HERE.parents[2])
ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True); ap.add_argument("--segment", type=int); ap.add_argument("--account"); ap.add_argument("--duration", type=float)
ap.add_argument("--assets", default="graphics,broll,photos"); ap.add_argument("--prefer", nargs="*", default=[]); ap.add_argument("--exclude", nargs="*", default=[])
ap.add_argument("--count", type=int, default=3); ap.add_argument("--analytics"); ap.add_argument("--json", action="store_true"); ap.add_argument("--min-diff", type=int, default=6)
a = ap.parse_args()
prof = json.load(open(a.profile))
cat, sec, tones = prof.get("primary"), prof.get("secondary", []), prof.get("tone", [])
mode = prof.get("speaker_mode", "presenter")
if a.segment is not None and prof.get("segments"):
    sg = prof["segments"][a.segment]; cat = sg.get("category", cat); tones = [sg["tone"]] if sg.get("tone") else tones
have = {x.strip() for x in a.assets.split(",") if x.strip()}
acct = json.load(open(a.account)) if a.account else {}
pref_acct = set(acct.get("preferred_styles", []))
styles = {p.name: json.load(open(p / "style-config.json")) for p in sorted((ROOT / "Styles").iterdir()) if (p / "style-config.json").is_file()}

perf = {}
if a.analytics and acct.get("account_id"):
    import collections, glob
    base = Path(a.analytics) if Path(a.analytics).is_absolute() else ROOT / a.analytics
    hist = {}
    hp = ROOT / "Publishing/Publishing-History/history.jsonl"
    if hp.is_file():
        for l in open(hp):
            if l.strip():
                r = json.loads(l)
                if r.get("status") == "published" and r.get("account_id") == acct["account_id"]: hist[r["task_id"]] = r
    latest = {}                                   # one number per post: its most recent snapshot
    for sp in glob.glob(str(base / "*/snapshots.jsonl")):
        for l in open(sp):
            if not l.strip(): continue
            r = json.loads(l)
            if r.get("task_id") in hist and "views" in (r.get("metrics") or {}) and (r["task_id"] not in latest or r["at"] > latest[r["task_id"]]["at"]): latest[r["task_id"]] = r
    rows = collections.defaultdict(list)
    for tid, r in latest.items():
        rows["-".join(hist[tid]["render_id"].split("-")[1:-1])].append(r["metrics"]["views"] or 0)
    means = {k: sum(v) / len(v) for k, v in rows.items() if len(v) >= 3}
    if len(means) >= 2:
        lo, hi = min(means.values()), max(means.values())
        for k, m in means.items(): perf[k] = (round(4 * (m - lo) / (hi - lo) - 2, 2) if hi > lo else 0.0, len(rows[k]))

res = []
for sid, c in styles.items():
    ft = c["fit"]; pts, why = 0.0, []
    if cat in ft["categories"]: pts += 5; why.append(f"suits {cat}")
    hit = [x for x in sec if x in ft["categories"]]
    if hit: pts += 2 * len(hit); why.append(f"also suits {', '.join(hit)}")
    th = [t for t in tones if t in ft["tones"]]
    if th: pts += min(4, 2 * len(th)); why.append(f"fits the {', '.join(th)} tone")
    if mode in ft["speaker_modes"]: pts += 2; why.append(f"made for {mode} content")
    else: pts -= 2; why.append(f"not made for {mode} content")
    if a.duration:
        lo, hi = ft["duration"]
        if lo <= a.duration <= hi: pts += 2; why.append(f"{a.duration:.0f}s is inside its {lo}-{hi}s range")
        else: pts -= 3; why.append(f"{a.duration:.0f}s is outside its {lo}-{hi}s range")
    if sid in pref_acct: pts += 2; why.append("preferred by this account")
    if sid in a.prefer: pts += 3; why.append("you preferred it")
    if sid in a.exclude: pts -= 100; why.append("you excluded it")
    miss = [n for n in ft.get("needs", []) if n not in have]
    if miss: pts -= 3 * len(miss); why.append(f"needs {', '.join(miss)} which you do not have")
    if sid in perf: pts += perf[sid][0]; why.append(f"on this account it performed {'above' if perf[sid][0] > 0 else 'below'} average ({perf[sid][1]} posts; low confidence)")
    res.append({"style": sid, "name": c["name"], "score": round(pts, 2), "why": why, "summary": ft["summary"]})
res.sort(key=lambda r: -r["score"])
chosen = []
for r in res:
    if r["score"] <= 0 or len(chosen) >= a.count: continue
    if all(differing(dims(styles[r["style"]]), dims(styles[c["style"]])) >= a.min_diff for c in chosen): chosen.append(r)
for r in res:
    r["in_variation_set"] = r in chosen
    if not r["in_variation_set"] and r["score"] > 0 and chosen:
        close = [c["style"] for c in chosen if differing(dims(styles[r["style"]]), dims(styles[c["style"]])) < a.min_diff]
        if close: r["why"].append(f"too similar to {close[0]} for the same clip")
out = {"category": cat, "tones": tones, "speaker_mode": mode, "ranking": res, "variation_set": [c["style"] for c in chosen],
       "note": "A recommendation, not a decision: the user approves or overrides every style (Gate 2)."}
if a.json: print(json.dumps(out, indent=2))
else:
    print(f"Clip: {cat} | tone: {', '.join(tones) or '-'} | {mode}")
    for r in res[:6]: print(f"{'*' if r['in_variation_set'] else ' '} {r['score']:>5}  {r['style']:<36} {'; '.join(r['why'])}")
    print("\nDistinct variation set (marked *):", ", ".join(out["variation_set"]) or "none scored above zero")
