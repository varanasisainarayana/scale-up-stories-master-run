#!/usr/bin/env python3
"""Build and manage the publishing schedule of a project. The schedule is a proposal until the user approves it (Gate 5).

  schedule.py build <project> --start "2026-12-20T09:00+05:30" [--spacing-minutes 180] [--per-account-per-day 2]
  schedule.py list [<project>]
  schedule.py cancel <project> <task_id>
  schedule.py reschedule <project> <task_id> <ISO time>

`build` turns the project's distribution plan into scheduled tasks, spacing posts per account, never above the account's daily limit, and records each
task for approval (kind `publishing`; the approval is bound to the task id, time and metadata). Changing a time later voids that task's approval.
"""
import argparse, datetime as dt, importlib.util, json, sys
from pathlib import Path
TOOLS = Path(__file__).resolve().parents[3] / "Integrations/Tools"
spec = importlib.util.spec_from_file_location("mr", TOOLS / "mr.py"); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
ROOT = mr.ROOT
path = lambda pid: ROOT / f"Publishing/Schedules/{pid}.json"

def load(pid): return json.loads(path(pid).read_text()) if path(pid).exists() else {"project": pid, "tasks": []}
def record(pid, t):
    m = mr.load(pid); m["tasks"][t["task_id"]] = {"task_id": t["task_id"], "publish_at": t["publish_at"], "render_id": t["render_id"], "account_id": t["account_id"],
        "metadata": m["distribution"].get(t["task_id"], {}).get("metadata", {}), "status": t["status"]}; mr.save(pid, m)

ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
b = sub.add_parser("build"); b.add_argument("project"); b.add_argument("--start", required=True); b.add_argument("--spacing-minutes", type=int, default=180); b.add_argument("--per-account-per-day", type=int); b.add_argument("--stagger-hours", type=float, default=24, help="minimum hours between posts of the SAME short on different accounts (default 24; 0 turns it off)")
l = sub.add_parser("list"); l.add_argument("project", nargs="?")
c = sub.add_parser("cancel"); c.add_argument("project"); c.add_argument("task")
r = sub.add_parser("reschedule"); r.add_argument("project"); r.add_argument("task"); r.add_argument("time")
a = ap.parse_args()
if a.cmd == "build":
    m = mr.load(a.project)
    if not m["distribution"]: sys.exit("no distribution plan: run Skills/08 distribution.py plan first")
    accounts = {f.stem: json.loads(f.read_text()) for f in (ROOT / "Publishing/Accounts").glob("*.json")}
    unapproved = [t for t in m["distribution"] if not mr.approval_valid(a.project, "distribution", t)[0]]
    if unapproved: sys.exit(f"{len(unapproved)} task(s) lack distribution approval (Gate 4), for example {unapproved[0]}. Approve the distribution plan first.")
    s = load(a.project); have = {t["task_id"] for t in s["tasks"]}
    t0 = dt.datetime.fromisoformat(a.start); per_acct = {}; new = []
    for tid, d in sorted(m["distribution"].items()):
        if tid in have: continue
        n = per_acct.get(d["account_id"], 0); per_acct[d["account_id"]] = n + 1
        limit = a.per_account_per_day or accounts.get(d["account_id"], {}).get("daily_limit", 2)
        day, slot = divmod(n, max(1, limit))
        when = t0 + dt.timedelta(days=day, minutes=slot * a.spacing_minutes)
        # the same clip must not appear on several accounts at once: keep a gap per short, and keep each account's own spacing
        short = (m["renders"].get(d["render_id"]) or {}).get("short", d["render_id"])
        taken = [dt.datetime.fromisoformat(x["publish_at"]) for x in s["tasks"] + new if x["account_id"] == d["account_id"] and x.get("status") != "cancelled"]
        others = [dt.datetime.fromisoformat(x["publish_at"]) for x in s["tasks"] + new if (m["renders"].get(x["render_id"]) or {}).get("short", x["render_id"]) == short and x["account_id"] != d["account_id"] and x.get("status") != "cancelled"]
        gap, step = dt.timedelta(hours=a.stagger_hours), dt.timedelta(minutes=a.spacing_minutes)
        for _ in range(500):
            if any(abs(when - o) < gap for o in others) or any(abs(when - o) < step for o in taken): when += step
            else: break
        new.append({"task_id": tid, "render_id": d["render_id"], "account_id": d["account_id"], "platform": d["platform"], "publish_at": when.isoformat(timespec="minutes"), "status": "scheduled", "attempts": 0})
    s["tasks"] += new; mr.write_json(path(a.project), s)
    for t in new: record(a.project, t)
    print(f"proposed {len(new)} task(s) (same short >= {a.stagger_hours:g} h apart across accounts). Show them to the user; nothing publishes until `mr.py approve {a.project} publishing --all`.")
elif a.cmd == "list":
    for f in sorted((ROOT / "Publishing/Schedules").glob("*.json")):
        s = json.loads(f.read_text())
        if a.project and s["project"] != a.project: continue
        for t in s["tasks"]: print(f"{s['project']} | {t['task_id']} | {t['publish_at']} | {t['status']}" + (f" | {t['error']}" if t.get("error") else ""))
else:
    s = load(a.project); t = next((x for x in s["tasks"] if x["task_id"] == a.task), None) or sys.exit("no such task")
    if a.cmd == "cancel": t["status"] = "cancelled"
    else: t["publish_at"] = dt.datetime.fromisoformat(a.time).isoformat(timespec="minutes"); t["status"] = "scheduled"; t.pop("error", None)
    mr.write_json(path(a.project), s); record(a.project, t); print(f"{a.task}: {t['status']} at {t['publish_at']}" + ("  (approval voided: ask again)" if a.cmd == "reschedule" else ""))
