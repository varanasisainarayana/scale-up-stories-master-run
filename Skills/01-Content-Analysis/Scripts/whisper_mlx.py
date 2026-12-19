#!/usr/bin/env python3
"""Run Whisper large-v3 (MLX, Apple silicon) on a 16 kHz mono wav. Runs under MasterRun's own .venv, called by transcribe.py.

  .venv/bin/python whisper_mlx.py <audio.wav> <out.json> --lang en|te [--model REPO] [--start S --end E]

Writes {"language", "model", "seconds", "segments": [{"start","end","text","avg_logprob","no_speech_prob","compression_ratio"}]}.
condition_on_previous_text is off: on long Telugu audio it is what makes the model loop on one phrase.
Progress goes to stderr as a percentage line so a long run can be watched.
"""
import argparse, json, sys, time, types

DEFAULT_MODEL = "mlx-community/whisper-large-v3-mlx"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--lang", default="en"); ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--start", type=float); ap.add_argument("--end", type=float)
    ap.add_argument("--gap-pass", type=float, default=0, metavar="SECONDS", help="re-listen to every hole between lines of at least this length (0 = off)")
    a = ap.parse_args()
    import mlx_whisper
    mod = sys.modules["mlx_whisper.transcribe"]
    last = [-1]

    class Bar:
        def __init__(self, total=0, **_): self.total, self.n = max(1, total), 0
        def __enter__(self): return self
        def __exit__(self, *_): return False
        def update(self, k):
            self.n += k; pct = int(100 * min(1.0, self.n / self.total))
            if pct != last[0] and pct % 5 == 0: last[0] = pct; print(f"progress {pct}%", file=sys.stderr, flush=True)

    mod.tqdm = types.SimpleNamespace(tqdm=lambda **k: Bar(**k))
    kw = {}
    if a.start is not None and a.end is not None: kw["clip_timestamps"] = [a.start, a.end]
    t0 = time.time()
    res = mlx_whisper.transcribe(a.audio, path_or_hf_repo=a.model, language=a.lang, task="transcribe",
                                 condition_on_previous_text=False, verbose=None, **kw)
    segs = [{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip(),
             "avg_logprob": round(s["avg_logprob"], 3), "no_speech_prob": round(s["no_speech_prob"], 3),
             "compression_ratio": round(s["compression_ratio"], 2)} for s in res["segments"] if s["text"].strip()]
    for x in segs: x["source"] = "main"
    gaps_checked = recovered = 0
    if a.gap_pass > 0 and "clip_timestamps" not in kw:
        import wave, numpy as np
        w = wave.open(a.audio); sr = w.getframerate(); pcm = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        dur = len(pcm) / sr
        spans = sorted((x["start"], x["end"]) for x in segs); edges = [(0.0, 0.0)] + spans + [(dur, dur)]
        gaps = [(edges[i][1], edges[i + 1][0]) for i in range(len(edges) - 1) if edges[i + 1][0] - edges[i][1] >= a.gap_pass]
        for n, (gs, ge) in enumerate(gaps):
            cs, ce = max(0.0, gs - 0.3), min(dur, ge + 0.3); gaps_checked += 1
            print(f"gap {n + 1}/{len(gaps)}", file=sys.stderr, flush=True)
            r = mlx_whisper.transcribe(pcm[int(cs * sr):int(ce * sr)], path_or_hf_repo=a.model, language=a.lang, task="transcribe",
                                       condition_on_previous_text=False, verbose=None)
            text = " ".join(q["text"].strip() for q in r["segments"] if q["no_speech_prob"] < 0.6 and q["avg_logprob"] > -1.0 and q["compression_ratio"] < 2.4).strip()
            if len(text) > 3:
                segs.append({"start": round(gs, 2), "end": round(ge, 2), "text": text, "avg_logprob": 0, "no_speech_prob": 0, "compression_ratio": 0, "source": "gap"}); recovered += 1
        segs.sort(key=lambda x: x["start"])
    json.dump({"language": a.lang, "model": a.model, "seconds": round(time.time() - t0, 1), "gaps_checked": gaps_checked, "gaps_recovered": recovered, "segments": segs},
              open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"{len(segs)} segments in {time.time() - t0:.0f}s", file=sys.stderr)


if __name__ == "__main__":
    main()
