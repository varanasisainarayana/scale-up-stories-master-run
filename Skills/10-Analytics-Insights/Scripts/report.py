#!/usr/bin/env python3
"""Turn published posts and their latest snapshots into a Markdown report with honest, small-sample-aware insights.

  report.py [--project P] [--since YYYY-MM-DD] [--name weekly-2026-12-20]   ->  Analytics/Reports/<name>.md

Groups results by style, account, short and posting hour; lists best and worst posts; states recommendations as PROPOSALS (it never changes a style
or a schedule). A group with fewer than 3 posts is labelled low confidence, and no comparison is drawn from fewer than 2 posts per side.
"""
import argparse, collections, importlib.util, json, statistics, sys
from pathlib import Path
TOOLS = Path(__file__).resolve().parents[3] / "Integrations/Tools"
spec = importlib.util.spec_from_file_location("mr", TOOLS / "mr.py"); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
ROOT = mr.ROOT


def load_rows(project=None, since=None):
    hp = ROOT / "Publishing/Publishing-History/history.jsonl"
    hist = [json.loads(x) for x in hp.read_text().splitlines() if x.strip()] if hp.exists() else []
    snaps = {}
    for plat in ("YouTube", "Instagram"):
        p = ROOT / "Analytics" / plat / "snapshots.jsonl"
        if p.exists():
            for x in (json.loads(l) for l in p.read_text().splitlines() if l.strip()):
                if x["task_id"] not in snaps or x["at"] > snaps[x["task_id"]]["at"]: snaps[x["task_id"]] = x
    rows = []
    for h in hist:
        if h.get("status") != "published" or (project and h.get("project") != project) or (since and h["actual_at"][:10] < since): continue
        m = mr.load(h["project"]) if (ROOT / "Projects" / h["project"] / "manifest.json").exists() else {"renders": {}, "shorts": {}}
        rn = m["renders"].get(h.get("render_id"), {}); sh = m["shorts"].get(rn.get("short"), {})
        met = snaps.get(h["task_id"], {}).get("metrics", {})
        views = met.get("views") or 0
        rows.append({"task": h["task_id"], "account": h["account_id"], "platform": h["platform"], "style": rn.get("style", "?"), "short": rn.get("short", "?"), "hook": sh.get("hook", ""),
                     "hour": int(h["actual_at"][11:13]), "url": h.get("post_url", ""), "views": views, "likes": met.get("likes") or 0, "comments": met.get("comments") or 0,
                     "shares": met.get("shares") or 0, "has_data": bool(met), "avg_view_s": met.get("avg_view_seconds") or met.get("ig_reels_avg_watch_time")})
    return rows


def group(rows, key):
    g = collections.defaultdict(list)
    for r in rows: g[key(r)].append(r)
    return g


def table(rows, key, title):
    out = [f"### {title}", "", "| Group | Posts | Avg views | Avg likes | Like rate | Confidence |", "|---|---|---|---|---|---|"]
    for k, rs in sorted(group(rows, key).items(), key=lambda kv: -statistics.mean(x["views"] for x in kv[1])):
        v = statistics.mean(x["views"] for x in rs); l = statistics.mean(x["likes"] for x in rs); rate = (sum(x["likes"] for x in rs) / max(1, sum(x["views"] for x in rs)))
        out.append(f"| {k} | {len(rs)} | {v:,.0f} | {l:,.0f} | {rate:.1%} | {'low (under 3 posts)' if len(rs) < 3 else 'ok'} |")
    return out + [""]


def build(project=None, since=None):
    rows = load_rows(project, since)
    if not rows: return "# Performance report\n\nNo published posts yet, so there is nothing to report.\n"
    have = [r for r in rows if r["has_data"]]
    L = ["# Performance report", "", f"Posts: **{len(rows)}** published, **{len(have)}** with numbers collected." + ("" if len(have) == len(rows) else f" {len(rows) - len(have)} have no snapshot yet (run fetch_analytics.py; YouTube Analytics lags 2-3 days)."), ""]
    if not have: return "\n".join(L) + "\nNo numbers collected yet.\n"
    L += table(have, lambda r: r["style"], "By style") + table(have, lambda r: f"{r['account']} ({r['platform']})", "By account") + table(have, lambda r: r["short"], "By short")
    L += table(have, lambda r: f"{r['hour']:02d}:00", "By posting hour (local time of the Mac that posted)")
    best = sorted(have, key=lambda r: -r["views"])
    L += ["### Best and worst posts", ""] + [f"- {'Best' if i == 0 else 'Top'} {i + 1}: {r['views']:,} views, {r['task']} ({r['style']}), hook: \"{r['hook']}\" {r['url']}" for i, r in enumerate(best[:3])]
    L += [f"- Weakest: {r['views']:,} views, {r['task']} ({r['style']}), hook: \"{r['hook']}\"" for r in best[-2:] if len(have) > 3] + [""]
    L += ["### Proposals (you decide; nothing was changed)", ""]
    props = []
    gs = group(have, lambda r: r["style"]); ranked = sorted(((statistics.mean(x["views"] for x in v), k, len(v)) for k, v in gs.items() if len(v) >= 2), reverse=True)
    if len(ranked) >= 2 and ranked[-1][0] > 0:
        top, bot = ranked[0], ranked[-1]; ratio = top[0] / bot[0]
        props.append(f"{top[1]} averages {ratio:.1f}x the views of {bot[1]} ({top[2]} vs {bot[2]} posts)." + (" The gap is small; do not act on it yet." if ratio < 1.3 else " Consider giving it more of the schedule.") + (" Few posts: treat as a hint." if min(top[2], bot[2]) < 5 else ""))
    gh = group(have, lambda r: r["hour"] // 6); hr = sorted(((statistics.mean(x["views"] for x in v), k, len(v)) for k, v in gh.items() if len(v) >= 2), reverse=True)
    if len(hr) >= 2: props.append(f"Posts between {hr[0][1] * 6:02d}:00 and {hr[0][1] * 6 + 5:02d}:59 average the most views ({hr[0][0]:,.0f}, {hr[0][2]} posts).")
    props = props or ["Not enough posts per style or time slot yet to propose anything. Keep posting and check again."]
    L += [f"- {p}" for p in props] + ["", "_Numbers are what the platforms reported; nothing was estimated._", ""]
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--project"); ap.add_argument("--since"); ap.add_argument("--name"); a = ap.parse_args()
    md = build(a.project, a.since); name = a.name or f"report-{mr.now()[:10]}"
    out = ROOT / "Analytics/Reports" / f"{name}.md"; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(md); print(out)
