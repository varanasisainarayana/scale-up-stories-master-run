#!/usr/bin/env python3
"""One short per account: assign, plan, validate and finalize the posts of one case study.

  distribution.py assign <project> [--accounts A B ...] [--set ACCOUNT=SHORT ...] [--clear]
        each account gets exactly ONE approved short from this case study (shorts are spread evenly, and on one platform the
        accounts get different shorts first); --set pins a choice; the result is Projects/<id>/Approvals/assignments.json
  distribution.py plan <project>          one publishing task per assigned account: the render of its short in ITS style (the
                                          account file's `style`); render those first with render_batch.py --assigned
  distribution.py validate <project>      metadata limits and account rules; one post per account; the same video on several accounts
                                          of one platform follows Config distribution.same_video_same_platform (allow | warn | refuse)
  distribution.py counts <project>        unique renders vs publishing tasks
  distribution.py finalize <project>      each task's own copy with the end card "Follow @<account handle>" (Final-Exports/), used by publishing

Task id = <render_id>@<account_id>. Styles belong to accounts (account_styles.py); a case study never posts several shorts or
several styles to one account.
"""
import argparse, importlib.util, json, re, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[3] / "Integrations/Tools"
spec = importlib.util.spec_from_file_location("mr", TOOLS / "mr.py"); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
ROOT = mr.ROOT
LIMITS = {"youtube": {"title": 100, "description": 5000, "tags_chars": 500}, "instagram": {"caption": 2200, "hashtags": 30}}


def accounts():
    out = {}
    for f in sorted((ROOT / "Publishing/Accounts").glob("*.json")):
        d = json.loads(f.read_text())
        out[d["account_id"]] = d
    return out


def settings():
    out = {}
    for f in ("Config/settings.json", "Config/local.json"):
        p = ROOT / f
        if p.exists():
            for k, v in json.loads(p.read_text()).items(): out[k] = {**out.get(k, {}), **v} if isinstance(v, dict) else v
    return out


def assignments_path(pid): return mr.project_dir(pid) / "Approvals/assignments.json"


def assign(pid, only=None, pins=None, clear=False):
    """One approved short per active account. Even spread; on each platform, different shorts before any repeats."""
    m = mr.load(pid); acc = {k: v for k, v in accounts().items() if v.get("active", True)}
    if only: acc = {k: v for k, v in acc.items() if k in only}
    shorts = [sid for sid in m["shorts"] if mr.approval_valid(pid, "shorts", sid)[0]]
    if not shorts: sys.exit("no approved shorts yet (Gate 1)")
    nostyle = [a for a, d in acc.items() if not d.get("style")]
    if nostyle: sys.exit(f"accounts without a style: {', '.join(nostyle)}. Set one: account_styles.py set <Style-id> <account>")
    old = {} if clear or not assignments_path(pid).is_file() else json.loads(assignments_path(pid).read_text())
    out, load_ = {}, {s: 0 for s in shorts}
    for aid, sid in {**{a: s for a, s in old.items() if a in acc and s in shorts}, **(pins or {})}.items():
        if sid not in shorts: sys.exit(f"{sid} is not an approved short")
        if aid not in acc: sys.exit(f"{aid} is not an active account")
        out[aid] = sid; load_[sid] += 1
    for plat in sorted({d["platform"] for d in acc.values()}):
        used = {out[a] for a in out if acc[a]["platform"] == plat}
        for aid in sorted(a for a, d in acc.items() if d["platform"] == plat and a not in out):
            fresh = [s for s in shorts if s not in used] or shorts
            sid = min(fresh, key=lambda s: (load_[s], shorts.index(s)))
            out[aid] = sid; load_[sid] += 1; used.add(sid)
    assignments_path(pid).parent.mkdir(parents=True, exist_ok=True)
    assignments_path(pid).write_text(json.dumps(dict(sorted(out.items())), indent=2))
    by = {}
    for aid, sid in out.items(): by.setdefault(sid, []).append(f"{aid} [{acc[aid].get('style')}]")
    for sid in shorts: print(f"{sid}: {len(by.get(sid, []))} account(s)  " + ", ".join(by.get(sid, [])))
    pairs = sorted({(sid, acc[a]["style"]) for a, sid in out.items()})
    print(json.dumps({"accounts": len(out), "renders_needed": len(pairs), "pairs": [f"{a} in {b}" for a, b in pairs]}))


def needed_pairs(pid):
    """(short, style) pairs the assignments need: what render_batch --assigned renders."""
    acc = accounts(); a = json.loads(assignments_path(pid).read_text()) if assignments_path(pid).is_file() else {}
    return sorted({(sid, acc[aid]["style"]) for aid, sid in a.items() if aid in acc})


def plan(pid):
    m = mr.load(pid); acc = accounts()
    if not acc: sys.exit("no accounts configured: copy a template from Publishing/Accounts/templates/ (see SETUP_GUIDE.md)")
    if not assignments_path(pid).is_file(): sys.exit("no assignments yet: distribution.py assign <project> (one short per account)")
    asg = json.loads(assignments_path(pid).read_text())
    renders = {rid: r for rid, r in m["renders"].items() if r.get("status") in ("rendered", "approved") and mr.approval_valid(pid, "video", rid)[0]}
    old = m["distribution"]; new = {}; missing = []
    for aid, sid in sorted(asg.items()):
        if aid not in acc: print(f"warning: assigned account '{aid}' no longer exists", file=sys.stderr); continue
        st = acc[aid].get("style")
        cand = [rid for rid, r in renders.items() if r.get("short") == sid and r.get("style") == st]
        if not cand: missing.append(f"{sid} in {st} (for {aid})"); continue
        rid = sorted(cand)[-1]; tid = f"{rid}@{aid}"
        new[tid] = {**{"render_id": rid, "account_id": aid, "platform": acc[aid]["platform"], "metadata": {}}, **old.get(tid, {})}
    if missing: sys.exit("no approved render for: " + "; ".join(sorted(set(missing))) + ". Render with render_batch.py <project> --assigned, then approve (Gate 3).")
    mm = mr.load(pid); mm["distribution"] = {k: v for k, v in new.items()}; mr.save(pid, mm)
    (mr.project_dir(pid) / "Approvals/distribution-plan.json").write_text(json.dumps(new, indent=2, ensure_ascii=False))
    counts(pid)


