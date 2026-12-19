#!/usr/bin/env python3
"""Create a new style folder from Templates/style-template, so adding a style never touches the core workflow.

  scaffold_style.py "<Name>" [--number 04]    ->  Styles/Style-04-<Name>/ with prose files, config and empty asset folders
"""
import argparse, json, re, shutil, sys, os
from pathlib import Path
ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--number")
a = ap.parse_args()
nums = [int(m[1]) for d in (ROOT / "Styles").iterdir() if (m := re.match(r"Style-(\d+)-", d.name))]
n = int(a.number) if a.number else (max(nums, default=0) + 1)
sid = f"Style-{n:02d}-" + re.sub(r"[^A-Za-z0-9]+", "-", a.name).strip("-")
dst = ROOT / "Styles" / sid
if dst.exists(): sys.exit(f"{sid} already exists")
tpl = ROOT / "Templates/style-template"
dst.mkdir(parents=True)
for d in ("References", "Fonts", "Music", "Effects", "Templates"): (dst / d).mkdir(); (dst / d / ".gitkeep").touch()
for f in ("STYLE.md", "RULES.md", "EDITING_PROMPT.md"):
    (dst / f).write_text((tpl / f).read_text().replace("{{ID}}", sid).replace("{{NAME}}", a.name))
c = json.load(open(tpl / "style-config.json")); c["id"] = sid; c["name"] = a.name; c["version"] = 1
(dst / "style-config.json").write_text(json.dumps(c, indent=2) + "\n")
print(sid)
