#!/usr/bin/env python3
"""Render every approved short in every approved style once, skipping what is already rendered, then QA each render.

  render_batch.py <project> [--styles Style-01-ScaleUp-Master ...] [--shorts S1 S2] [--music FILE | --no-music] [--force] [--preview]

Per short and style: cut the clip (snapped to pauses; once per short), take Work/<short>-<style>-plan.json if the agent wrote one,
build the render id from the clip, plan and style bytes, and skip when that id is already `rendered` or `approved` with its file on disk.
Pauses between sentences are tightened where the style says so (Analysis/pauses.json), sound effects come from Assets/Audio/SFX, and music is chosen from
Assets/Audio/Music/catalog.json by the style's category unless --music/--no-music is given (the render still succeeds, silent, if no track qualifies; the summary says so).
Needs the shorts approved (and each style approved, unless --preview which labels renders `preview` and never counts as approved).
Records every render in manifest.json (file, hash inputs, QA result). Exit 1 if any render or its QA failed.
"""
import argparse, hashlib, importlib.util, json, subprocess, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[3] / "Integrations/Tools"
spec = importlib.util.spec_from_file_location("mr", TOOLS / "mr.py"); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
ROOT, S = mr.ROOT, mr.ROOT / "Skills"
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--styles", nargs="*"); ap.add_argument("--shorts", nargs="*")
ap.add_argument("--music", help="music file for every render; default: pick from the catalog by the style's category"); ap.add_argument("--no-music", action="store_true"); ap.add_argument("--force", action="store_true"); ap.add_argument("--preview", action="store_true")
ap.add_argument("--assigned", action="store_true", help="render only the (short, style) pairs the account assignments need (distribution.py assign)")
ap.add_argument("--end-handle", help="preview the end card with this handle (per-account copies are made by distribution.py finalize)")
ap.add_argument("--captions-from-rendering", action="store_true", help="allow captions taken from an English-rendering transcript (Telugu-English speech) when no written captions exist")
a = ap.parse_args()
pid = a.project; P = mr.project_dir(pid); m = mr.load(pid)
shorts = a.shorts or list(m["shorts"])
styles = a.styles or [s for s in sorted(p.name for p in (ROOT / "Styles").iterdir() if (p / "style-config.json").is_file()) if s in m["styles"]]
pairs = None
if a.assigned:                                    # one short per account: render only what the accounts will post
    dspec = importlib.util.spec_from_file_location("dist", S / "08-Content-Distribution/Scripts/distribution.py"); dist = importlib.util.module_from_spec(dspec)
    sys.argv = [sys.argv[0]]; dspec.loader.exec_module(dist)
    pairs = dist.needed_pairs(pid)
    if not pairs: sys.exit("no assignments: run distribution.py assign <project> first")
    shorts = sorted({x for x, _ in pairs}); styles = sorted({y for _, y in pairs})
    for st in styles:
        if st not in m["styles"]: subprocess.run([sys.executable, str(TOOLS / "mr.py"), "record", pid, "styles", st, "--json", "{}"], check=True, capture_output=True)
    m = mr.load(pid)
if not styles: sys.exit("no styles chosen. Record the chosen styles first: mr.py record <project> styles <Style-id> --json '{}'")
for s in shorts:
    ok, why = mr.approval_valid(pid, "shorts", s)
    if not ok: sys.exit(f"short {s} is not approved ({why}). Gate 1 comes first.")
if not a.preview:
    for st in styles:
        ok, why = mr.approval_valid(pid, "style", st)
        if not ok: sys.exit(f"style {st} is not approved ({why}). Gate 2 comes first (or use --preview).")
tr = P / "Analysis/transcript.json"
master = (m["inputs"].get("master_video") or {}).get("path")
if not master or not Path(master).is_file(): sys.exit(f"the master video is not recorded or missing ({master}); register it: mr.py set-input <project> master_video <file>")
pauses = P / "Analysis/pauses.json"
failed = 0
try: rendering = bool(json.load(open(tr)).get("note"))   # the transcript says it is only an English rendering of the speech
except Exception: rendering = False
if rendering and not a.captions_from_rendering:
    missing = [sid for sid in shorts if not (P / "Work" / f"{sid}-captions.resolved.json").is_file()]
    if missing: sys.exit(f"no written captions for {', '.join(missing)}. The transcript is only an English rendering of Telugu-English speech, so its words must not go on screen. "
                         "Run caption_phrases.py listen, write Work/<short>-captions.json, then caption_phrases.py check --resolved Work/<short>-captions.resolved.json (Skill 06). "
                         "Or pass --captions-from-rendering to accept English captions.")