def counts(pid):
    d = mr.load(pid)["distribution"]
    print(json.dumps({"unique_renders": len({t["render_id"] for t in d.values()}), "publishing_tasks": len(d), "accounts": sorted({t["account_id"] for t in d.values()})}))


def validate(pid):
    m = mr.load(pid); acc = accounts(); bad = []
    seen = {}
    for tid, t in m["distribution"].items():
        a = acc.get(t["account_id"]); md = t.get("metadata", {}); P = lambda s: bad.append(f"{tid}: {s}")
        if not a: P("unknown account"); continue
        rules = a.get("caption_rules", {})
        if t["platform"] == "youtube":
            title, desc = md.get("title", ""), md.get("description", "")
            if not title: P("missing title")
            if len(title) > LIMITS["youtube"]["title"]: P(f"title is {len(title)} characters; limit {LIMITS['youtube']['title']}")
            if len(desc) > LIMITS["youtube"]["description"]: P("description too long")
            tags = re.findall(r"#\w+", desc + " " + title)
        else:
            cap = md.get("caption", "")
            if not cap: P("missing caption")
            if len(cap) > LIMITS["instagram"]["caption"]: P(f"caption is {len(cap)} characters; limit {LIMITS['instagram']['caption']}")
            tags = re.findall(r"#\w+", cap)
        if len(tags) > min(rules.get("max_hashtags", 30), LIMITS["instagram"]["hashtags"] if t["platform"] == "instagram" else 60): P(f"{len(tags)} hashtags; account allows {rules.get('max_hashtags')}")
        low = {x.lower() for x in tags}
        for n in rules.get("never_hashtags", []):
            if n.lower() in low: P(f"uses banned hashtag {n}")
        key = (t["account_id"], md.get("title") or md.get("caption"))
        if key[1] and key in seen: P(f"same text as {seen[key]} on the same account (duplicate-looking post)")
        seen[key] = tid
    # one post per account per case study; the same video on several accounts of one platform follows the owner's setting
    per_acct = {}
    for tid, t in m["distribution"].items(): per_acct.setdefault(t["account_id"], []).append(tid)
    for aid, lst in per_acct.items():
        if len(lst) > 1: bad.append(f"{aid}: {len(lst)} posts planned ({', '.join(lst)}); a case study posts ONE short per account")
    policy = settings().get("distribution", {}).get("same_video_same_platform", "warn")
    same = {}
    for tid, t in m["distribution"].items(): same.setdefault((t["render_id"], t["platform"]), []).append(t["account_id"])
    for (rid, plat), al in same.items():
        if len(al) > 1:
            msg = f"the same video {rid} goes to {len(al)} {plat} accounts ({', '.join(sorted(al))})"
            if policy == "refuse": bad.append(msg + "; Config distribution.same_video_same_platform is 'refuse'")
            elif policy == "warn": print("warning: " + msg + "; they are staggered by the schedule (>= 24 h apart)", file=sys.stderr)
    print(json.dumps({"ok": not bad, "tasks": len(m["distribution"]), "problems": bad}, indent=2)); sys.exit(1 if bad else 0)


def finalize(pid):
    """Per-account final file: the end card carries the account's handle, so each account gets its own copy of the render."""
    sys.path.insert(0, str(ROOT / "Skills/06-Video-Editing/Scripts")); import end_card as EC
    m = mr.load(pid); acc = accounts(); P = mr.project_dir(pid); made = 0
    for tid, t in m["distribution"].items():
        r = m["renders"][t["render_id"]]; style = json.loads((ROOT / "Styles" / r["style"] / "style-config.json").read_text())
        if not ((style.get("intro_outro", {}) or {}).get("end_card") or {}).get("on"): continue
        handle = acc.get(t["account_id"], {}).get("handle", "")
        if not handle: print(f"{tid}: account has no handle; no end card", file=sys.stderr); continue
        out = P / "Final-Exports" / f"{tid.replace('@', '__')}.mp4"; out.parent.mkdir(parents=True, exist_ok=True)
        if not out.is_file():
            EC.append(str(P / r["file"]), handle, str(out), style); made += 1
        t["final_file"] = str(out.relative_to(P))
    mr.save(pid, m); print(json.dumps({"final_files_made": made, "tasks": len(m["distribution"])}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["assign", "plan", "validate", "counts", "finalize"]); ap.add_argument("project")
    ap.add_argument("--accounts", nargs="*"); ap.add_argument("--set", nargs="*", default=[]); ap.add_argument("--clear", action="store_true")
    a = ap.parse_args()
    if a.cmd == "assign":
        pins = dict(x.split("=", 1) for x in a.set)
        assign(a.project, a.accounts, pins, a.clear)
    else:
        {"plan": plan, "validate": validate, "counts": counts, "finalize": finalize}[a.cmd](a.project)
