#!/usr/bin/env python3
"""Check an edit plan against its style's measured rhythm before rendering (the house style was measured from the owner's edits).

  plan_check.py <plan.json> --style Styles/<id>/style-config.json --duration <clip seconds> [--project ID]

Errors (exit 1): a file is missing; a beat is outside the clip; beats overlap; a real picture has no source chip; with --project, a picture
that is not in the project's asset log (every outside picture must be logged with its source).
Warnings: cut-away share outside the style's min/max (target shown); a picture beat longer than the style allows; a card outside its range;
the presenter away for more than 6 s; no title hook when the style uses one; no comments question cannot be checked here (say it in review).
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("plan"); ap.add_argument("--style", required=True); ap.add_argument("--duration", type=float, required=True); ap.add_argument("--project")
    a = ap.parse_args()
    plan, st = json.load(open(a.plan)), json.load(open(a.style))
    bl, ed, io = st.get("broll", {}), st.get("editing", {}), st.get("intro_outro", {})
    errs, warns = [], []
    logged = set()
    if a.project:
        p = ROOT / "Projects" / a.project / "Analysis/assets.json"
        if p.is_file(): logged = {str(Path(x.get("path") or "").name) for x in json.loads(p.read_text())}
    beats = sorted(plan.get("broll", []), key=lambda b: b["start"])
    for i, b in enumerate(beats):
        tag = f"beat {i} ({b['start']}-{b['end']}s)"
        f = Path(b["file"])
        if not f.is_file(): errs.append(f"{tag}: file missing {f}")
        if not (0 <= b["start"] < b["end"] <= a.duration + 0.05): errs.append(f"{tag}: outside the clip (0-{a.duration:.1f}s)")
        if i and b["start"] < beats[i - 1]["end"] - 0.02: errs.append(f"{tag}: overlaps the beat before")
        kind = b.get("kind", "footage"); ln = b["end"] - b["start"]
        labels = [k for k in ("chip", "stamp", "tag") if b.get(k)] + (["pill"] if isinstance(b.get("stamp"), dict) and b["stamp"].get("pill") else [])
        if st.get("minimal_overlays") and len(labels) > 1: warns.append(f"{tag}: {' + '.join(labels)} on one picture; the style shows one label (the renderer keeps only the stamp)")
        if kind == "footage" and not b.get("chip") and not b.get("stamp") and not b.get("ai") and not b.get("montage"):
            errs.append(f"{tag}: a real picture needs a label: a source chip (WHAT · WHERE/WHEN) or a stamp")
        if kind == "graphic":
            lo, hi = ed.get("card_seconds", [3, 7])
            if not lo - 0.6 <= ln <= hi + 0.5: warns.append(f"{tag}: card on screen {ln:.1f}s; the style uses {lo}-{hi}s")
        else:
            lo, hi = ed.get("broll_beat_seconds", [0.3, 3])
            if ln > hi + 0.5: warns.append(f"{tag}: picture on screen {ln:.1f}s; the style keeps pictures to {hi}s")
        if a.project and kind == "footage" and f.name not in logged: errs.append(f"{tag}: {f.name} is not in the asset log (mr.py asset-log with its source)")
    if st.get("minimal_overlays"):
        for pl in plan.get("pills", []):
            for lg in plan.get("logos", []):
                if pl["start"] < lg["end"] and pl["end"] > lg["start"]: warns.append(f"pill '{pl['text'][:20]}' and a logo plate are on the presenter together; the renderer drops the pill")
    cover = sum(b["end"] - b["start"] for b in beats) / max(0.1, a.duration) * 100
    lo, hi, tgt = bl.get("min_cover_pct", 0), bl.get("max_cover_pct", 100), bl.get("target_cover_pct")
    if not lo <= cover <= hi: warns.append(f"cut-aways cover {cover:.0f}% of the clip; the style keeps {lo}-{hi}%" + (f" (target {tgt}%)" if tgt else ""))
    gaps, t = [], 0.0
    for b in beats: gaps.append(b["start"] - t); t = max(t, b["end"])
    away = 0.0; run_ = 0.0; prev_end = None
    for b in beats:
        run_ = run_ + (b["end"] - b["start"]) if prev_end is not None and b["start"] - prev_end < 0.4 else (b["end"] - b["start"])
        if run_ > 6.5: away = max(away, run_)
        prev_end = b["end"]
    if away: warns.append(f"the presenter is away for {away:.1f}s in a row; come back at least every 6 s")
    if io.get("hook_mode") == "title" and not (plan.get("hook") or {}).get("text"): warns.append("no title hook; the style opens on a two-line title over the presenter")
    for w in warns: print("warning: " + w, file=sys.stderr)
    for e in errs: print("error: " + e, file=sys.stderr)
    print(json.dumps({"ok": not errs, "beats": len(beats), "cover_pct": round(cover, 1), "warnings": len(warns), "errors": len(errs)}))
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
