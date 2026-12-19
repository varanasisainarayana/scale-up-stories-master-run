#!/usr/bin/env python3
"""Render one MasterRun business graphic with Remotion to an MP4 (or a PNG still), with data-integrity checks first.

  render_graphic.py NumberCard --props '{"title":"Sales growth","value":40,"suffix":"%","source":"Source: ..."}' --seconds 3.5 --out card.mp4
  render_graphic.py BarGrowth  --props props.json --style Styles/Style-01-ScaleUp-Master/style-config.json --out chart.mp4
  render_graphic.py RouteMap   --props '{...}' --geojson land.json --out map.mp4
  render_graphic.py FounderCard --props '{"name":"..","role":"..","credit":"Wikimedia Commons, CC BY-SA"}' --photo photo.jpg --out f.mp4
  render_graphic.py LogoCard   --props '{"name":"Acme"}' --logo logo.png --out logo.mp4
  ... --still 60 --out card.png          (a single frame, for a quick look)

Compositions: NumberCard BarGrowth Comparison Timeline Share Flow LessonCard FounderCard RouteMap LogoCard MockPage.
--props is inline JSON or a path to a JSON file. --style reads the style's `graphics` section (bg, fg, muted, accent, positive, negative, panel, serif)
as the theme, so a graphic matches its video. Refuses, with the reason, when a number would be unsourced, a chart would mislead (fewer than two
values, a negative bar, mixed units, parts above 100%), a photo has no credit, or an input is missing. Needs `npm install` in this folder; the first
render downloads Remotion's own browser (about 100-200 MB). Remotion needs a company licence for teams above 3 people (REMOTION_LICENSE_KEY): https://www.remotion.dev/license
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMPS = ["NumberCard", "BarGrowth", "Comparison", "Timeline", "Share", "Flow", "LessonCard", "FounderCard", "RouteMap", "LogoCard", "MockPage"]
NEEDS_SOURCE = {"NumberCard", "BarGrowth", "Comparison", "Timeline", "Share", "RouteMap", "MockPage"}


def check(comp: str, p: dict) -> list[str]:
    """Reasons this graphic must not be drawn. Empty list = fine."""
    bad = []
    if comp in NEEDS_SOURCE and not str(p.get("source", "")).strip():
        bad.append("`source` is required (say where the figures come from, or 'as stated by the speaker')")
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if comp == "NumberCard":
        if not num(p.get("value")): bad.append("`value` must be a number")
        if not str(p.get("title", "")).strip(): bad.append("`title` (what the number measures) is required")
    if comp == "BarGrowth":
        it = p.get("items", [])
        if len(it) < 2: bad.append("a chart needs at least 2 values (one value is a NumberCard)")
        if any(not num(i.get("value")) for i in it): bad.append("every item needs a numeric `value`")
        if any(num(i.get("value")) and i["value"] < 0 for i in it): bad.append("negative values are not drawn as bars; use a table or timeline")
        if not str(p.get("unit", "")).strip(): bad.append("`unit` is required (currency or %, with scale: 'Rs crore')")
        if p.get("tone") not in ("growth", "decline", "neutral"): bad.append("`tone` must be growth, decline or neutral")
        if len(it) > 8: bad.append("more than 8 bars is unreadable on a phone")
    if comp == "Comparison":
        if not (num(p.get("a", {}).get("value")) and num(p.get("b", {}).get("value"))): bad.append("`a` and `b` need numeric values")
        if not str(p.get("unit", "")).strip(): bad.append("`unit` is required, and both values must be in it")
    if comp == "Timeline":
        it = p.get("items", [])
        if not 2 <= len(it) <= 6: bad.append("a timeline needs 2 to 6 milestones")
        if any(not (i.get("date") and i.get("text")) for i in it): bad.append("every milestone needs a `date` and `text`")
    if comp == "Share":
        parts = p.get("parts", [])
        if not parts or any(not num(x.get("value")) or x["value"] < 0 for x in parts): bad.append("`parts` need non-negative numeric values")
        elif sum(x["value"] for x in parts) > 100.01: bad.append(f"parts add up to {sum(x['value'] for x in parts):g}%, above 100%")
    if comp == "Flow" and not 3 <= len(p.get("steps", [])) <= 5: bad.append("a flow needs 3 to 5 steps")
    if comp == "LessonCard" and not str(p.get("text", "")).strip(): bad.append("`text` (the speaker's sentence) is required")
    if comp == "FounderCard":
        if not str(p.get("credit", "")).strip(): bad.append("`credit` is required: who owns the photo and under what licence")
        if not p.get("name"): bad.append("`name` is required")
    if comp == "RouteMap":
        pl = p.get("places", [])
        if len(pl) < 2: bad.append("a route map needs at least 2 places")
        if any(not (num(x.get("lat")) and num(x.get("lon")) and -90 <= x["lat"] <= 90 and -180 <= x["lon"] <= 180) for x in pl): bad.append("every place needs a valid `lat` and `lon`")
    if comp == "LogoCard" and not p.get("name"): bad.append("`name` is required")
    return bad


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("composition", choices=COMPS); ap.add_argument("--props", default="{}"); ap.add_argument("--out", required=True)
    ap.add_argument("--style"); ap.add_argument("--seconds", type=float); ap.add_argument("--logo"); ap.add_argument("--photo"); ap.add_argument("--geojson")
    ap.add_argument("--still", type=int); ap.add_argument("--license-key", default=os.environ.get("REMOTION_LICENSE_KEY"))
    a = ap.parse_args()
    raw = a.props
    props = json.loads(Path(raw).read_text()) if Path(raw).is_file() else json.loads(raw)
    if a.logo: props.setdefault("logo", "_pending")
    if a.photo: props.setdefault("photo", "_pending")
    why = check(a.composition, props)
    if why:
        sys.exit("refused:\n  - " + "\n  - ".join(why))
    if not (HERE / "node_modules").is_dir():
        sys.exit("Remotion is not installed: run `npm install` in Integrations/Tools/remotion first.")
    if a.style:
        g = json.loads(Path(a.style).read_text()).get("graphics")
        if g: props["theme"] = {**g, **props.get("theme", {})}
    if props.get("subtitle"): props.setdefault("theme", {})["subtitle"] = props["subtitle"]   # house cards: small caps line under the title
    if a.seconds: props["seconds"] = a.seconds
    if "decimals" not in props:   # never round the user's figures: show as many decimals as the data has
        vals = [props.get("value")] + [i.get("value") for i in props.get("items", [])] + [props.get(k, {}).get("value") for k in ("a", "b")] + [x.get("value") for x in props.get("parts", [])]
        props["decimals"] = max([len(repr(float(v)).split(".")[1].rstrip("0")) if "." in repr(float(v)) else 0 for v in vals if isinstance(v, (int, float))] + [0])
    for key, arg in (("logo", a.logo), ("photo", a.photo)):
        if arg:
            src = Path(arg).expanduser()
            if not src.is_file(): sys.exit(f"{key} file not found: {src}")
            name = f"_{key}-{hashlib.sha256(src.read_bytes()).hexdigest()[:10]}{src.suffix.lower()}"
            shutil.copyfile(src, HERE / "public" / name); props[key] = name
    if a.geojson:
        props["geojson"] = json.loads(Path(a.geojson).read_text())
    out = Path(a.out).expanduser().resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        pf = Path(td) / "props.json"; pf.write_text(json.dumps(props))
        cmd = ["npx", "remotion", "still" if a.still is not None else "render", "src/index.ts", a.composition, str(out), f"--props={pf}"]
        if a.still is not None: cmd.append(f"--frame={a.still}")
        else: cmd += ["--codec=h264", "--crf=18"]
        if a.license_key: cmd.append(f"--license-key={a.license_key}")
        r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    if r.returncode: sys.exit((r.stderr or r.stdout)[-1200:])
    print(out)


if __name__ == "__main__":
    main()
