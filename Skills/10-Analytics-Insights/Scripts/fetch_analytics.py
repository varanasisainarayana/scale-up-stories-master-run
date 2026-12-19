#!/usr/bin/env python3
"""Collect performance numbers for posts MasterRun published and append them as dated snapshots. NOT yet run against live accounts.

  fetch_analytics.py [--project P] [--deep]

YouTube: videos.list statistics (views, likes, comments); --deep adds the YouTube Analytics API (watch time, average view duration, subscribers gained;
2-3 days behind). Instagram: media insights for the metrics in Config analytics.instagram_metrics (names change between API versions; a metric Meta
rejects is skipped and noted, not fatal). Only posts with status `published` in Publishing-History are read. Snapshots go to Analytics/<Platform>/snapshots.jsonl.
Metrics a platform does not give are simply absent; they are never estimated.
"""
import argparse, datetime as dt, importlib.util, json, subprocess, sys, urllib.parse
from pathlib import Path
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / "Integrations/Tools"
spec = importlib.util.spec_from_file_location("mr", TOOLS / "mr.py"); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
sys.path.insert(0, str(HERE.parents[1] / "09-Scheduling-Publishing/Scripts"))
import adapters  # noqa: E402
ROOT = mr.ROOT
IG_DEFAULT = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions"]


def secret(n):
    r = subprocess.run([sys.executable, str(TOOLS / "mr.py"), "secret", "get", n], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f"secret {n} missing")
    return r.stdout.strip()


def jget(http, url, headers=None):
    st, _, body = http("GET", url, headers or {})
    try: return st, json.loads(body or b"{}")
    except Exception: return st, {}


def yt_token(acct, http):
    k = acct["auth"]["keychain"]
    form = urllib.parse.urlencode({"client_id": secret(k["client_id"]), "client_secret": secret(k["client_secret"]), "refresh_token": secret(k["refresh_token"]), "grant_type": "refresh_token"}).encode()
    st, _, b = http("POST", "https://oauth2.googleapis.com/token", {"Content-Type": "application/x-www-form-urlencoded"}, form)
    return json.loads(b)["access_token"]


def collect(http=adapters.real_http, project=None, deep=False, now=None):
    now = now or dt.datetime.now().astimezone()
    hp = ROOT / "Publishing/Publishing-History/history.jsonl"
    rows = [json.loads(x) for x in hp.read_text().splitlines() if x.strip()] if hp.exists() else []
    posts = [r for r in rows if r.get("status") == "published" and (not project or r.get("project") == project)]
    cfg = mr.settings().get("analytics", {}); ig_metrics = cfg.get("instagram_metrics", IG_DEFAULT); notes, written = [], 0
    for r in posts:
        acct = json.loads((ROOT / f"Publishing/Accounts/{r['account_id']}.json").read_text()); metrics = {}
        try:
            if r["platform"] == "youtube":
                tok = yt_token(acct, http); h = {"Authorization": f"Bearer {tok}"}
                st, j = jget(http, f"https://www.googleapis.com/youtube/v3/videos?part=statistics&id={r['post_id']}", h)
                s = (j.get("items") or [{}])[0].get("statistics", {})
                metrics = {k: int(v) for k, v in {"views": s.get("viewCount"), "likes": s.get("likeCount"), "comments": s.get("commentCount")}.items() if v is not None}
                if deep:
                    q = urllib.parse.urlencode({"ids": "channel==MINE", "startDate": r["actual_at"][:10], "endDate": now.date().isoformat(), "metrics": "views,estimatedMinutesWatched,averageViewDuration,subscribersGained,shares", "filters": f"video=={r['post_id']}"})
                    st, j = jget(http, f"https://youtubeanalytics.googleapis.com/v2/reports?{q}", h)
                    if j.get("rows"):
                        c = [x["name"] for x in j["columnHeaders"]]; v = dict(zip(c, j["rows"][0]))
                        metrics.update({"watch_minutes": v.get("estimatedMinutesWatched"), "avg_view_seconds": v.get("averageViewDuration"), "subscribers_gained": v.get("subscribersGained"), "shares": v.get("shares")})
                    else: notes.append(f"{r['task_id']}: no analytics rows yet (2-3 days behind)")
            else:
                tok = secret(acct["auth"]["keychain"]["access_token"]); ver = acct["auth"].get("api_version", "v21.0")
                url = f"https://graph.facebook.com/{ver}/{r['post_id']}/insights?metric={','.join(ig_metrics)}&access_token={urllib.parse.quote(tok)}"
                st, j = jget(http, url)
                if st != 200:                                      # a rejected metric name should not lose the rest: try them one by one
                    j = {"data": []}
                    for m_ in ig_metrics:
                        st1, j1 = jget(http, f"https://graph.facebook.com/{ver}/{r['post_id']}/insights?metric={m_}&access_token={urllib.parse.quote(tok)}")
                        if st1 == 200: j["data"] += j1.get("data", [])
                        else: notes.append(f"{r['task_id']}: Instagram rejected metric '{m_}'")
                metrics = {d["name"]: (d.get("values") or [{}])[0].get("value", d.get("total_value", {}).get("value")) for d in j.get("data", [])}
        except Exception as e:
            notes.append(f"{r['task_id']}: {type(e).__name__}: {e}"); continue
        if metrics:
            p = ROOT / "Analytics" / ("YouTube" if r["platform"] == "youtube" else "Instagram") / "snapshots.jsonl"; p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "a") as f: f.write(json.dumps({"at": now.isoformat(), "task_id": r["task_id"], "account_id": r["account_id"], "platform": r["platform"], "post_id": r["post_id"], "metrics": metrics}) + "\n")
            written += 1
    return {"posts": len(posts), "snapshots_written": written, "notes": notes}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--project"); ap.add_argument("--deep", action="store_true"); a = ap.parse_args()
    print(json.dumps(collect(project=a.project, deep=a.deep), indent=2))