for sid in shorts:
    sh = m["shorts"][sid]
    clip = P / "Extracted-Shorts" / f"{sid}.mp4"
    if not clip.is_file() or a.force:
        cmd = [sys.executable, str(S / "02-Shorts-Extraction/Scripts/cut_short.py"), master, str(sh["start"]), str(sh["end"]), str(clip)] + (["--snap", str(pauses)] if pauses.is_file() else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode: print(f"cut failed for {sid}: {r.stderr[-300:]}"); failed += 1; continue
        cut = json.loads(r.stdout.strip().splitlines()[-1]); mr_rec = {"clip": str(clip.relative_to(P)), "clip_start": cut["start"], "clip_end": cut["end"]}
        subprocess.run([sys.executable, str(TOOLS / "mr.py"), "record", pid, "shorts", sid, "--json", json.dumps(mr_rec)], check=True, capture_output=True)
        m = mr.load(pid)
    offset = m["shorts"][sid].get("clip_start", sh["start"])
    for st in styles:
        if pairs is not None and (sid, st) not in pairs: continue
        cfg = ROOT / "Styles" / st / "style-config.json"
        plan = P / "Work" / f"{sid}-{st}-plan.json"
        h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).is_file() else "none"
        music = None
        if not a.no_music:
            if a.music: music = a.music
            else:
                mc = json.load(open(cfg)).get("audio", {}).get("music", "none")
                if mc != "none":
                    sel = subprocess.run([sys.executable, str(S / "05-Asset-Generation/Scripts/select_music.py"), "--category", mc, "--seconds", str(sh["end"] - sh["start"]), "--account", ""], capture_output=True, text=True)
                    try: ch = json.loads(sel.stdout)["choices"]
                    except Exception: ch = []
                    if ch: music = ch[0]["file"]
                    else: print(f"note: no usable '{mc}' music in the catalog for {st}; rendering without music")
        capf = P / "Work" / f"{sid}-captions.resolved.json"
        rid = mr.sha(h(clip) + h(plan) + h(cfg) + (h(music) if music else "") + (h(capf) if capf.is_file() else "") + (a.end_handle or ""))[:8]
        rid = f"{sid}-{st}-{rid}"
        old = m["renders"].get(rid)
        if old and old.get("status") in ("rendered", "approved", "preview") and (P / old["file"]).is_file() and not a.force:
            print(f"skip {rid} (already rendered)"); continue
        out = P / "Styled-Videos" / f"{rid}.mp4"
        cmd = [sys.executable, str(S / "06-Video-Editing/Scripts/render_short.py"), "--clip", str(clip), "--style", str(cfg), "--out", str(out), "--render-id", rid,
               *(["--captions", str(capf)] if capf.is_file() else ["--transcript", str(tr)]), "--offset", str(offset)] + (["--end-handle", a.end_handle] if a.end_handle else []) + (["--plan", str(plan)] if plan.is_file() else []) + (["--music", music] if music else []) + (["--pauses", str(pauses)] if pauses.is_file() else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            print(f"render failed {rid}: {r.stderr[-400:]}"); failed += 1
            subprocess.run([sys.executable, str(TOOLS / "mr.py"), "record", pid, "renders", rid, "--json", json.dumps({"short": sid, "style": st, "status": "render_failed", "error": r.stderr[-300:]})], capture_output=True); continue
        try: expect = json.load(open(str(out) + ".meta.json"))["expected_seconds"]   # the renderer's own length after tightening pauses
        except Exception: expect = m["shorts"][sid].get("clip_end", sh["end"]) - offset
        q = subprocess.run([sys.executable, str(S / "07-Quality-Assurance/Scripts/qa_check.py"), str(out), "--style", str(cfg), "--expect-seconds", str(expect)], capture_output=True, text=True)
        try: qa = json.loads(q.stdout)
        except Exception: qa = {"ok": False, "checks": [{"check": "qa ran", "ok": False, "detail": q.stderr[-200:]}]}
        status = "preview" if a.preview else ("rendered" if qa["ok"] else "qa_failed")
        rec = {"short": sid, "style": st, "status": status, "file": str(out.relative_to(P)), "qa_ok": qa["ok"], "qa_failed": [c["check"] for c in qa["checks"] if not c["ok"]],
               "inputs": {"clip": h(clip), "plan": h(plan), "style": h(cfg), "captions": h(capf)}, "music": music}
        subprocess.run([sys.executable, str(TOOLS / "mr.py"), "record", pid, "renders", rid, "--json", json.dumps(rec)], check=True, capture_output=True)
        print(f"{status:<10} {rid}" + ("" if qa["ok"] else f"  QA failed: {rec['qa_failed']}"))
        if not qa["ok"]: failed += 1
sys.exit(1 if failed else 0)
