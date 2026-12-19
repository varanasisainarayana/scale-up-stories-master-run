#!/usr/bin/env python3
"""Generate MasterRun's starter sound-effect set with FFmpeg only: original sounds, no third-party material, so no licence risk.

  make_sfx.py [--out Assets/Audio/SFX] [--force]

Writes 48 kHz stereo WAVs: whoosh_soft, whoosh_fast, impact_low, impact_hit, tick, pop, riser, swell, room_tone, and
SOURCES.json (each entry: made by MasterRun, CC0). They are *functional* effects, tuned to sit under speech; for a richer,
more cinematic palette replace them with licensed library sounds (same file names) and log the licence.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__import__("os").environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(ROOT / "Assets/Audio/SFX")); ap.add_argument("--force", action="store_true"); ap.add_argument("--test-music", action="store_true", help="also make a 20 s synthetic bed in Assets/Audio/Music/_test (for testing the mix only; not release music)")
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

def fx(name, graph, dur, post):
    f = out / f"{name}.wav"
    if f.exists() and not a.force:
        return
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    if post.startswith("["):   # several inputs: a complex graph
        cmd = ["ffmpeg", "-y", "-v", "error"] + graph + ["-filter_complex", f"{post},{fmt}[o]", "-map", "[o]", "-t", str(dur), str(f)]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error"] + graph + ["-t", str(dur), "-af", f"{post},{fmt}", str(f)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{name}: {r.stderr[-300:]}")
    # bring the loudest peak to a known level (-3 dBFS; -12 for the ambient bed), so the style's gain_db means the same for every effect
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    peak = float(re.search(r"max_volume: (-?[\d.]+) dB", m).group(1))
    tmp = f.with_suffix(".tmp.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-af", f"volume={(-12.0 if name == 'room_tone' else -3.0) - peak}dB", str(tmp)], check=True)
    tmp.replace(f)

N = lambda col="pink", amp=0.6: ["-f", "lavfi", "-i", f"anoisesrc=c={col}:a={amp}:r=48000"]
S = lambda f, amp=0.6: ["-f", "lavfi", "-i", f"sine=f={f}:r=48000"]
# whoosh: band-passed noise swelling up and fading out
fx("whoosh_soft", N("pink", 0.8), 0.7, "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.28:curve=qsin,afade=t=out:st=0.28:d=0.42:curve=exp,volume=0.55")
fx("whoosh_fast", N("white", 0.8), 0.38, "highpass=f=700,lowpass=f=9000,afade=t=in:d=0.12:curve=qsin,afade=t=out:st=0.12:d=0.26:curve=exp,volume=0.5")
# impact: low thump (decaying sine) + short noise burst
fx("impact_low", ["-f", "lavfi", "-i", "sine=f=52:r=48000", "-f", "lavfi", "-i", "anoisesrc=c=brown:a=0.8:r=48000"], 1.4,
   "[0:a]afade=t=out:st=0.05:d=1.3:curve=exp,volume=1.0[a];[1:a]lowpass=f=900,afade=t=out:st=0:d=0.5:curve=exp,volume=0.5[b];[a][b]amix=inputs=2:normalize=0")
fx("impact_hit", ["-f", "lavfi", "-i", "sine=f=90:r=48000", "-f", "lavfi", "-i", "anoisesrc=c=pink:a=0.9:r=48000"], 0.8,
   "[0:a]afade=t=out:st=0.02:d=0.7:curve=exp[a];[1:a]highpass=f=200,lowpass=f=4000,afade=t=out:st=0:d=0.22:curve=exp,volume=0.45[b];[a][b]amix=inputs=2:normalize=0")
fx("tick", S(2400), 0.09, "afade=t=out:d=0.09:curve=exp,volume=0.6")
fx("pop", S(680), 0.14, "afade=t=out:d=0.14:curve=exp,volume=0.7")
fx("riser", N("pink", 0.8), 2.0, "highpass=f=400,lowpass=f=7000,afade=t=in:d=2.0:curve=exp,volume=0.5")
fx("swell", ["-f", "lavfi", "-i", "sine=f=220:r=48000", "-f", "lavfi", "-i", "sine=f=330:r=48000"], 1.8,
   "[0:a][1:a]amix=inputs=2:normalize=0,lowpass=f=1200,afade=t=in:d=0.9:curve=qsin,afade=t=out:st=0.9:d=0.9:curve=qsin,volume=0.3")
fx("room_tone", N("brown", 0.4), 10, "lowpass=f=600,highpass=f=40,volume=0.35")
(out / "SOURCES.json").write_text(json.dumps({
    "made_by": "MasterRun make_sfx.py (FFmpeg synthesis)", "licence": "CC0 / public domain: free for any use, no credit required",
    "files": ["whoosh_soft", "whoosh_fast", "impact_low", "impact_hit", "tick", "pop", "riser", "swell", "room_tone"],
    "note": "Functional starter set. Replace with licensed library sounds of the same names for a richer palette, and log those licences."}, indent=2))
print(f"wrote {len(list(out.glob('*.wav')))} sounds to {out}")

if a.test_music:
    d = ROOT / "Assets/Audio/Music/_test"; d.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=130.8:r=48000", "-f", "lavfi", "-i", "sine=f=196:r=48000", "-f", "lavfi", "-i", "sine=f=261.6:r=48000",
                        "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:normalize=0,tremolo=f=0.25:d=0.5,lowpass=f=1500,volume=0.5,aformat=channel_layouts=stereo[o]", "-map", "[o]", "-t", "20", str(d / "test_bed.wav")], capture_output=True, text=True)
    print("test bed:", d / "test_bed.wav" if not r.returncode else r.stderr[-200:])
