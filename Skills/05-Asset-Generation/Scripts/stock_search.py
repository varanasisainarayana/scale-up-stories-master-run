#!/usr/bin/env python3
"""Find and download licensed free stock (Pexels or Pixabay) and log its licence. NOT verified against the live APIs on this Mac.

  stock_search.py "<query>" --source pexels|pixabay [--kind video|photo] [--orientation portrait] [--min-seconds 3] [--dry-run]
                  [--project P-ID] [--out Assets/Stock-Footage]

API keys come from the Keychain via `mr.py secret get pexels:api-key` / `pixabay:api-key` (or env MR_SECRET_PEXELS_API_KEY).
--dry-run only lists candidates. A download is only made without --dry-run, and is logged with source URL and licence text
(Pexels and Pixabay licences allow commercial use without attribution; always re-read them on the site before relying on this).
Needs network. Without a key it stops and says how to add one.
"""
import argparse, json, os, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
MR = Path(__file__).resolve().parents[3] / "Integrations/Tools/mr.py"   # the tool itself, wherever the data root is
LIC = {"pexels": ("Pexels License", "https://www.pexels.com/license/"), "pixabay": ("Pixabay Content License", "https://pixabay.com/service/license-summary/")}
ap = argparse.ArgumentParser(); ap.add_argument("query"); ap.add_argument("--source", default="pexels", choices=list(LIC)); ap.add_argument("--kind", default="video", choices=["video", "photo"])
ap.add_argument("--orientation", default="portrait"); ap.add_argument("--min-seconds", type=float, default=3); ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--project"); ap.add_argument("--out", default=str(ROOT / "Assets/Stock-Footage")); ap.add_argument("--pick", type=int, default=0)
a = ap.parse_args()
if not a.project: sys.exit("name the project (--project): outside tools need the owner's permission per project")
perm = subprocess.run([sys.executable, str(MR), "permission", "check", a.project, "stock-api"], capture_output=True, text=True)
if perm.returncode: sys.exit(perm.stdout.strip())
key = subprocess.run([sys.executable, str(MR), "secret", "get", f"{a.source}:api-key"], capture_output=True, text=True)
if key.returncode:
    sys.exit(f"no {a.source} key. Get a free key at the {a.source} site, then run: python3 Integrations/Tools/mr.py secret set {a.source}:api-key")
k = key.stdout.strip()
def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "MasterRun/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
q = urllib.parse.quote(a.query)
cands = []
if a.source == "pexels":
    base = "videos/search" if a.kind == "video" else "v1/search"
    url = f"https://api.pexels.com/{'videos' if a.kind == 'video' else 'v1'}/search?query={q}&orientation={a.orientation}&per_page=10"
    d = get(url, {"Authorization": k})
    for it in d.get("videos" if a.kind == "video" else "photos", []):
        if a.kind == "video":
            files = sorted([f for f in it["video_files"] if f["file_type"] == "video/mp4"], key=lambda f: -f.get("height", 0))
            hd = next((f for f in files if f.get("height", 0) <= 1920), files[0] if files else None)
            if hd and it.get("duration", 0) >= a.min_seconds: cands.append({"id": it["id"], "page": it["url"], "download": hd["link"], "seconds": it["duration"], "by": it["user"]["name"]})
        else:
            cands.append({"id": it["id"], "page": it["url"], "download": it["src"]["large2x"], "by": it["photographer"]})
else:
    url = f"https://pixabay.com/api/{'videos/' if a.kind == 'video' else ''}?key={k}&q={q}&per_page=10" + ("&orientation=vertical" if a.kind == "photo" else "")
    d = get(url)
    for it in d.get("hits", []):
        if a.kind == "video":
            v = it["videos"].get("large") or it["videos"].get("medium")
            if v and v.get("url") and it.get("duration", 0) >= a.min_seconds: cands.append({"id": it["id"], "page": it["pageURL"], "download": v["url"], "seconds": it["duration"], "by": it["user"]})
        else:
            cands.append({"id": it["id"], "page": it["pageURL"], "download": it["largeImageURL"], "by": it["user"]})
if not cands: sys.exit("no usable result; try other words")
if a.dry_run:
    print(json.dumps(cands, indent=2)); sys.exit(0)
c = cands[min(a.pick, len(cands) - 1)]
ext = ".mp4" if a.kind == "video" else ".jpg"
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
dest = out / f"{a.source}-{c['id']}{ext}"
req = urllib.request.Request(c["download"], headers={"User-Agent": "MasterRun/1.0"})
with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f: f.write(r.read())
lic, lic_url = LIC[a.source]
if a.project:
    subprocess.run([sys.executable, str(MR), "asset-log", a.project, "--name", dest.name, "--source", c["page"], "--licence", f"{lic} ({lic_url}); by {c['by']}", "--path", str(dest)], check=True)
print(json.dumps({"file": str(dest), "page": c["page"], "licence": lic}))
