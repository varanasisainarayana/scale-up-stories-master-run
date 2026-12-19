#!/usr/bin/env python3
"""Build and validate the distribution plan: which approved render goes to which account, with its metadata.

  distribution.py plan <project>          writes Approvals/distribution-plan.json (tasks with empty metadata for the agent to fill) and prints the counts
  distribution.py validate <project>      checks every task's metadata against platform limits and the account's rules; exit 1 on problems
  distribution.py counts <project>        unique renders vs publishing tasks
  distribution.py finalize <project>      makes each task's account version: the render plus the style's end card with that account's handle
                                          (Final-Exports/<task>.mp4, recorded as `final_file`). Run it before Gate 4; publishing uploads final_file.

Task id = <render_id>@<account_id>. A render is only planned when its video approval is valid (Gate 3), only for accounts that the
style is mapped to (Publishing/Account-Style-Mapping/mapping.json) and that exist in Publishing/Accounts/. Existing metadata is kept on re-plan.
"""
import importlib.util, json, re, sys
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


def mapping():
    p = ROOT / "Publishing/Account-Style-Mapping/mapping.json"
    return json.loads(p.read_text())["mapping"] if p.exists() else {}


def plan(pid):
    m = mr.load(pid); acc, mp = accounts(), mapping()
    if not acc: sys.exit("no accounts configured: copy a template from Publishing/Accounts/templates/ (see SETUP_GUIDE.md)")
    if not mp: sys.exit("no style-to-account mapping: copy Publishing/Account-Style-Mapping/mapping.template.json to mapping.json")
    renders = {rid: r for rid, r in m["renders"].items() if r.get("status") in ("rendered", "approved") and mr.approval_valid(pid, "video", rid)[0]}
    if not renders: sys.exit("no approved renders yet (Gate 3). Approve videos first.")
    old = m["distribution"]; new = {}
    for rid, r in renders.items():
        for aid in mp.get(r["style"], []):
            if aid not in acc:
                print(f"warning: style {r['style']} is mapped to unknown account '{aid}'", file=sys.stderr); continue
            tid = f"{rid}@{aid}"
            new[tid] = {**{"render_id": rid, "account_id": aid, "platform": acc[aid]["platform"], "metadata": {}}, **old.get(tid, {})}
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
    # originality: one clip should reach each platform as genuinely different videos, never the same video or near-twins
    import sys as _s; _s.path.insert(0, str(ROOT / "Skills/04-Style-Management/Scripts"))
    from style_dims import dims, differing
    cfg = lambda st: json.loads((ROOT / "Styles" / st / "style-config.json").read_text())
    by_short = {}
    for tid, t in m["distribution"].items():
        r = m["renders"].get(t["render_id"], {})
        by_short.setdefault((r.get("short"), t["platform"]), []).append((tid, t, r.get("style")))
    for (short, plat), items in by_short.items():
        accts = {}
        for tid, t, st in items: accts.setdefault(t["account_id"], []).append((tid, st))
        for aid, lst in accts.items():
            if len(lst) > 1 and not all(m["distribution"][x[0]].get("allow_series") for x in lst):
                bad.append(f"{short}: {len(lst)} versions planned for account {aid} ({', '.join(x[0] for x in lst)}); one version per clip per account unless the user wants a series (set \"allow_series\": true on the tasks)")
        rend = {}
        for tid, t, st in items: rend.setdefault(t["render_id"], []).append(t["account_id"])
        for rid, al in rend.items():
            if len(set(al)) > 1: bad.append(f"{short}: the same video {rid} goes to {len(set(al))} {plat} accounts ({', '.join(sorted(set(al)))}); a short goes to one account per platform (with one house style, cut more shorts to fill more accounts)")
        sts = sorted({st for _, _, st in items if st})
        for i in range(len(sts)):
            for j in range(i + 1, len(sts)):
                d = differing(dims(cfg(sts[i])), dims(cfg(sts[j])))
                if d < 6: bad.append(f"{short}: {sts[i]} and {sts[j]} differ in only {d} structural dimensions; two {plat} versions of one clip need at least 6 (colour or font alone does not count)")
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
    if len(sys.argv) != 3 or sys.argv[1] not in ("plan", "validate", "counts", "finalize"): sys.exit(__doc__)
    {"plan": plan, "validate": validate, "counts": counts, "finalize": finalize}[sys.argv[1]](sys.argv[2])
