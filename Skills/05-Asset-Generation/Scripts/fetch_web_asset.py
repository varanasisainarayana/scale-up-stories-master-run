#!/usr/bin/env python3
"""Save one web picture for a beat, check it, and log where it came from. Needs the owner's per-project yes: `mr.py permission check <project> chrome-web`.

  fetch_web_asset.py image <image_url> --project ID --beat b07 --page <page_url_it_was_found_on> --what "Mitchell Marsh, Australia T20I captain"
  fetch_web_asset.py shot  <page_url>  --project ID --beat b03 --what "Claude pricing page" [--width 430 --height 932 --scale 3] [--wait 4]

image: downloads the file (the agent finds the URL with Claude in Chrome), refuses anything that is not a real image or is smaller than
--min-side px (default 700), converts WebP/AVIF/GIF to PNG, and writes Projects/<id>/Assets/broll/<beat>-<slug>.<ext>.
shot:  a page screenshot with headless Google Chrome at a phone-sized viewport (430 x 932 CSS px at 3x = 1290 x 2796), for "proof on a website" beats.
Every file is logged with the page URL and "editorial, owner-approved" (the owner chose to use web pictures as in their own edits; they approve the
B-roll list before rendering). Downloads land in their own folder and are opened only by Pillow to verify them; nothing downloaded is executed.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
MR = Path(__file__).resolve().parents[3] / "Integrations/Tools/mr.py"   # the tool itself, wherever the data root is
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "picture"


def gate(project):
    r = subprocess.run([sys.executable, str(MR), "permission", "check", project, "chrome-web"], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout.strip())


def log(project, what, source, path):
    subprocess.run([sys.executable, str(MR), "asset-log", project, "--name", what, "--source", source, "--licence", "editorial, owner-approved (web)", "--path", str(path)], check=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["image", "shot"]); ap.add_argument("url")
    ap.add_argument("--project", required=True); ap.add_argument("--beat", required=True); ap.add_argument("--what", required=True); ap.add_argument("--page", default="")
    ap.add_argument("--min-side", type=int, default=700); ap.add_argument("--width", type=int, default=430); ap.add_argument("--height", type=int, default=932)
    ap.add_argument("--scale", type=float, default=3); ap.add_argument("--wait", type=float, default=4)
    a = ap.parse_args()
    gate(a.project)
    if not a.url.startswith(("https://", "http://")): sys.exit("only http(s) URLs")
    out_dir = ROOT / "Projects" / a.project / "Assets/broll"; out_dir.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "dl"
        if a.mode == "image":
            req = urllib.request.Request(a.url, headers={"User-Agent": "Mozilla/5.0 (Macintosh) MasterRun"})
            with urllib.request.urlopen(req, timeout=40) as r, open(tmp, "wb") as f:
                n = 0
                while True:
                    b = r.read(1 << 16)
                    if not b: break
                    n += len(b)
                    if n > 40 << 20: sys.exit("refused: larger than 40 MB")
                    f.write(b)
        else:
            if not Path(CHROME).exists(): sys.exit("Google Chrome is not installed")
            prof = Path(td) / "profile"   # a throwaway profile: the owner's own Chrome profile and logins are never used
            subprocess.run([CHROME, "--headless=new", f"--user-data-dir={prof}", "--hide-scrollbars", f"--window-size={a.width},{a.height}",
                            f"--force-device-scale-factor={a.scale}", f"--virtual-time-budget={int(a.wait * 1000)}", f"--screenshot={tmp}.png", a.url],
                           capture_output=True, timeout=120)
            tmp = Path(f"{tmp}.png")
            if not tmp.is_file(): sys.exit("the page screenshot failed")
        try:
            im = Image.open(tmp); im.verify(); im = Image.open(tmp)
        except Exception as e:
            sys.exit(f"refused: not a readable image ({e})")
        if min(im.size) < a.min_side and a.mode == "image": sys.exit(f"refused: {im.size[0]}x{im.size[1]} is smaller than {a.min_side}px on the short side; find a bigger one")
        fmt = (im.format or "").upper()
        ext = {"JPEG": ".jpg", "PNG": ".png"}.get(fmt)
        out = out_dir / f"{a.beat}-{slug(a.what)}{ext or '.png'}"
        if ext: shutil.copyfile(tmp, out)
        else: im.convert("RGBA" if "A" in im.mode else "RGB").save(out, "PNG")
    log(a.project, a.what, a.page or a.url, out.relative_to(ROOT))
    print(f"{out}  ({im.size[0]}x{im.size[1]}, {fmt or 'converted'})")


if __name__ == "__main__":
    main()
