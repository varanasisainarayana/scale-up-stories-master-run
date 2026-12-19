#!/usr/bin/env python3
"""Publish what is due. Run by launchd every few minutes (see install_scheduler.py), or by hand.

  publish_runner.py [--live] [--project P] [--now ISO] [--once-task TASK_ID]

Default is a DRY RUN (nothing leaves the Mac). --live is only honoured when Config says publishing.dry_run_default is false or the
user passed --live on purpose. For every due task it requires: the video, distribution AND publishing approvals still valid
(unchanged since approval), the account's daily cap not reached, and a fresh claim in the duplicate ledger. After an upload may
have started and no confirmation came back, the task becomes `needs_check` and is never retried automatically.
Tasks overdue by more than publishing.grace_hours (default 6, e.g. the Mac was asleep) become `missed` and wait for the user.
"""
import argparse, datetime as dt, importlib.util, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / "Integrations/Tools"
spec = importlib.util.spec_from_file_location("mr", TOOLS / "mr.py"); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
sys.path.insert(0, str(HERE))
import adapters  # noqa: E402

ROOT = mr.ROOT
LEAD_MIN = {"youtube": 1440, "instagram": 0}      # YouTube supports native scheduling (upload early, publishAt); Instagram does not


def secret(name):
    r = subprocess.run([sys.executable, str(TOOLS / "mr.py"), "secret", "get", name], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f"secret {name} is not set")
    return r.stdout.strip()


def parse(ts): return dt.datetime.fromisoformat(ts)


def history(row):
    p = ROOT / "Publishing/Publishing-History/history.jsonl"; p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")


def published_today(account_id, now):
    p = ROOT / "Publishing/Publishing-History/history.jsonl"
    rows = [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    return [r for r in rows if r.get("account_id") == account_id and r.get("status") == "published" and r.get("actual_at", "")[:10] == now.date().isoformat()]


def run(live, project=None, now=None, only=None, http=None, sleep=None):
    cfg = mr.settings(); pub = cfg.get("publishing", {})
    if live and pub.get("dry_run_default", True):
        print("note: --live was given but Config publishing.dry_run_default is true, so this run stays a dry run. Set it to false in Config/local.json to go live.", file=sys.stderr)
        live = False
    now = now or dt.datetime.now().astimezone()
    out = []
    for sf in sorted((ROOT / "Publishing/Schedules").glob("*.json")):
        s = json.loads(sf.read_text())
        if project and s["project"] != project: continue
        pid = s["project"]; changed = False
        for t in s["tasks"]:
            if only and t["task_id"] != only: continue
            if t["status"] not in ("scheduled", "retry"): continue
            at = parse(t["publish_at"]); lead = dt.timedelta(minutes=LEAD_MIN.get(t["platform"], 0))
            if now < at - lead: continue
            if t["status"] == "retry" and t.get("retry_at") and now < parse(t["retry_at"]): continue
            if now - at > dt.timedelta(hours=pub.get("grace_hours", 6)):
                t["status"], t["error"] = "missed", f"overdue by more than {pub.get('grace_hours', 6)} h (Mac asleep or off?). Reschedule or cancel."; changed = True
                out.append((t["task_id"], "missed")); continue
            rid, aid = t["render_id"], t["account_id"]
            bad = [k for k, item in (("video", rid), ("distribution", t["task_id"]), ("publishing", t["task_id"])) if not mr.approval_valid(pid, k, item)[0]]
            if bad:
                t["status"], t["error"] = "blocked", f"approval missing or changed for: {', '.join(bad)}"; changed = True; out.append((t["task_id"], "blocked")); continue
            m = mr.load(pid); acct = json.loads((ROOT / f"Publishing/Accounts/{aid}.json").read_text())
            today = published_today(aid, now)
            cap = min(acct.get("daily_limit", 99), pub.get(f"{t['platform']}_daily_upload_cap", 99) if t["platform"] == "youtube" else 99)
            if len(today) >= cap:
                t["status"], t["error"] = "scheduled", f"daily limit {cap} reached for {aid}; waits until tomorrow"; at_next = at + dt.timedelta(days=1); t["publish_at"] = at_next.isoformat(); changed = True
                out.append((t["task_id"], "deferred")); continue
            ff = m["distribution"].get(t["task_id"], {}).get("final_file")   # the account's own copy (end card with its handle), when made
            video = mr.project_dir(pid) / (ff or m["renders"][rid]["file"])
            if not live:                                  # a dry run changes nothing: no status, no claim, no history
                try: adapters.DryRun().publish(t, m["distribution"][t["task_id"]]["metadata"], video, acct, now.isoformat()); out.append((t["task_id"], "dry-run: would publish"))
                except adapters.NotStarted as e: out.append((t["task_id"], f"dry-run: would fail ({e})"))
                continue
            a = adapters.YouTube(secret, http or adapters.real_http) if t["platform"] == "youtube" else adapters.Instagram(secret, http or adapters.real_http, sleep or __import__("time").sleep)
            if not mr.claim(t["task_id"]):
                t["status"], t["error"] = "needs_check", "already claimed earlier: check the platform before retrying"; changed = True; out.append((t["task_id"], "needs_check")); continue
            try:
                res = a.publish(t, m["distribution"][t["task_id"]]["metadata"], video, acct, now.isoformat())
                t.update(status="published", post_id=res["post_id"], post_url=res["url"], error=None)
                mr.log(f"published {t['task_id']} {res['url']}", project=pid)
                history({"task_id": t["task_id"], "project": pid, "render_id": rid, "account_id": aid, "platform": t["platform"], "scheduled_at": t["publish_at"], "actual_at": now.isoformat(),
                         "status": "published", "post_id": res["post_id"], "post_url": res["url"], "failure": None})
            except adapters.NotStarted as e:
                mr.claim(t["task_id"], release=True)
                t["attempts"] = t.get("attempts", 0) + 1
                retry = pub.get("retry", {"max": 2, "wait_minutes": 10})
                t["status"] = "retry" if t["attempts"] <= retry["max"] else "failed"
                t["retry_at"] = (now + dt.timedelta(minutes=retry["wait_minutes"])).isoformat(); t["error"] = str(e)
                history({"task_id": t["task_id"], "project": pid, "account_id": aid, "platform": t["platform"], "scheduled_at": t["publish_at"], "actual_at": now.isoformat(), "status": t["status"], "failure": str(e)})
            except Exception as e:                      # an upload may have started: never retry blindly
                t["status"], t["error"] = "needs_check", f"{type(e).__name__}: {e}"
                mr.log(f"needs_check {t['task_id']}: {e}", "error", pid)
                history({"task_id": t["task_id"], "project": pid, "account_id": aid, "platform": t["platform"], "scheduled_at": t["publish_at"], "actual_at": now.isoformat(), "status": "needs_check", "failure": str(e)})
            changed = True; out.append((t["task_id"], t["status"]))
        if changed: mr.write_json(sf, s)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--live", action="store_true"); ap.add_argument("--project"); ap.add_argument("--now"); ap.add_argument("--once-task")
    a = ap.parse_args()
    res = run(a.live, a.project, parse(a.now) if a.now else None, a.once_task)
    print(json.dumps({"live": a.live, "results": res}))
