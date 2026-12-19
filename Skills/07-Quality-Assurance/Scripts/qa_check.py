#!/usr/bin/env python3
"""Check one rendered video against its style and the quality settings. Prints JSON, exits 0 only if every check passes.

  qa_check.py <video.mp4> [--style style-config.json] [--expect-seconds N]

Checks: opens and has video+audio; size and fps match the style; duration (and matches --expect-seconds within 1 s);
loudness near the target; true peak under the ceiling; no clipping; no long black or frozen stretches; no silent audio.
These are technical checks only. Taste (pacing, caption look, hook) is for the user and the skill's review steps.
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--style"); ap.add_argument("--expect-seconds", type=float)
a = ap.parse_args()
cfg = {}
for f in ("Config/settings.json", "Config/local.json"):
    p = ROOT / f
    if p.exists():
        for k, v in json.loads(p.read_text()).items():
            cfg[k] = {**cfg.get(k, {}), **v} if isinstance(v, dict) else v
q = cfg.get("quality", {})
style = json.load(open(a.style)) if a.style else {}
checks, notes = [], []


def check(name, ok, detail):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})


r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", a.video], capture_output=True, text=True)
if r.returncode or not r.stdout.strip():
    check("opens", False, "ffprobe could not read the file"); print(json.dumps({"ok": False, "checks": checks}, indent=2)); sys.exit(1)
j = json.loads(r.stdout)
v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
au = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
dur = float(j["format"]["duration"])
check("has video and audio", bool(v and au), f"video={bool(v)} audio={bool(au)}")
if v:
    fmt = style.get("format", {})
    W, H = int(fmt.get("width", 1080)), int(fmt.get("height", 1920))
    check("size matches style", (int(v["width"]), int(v["height"])) == (W, H), f"{v['width']}x{v['height']} expected {W}x{H}")
    fps = eval(v["r_frame_rate"])
    check("frame rate matches style", abs(fps - float(fmt.get("fps", 30))) < 0.6, f"{fps:.2f} fps")
    check("pixel format plays everywhere", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt"))
check("duration sane", 3 <= dur <= float(cfg.get("shorts", {}).get("max_seconds", 60)) + 3, f"{dur:.2f}s")
if a.expect_seconds:
    check("duration matches the approved short", abs(dur - a.expect_seconds) <= 1.0, f"{dur:.2f}s vs {a.expect_seconds}s")
if au:
    lu = float(style.get("audio", {}).get("lufs", cfg.get("video", {}).get("audio_lufs", -14)))
    tp = float(style.get("audio", {}).get("true_peak_db", cfg.get("video", {}).get("true_peak_db", -1.5)))
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.video, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    jj = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    I, T = float(jj["input_i"]), float(jj["input_tp"])
    check("loudness near target", abs(I - lu) <= float(q.get("lufs_tolerance", 1.5)), f"{I:.1f} LUFS (target {lu})")
    check("true peak under ceiling", T <= tp + 0.3, f"{T:.1f} dBTP (ceiling {tp})")
    check("audio is not silent", I > -50, f"{I:.1f} LUFS")
    vol = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.video, "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    mx = re.search(r"max_volume: (-?[\d.]+) dB", vol)
    check("no clipping", not mx or float(mx[1]) < -0.05, f"max {mx[1] if mx else '?'} dB")
bl = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", f"blackdetect=d={q.get('max_black_seconds', 0.5)}:pix_th=0.05", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bl)
try:                                      # the style's end card ("Follow @handle") is black by design: ignore black and stillness inside it
    _m = json.load(open(a.video + ".meta.json")); end_from = _m["duration"] - 2.05 if _m.get("end_card") else None
except Exception:
    end_from = None
if end_from is not None:
    black = [b for b in black if float(b[0]) < end_from - 0.1]
check("no long black frames", not black, f"{len(black)} black stretch(es) {black[:3]}")
fz = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", f"freezedetect=n=-60dB:d={q.get('max_freeze_seconds', 1.0)}", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
frozen = re.findall(r"freeze_start: ([\d.]+)", fz)
try:                                      # a graphic (number card, chart) may hold still after it has animated in: that is by design, not a fault
    beats = [b for b in json.load(open(a.video + ".meta.json")).get("broll_beats", []) if b.get("kind") == "graphic"]
    frozen = [t for t in frozen if not any(b["start"] - 0.2 <= float(t) <= b["end"] + 0.2 for b in beats)]
except Exception:
    pass
if end_from is not None:
    frozen = [t for t in frozen if float(t) < end_from - 0.1]
check("no frozen picture", not frozen, f"{len(frozen)} frozen stretch(es) at {frozen[:3]}")
ok = all(c["ok"] for c in checks)
print(json.dumps({"ok": ok, "video": a.video, "duration": round(dur, 2), "checks": checks}, indent=2))
sys.exit(0 if ok else 1)
