#!/usr/bin/env python3
"""Transcribe a master video with whisper-cli into transcript.json (segments with start/end seconds).

  transcribe.py <video> <out_dir> [--engine auto|mlx|whisper-cpp] [--lang auto|en|te] [--model PATH] [--gap-pass SECONDS]

Engines: `mlx` = Whisper large-v3 on Apple silicon in MasterRun's own .venv (Skills/01-Content-Analysis/Scripts/whisper_mlx.py); it needs the model already
in the Hugging Face cache and never downloads 3 GB by itself. `whisper-cpp` = whisper-cli with the small model (fast, but cannot decode Telugu).
`auto` (default) uses mlx when it is ready, else whisper-cpp. Telugu-English audio is transcribed in English mode: the text is an English
rendering of the meaning (reliable for content, numbers and timing), not the exact words said.
Extracts 16 kHz mono audio with ffmpeg, then writes:
  <out_dir>/audio.wav, <out_dir>/transcript.json, <out_dir>/transcript.txt
transcript.json: {"source": ..., "duration": s, "language": ..., "segments": [{"id","start","end","text"}]}
Exit code 2 when a required tool or model is missing (run mr.py doctor).
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])


def settings():
    out = {}
    for f in ("Config/settings.json", "Config/local.json"):
        p = ROOT / f
        if p.exists():
            d = json.loads(p.read_text())
            for k, v in d.items():
                out[k] = {**out.get(k, {}), **v} if isinstance(v, dict) else v
    return out


def probe_duration(video: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(video)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def parse_ts(s: str) -> float:
    h, m, rest = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest.replace(",", "."))


MLX_REPO = "mlx-community/whisper-large-v3-mlx"
VENV_PY = ROOT / ".venv/bin/python"


def mlx_why():
    if not VENV_PY.is_file(): return "MasterRun's .venv is missing (python3 -m venv .venv && .venv/bin/pip install mlx-whisper==0.4.3)."
    if subprocess.run([str(VENV_PY), "-c", "import mlx_whisper"], capture_output=True).returncode: return "mlx_whisper is not installed in .venv (.venv/bin/pip install mlx-whisper==0.4.3)."
    hub = Path(os.environ.get("HF_HUB_CACHE") or Path(os.environ.get("HF_HOME") or Path.home() / ".cache/huggingface") / "hub")
    snaps = hub / f"models--{MLX_REPO.replace('/', '--')}/snapshots"
    if not (snaps.is_dir() and any((d / "weights.npz").is_file() for d in snaps.iterdir())): return f"the large-v3 model ({MLX_REPO}, about 3 GB) is not in the Hugging Face cache. Download it once, with the user's OK."
    return ""


def mlx_ready():
    return not mlx_why()


def run_mlx(video, out, wav, a):
    lang = "en" if a.lang == "auto" else a.lang
    tmp = out / "whisper_raw.json"
    cmd = [str(VENV_PY), str(Path(__file__).with_name("whisper_mlx.py")), str(wav), str(tmp), "--lang", lang, "--gap-pass", str(a.gap_pass)]
    r = subprocess.run(cmd, stderr=subprocess.PIPE, text=True, errors="replace")
    if r.returncode or not tmp.is_file():
        print(r.stderr[-1500:], file=sys.stderr); sys.exit(1)
    raw = json.loads(tmp.read_text()); segs = []
    for s_ in raw["segments"]:
        flags = [f for f, bad in (("loop", s_["compression_ratio"] > 2.4), ("low_confidence", s_["avg_logprob"] < -1.0 and s_["source"] == "main"), ("maybe_noise", s_["no_speech_prob"] > 0.6)) if bad]
        segs.append({"id": len(segs) + 1, "start": s_["start"], "end": s_["end"], "text": s_["text"], "source": s_["source"], **({"flags": flags} if flags else {})})
    note = None
    if lang == "en":
        note = ("Whisper large-v3 ran in English mode. For Telugu-English speech the text is an ENGLISH RENDERING of the meaning (good for content, figures and timing), "
                "not the exact words said and not Roman-script Telugu. Do NOT put this text on screen. Roman-script captions are made per short with Skills/06-Video-Editing/Scripts/caption_phrases.py (Telugu heard per phrase + this meaning, written out by the agent, reviewed by the owner). Figures here still need checking against the script or an on-screen source.")
    data = {"source": str(video), "duration": probe_duration(video), "language": lang, "model": "whisper-large-v3-mlx", "engine": "mlx", **({"note": note} if note else {}),
            "gaps_checked": raw["gaps_checked"], "gaps_recovered": raw["gaps_recovered"], "seconds": raw["seconds"], "segments": segs}
    (out / "transcript.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    (out / "transcript.txt").write_text("\n".join(f"[{s['start']:7.2f}-{s['end']:7.2f}] {s['text']}" for s in segs) + "\n")
    tmp.unlink()
    flagged = sum(1 for s in segs if s.get("flags"))
    print(f"{len(segs)} segments ({flagged} flagged), {data['duration']:.1f}s, engine mlx large-v3 ({raw['seconds']:.0f}s, {data['duration'] / max(raw['seconds'], 1):.1f}x real time), gaps recovered {raw['gaps_recovered']}/{raw['gaps_checked']} -> {out}/transcript.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out_dir")
    ap.add_argument("--lang", default="auto"); ap.add_argument("--model")
    ap.add_argument("--engine", choices=["auto", "mlx", "whisper-cpp"]); ap.add_argument("--gap-pass", type=float, default=1.5)
    a = ap.parse_args()
    video, out = Path(a.video), Path(a.out_dir)
    cfg = settings()
    engine = a.engine or cfg.get("transcription", {}).get("engine_choice", "auto")
    if engine == "auto": engine = "mlx" if mlx_ready() else "whisper-cpp"
    if engine == "mlx" and not mlx_ready():
        print("the mlx engine is not ready: " + mlx_why() + " Run: python3 Integrations/Tools/mr.py doctor", file=sys.stderr); sys.exit(2)
    model = Path(os.path.expanduser(a.model or cfg.get("transcription", {}).get("model_path", "")))
    if engine == "whisper-cpp" and (not shutil.which("whisper-cli") or not shutil.which("ffmpeg")):
        print("whisper-cli and ffmpeg are required (brew install whisper-cpp ffmpeg); run: python3 Integrations/Tools/mr.py doctor", file=sys.stderr); sys.exit(2)
    if engine == "whisper-cpp" and not model.is_file():
        print(f"whisper model not found: {model}. Set transcription.model_path in Config/local.json.", file=sys.stderr)
        sys.exit(2)
    if not video.is_file():
        print(f"video not found: {video}", file=sys.stderr); sys.exit(1)
    out.mkdir(parents=True, exist_ok=True)
    wav = out / "audio.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True)
    if engine == "mlx":
        return run_mlx(video, out, wav, a)

    def run_whisper(lang):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "w"
            cmd = ["whisper-cli", "-m", str(model), "-f", str(wav), "-l", lang, "-oj", "-of", str(base)]
            r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
            if r.returncode or not (base.with_suffix(".json")).exists():
                print(r.stderr[-800:], file=sys.stderr); sys.exit(1)
            raw = json.loads(base.with_suffix(".json").read_text(errors="replace"))
        out_segs = []
        for s_ in raw.get("transcription", []):
            t = s_["text"].strip()
            if t:
                out_segs.append({"id": len(out_segs) + 1, "start": round(s_["offsets"]["from"] / 1000, 3), "end": round(s_["offsets"]["to"] / 1000, 3), "text": t})
        return raw, out_segs

    def looks_like_junk(ss):
        """Looping output ('ల్ల్ల్ల్...', '• • •') from a model that cannot decode the language: very few distinct characters in long segments."""
        bad = sum(1 for x in ss if len(x["text"]) > 40 and len(set(x["text"].replace(" ", ""))) / len(x["text"].replace(" ", "")) < 0.12)
        return not ss or bad >= max(1, len(ss) // 2)

    note = None
    raw, segs = run_whisper(a.lang)
    if a.lang != "en" and looks_like_junk(segs):
        raw, segs = run_whisper("en")
        note = ("The speech model could not decode this audio in its own language (output was repetitive noise), so it was run in English mode. The text is an ENGLISH RENDERING of the meaning, "
                "not what was said word for word and not Roman-script Telugu. Use it to understand the content and for timing; write Roman-script Telugu-English captions from the audio or the script.")
        print("warning: " + note, file=sys.stderr)
    data = {"source": str(video), "duration": probe_duration(video), "language": raw.get("result", {}).get("language", a.lang), "model": model.name, **({"note": note} if note else {}), "segments": segs}
    (out / "transcript.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    (out / "transcript.txt").write_text("\n".join(f"[{s['start']:7.2f}-{s['end']:7.2f}] {s['text']}" for s in segs) + "\n")
    print(f"{len(segs)} segments, {data['duration']:.1f}s, language {data['language']} -> {out}/transcript.json")


if __name__ == "__main__":
    main()
