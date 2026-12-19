#!/usr/bin/env python3
"""Roman-script (Tinglish) captions for a short, in two steps. The listening is done here; the writing is the agent's.

  caption_phrases.py listen --video MASTER --start S --end E --transcript Analysis/transcript.json --out Work/<short>-phrases.json
  caption_phrases.py check  --phrases Work/<short>-phrases.json --captions Work/<short>-captions.json [--review Work/<short>-captions-review.md] [--resolved Work/<short>-captions.resolved.json]

listen: cuts the short's audio, splits it into caption phrases at real pauses (at most 3.2 s each), and for every phrase records
  - `telugu`: what Whisper large-v3 heard in Telugu mode on just that window (rough, spelling errors, may loop or be empty; loops are trimmed and flagged),
  - `english`: the English rendering of the lines that overlap the phrase (meaning only).
  Times are the clip's own seconds (0 = start of the short). Runs under MasterRun's .venv (re-launches itself there).

The agent then writes Work/<short>-captions.json: {"phrases": [{"i": 0, "text": "...", "confidence": "high|medium|low"}, ...]}
(`start`/`end` may be given to override the heard phrase). Rules (Skills/06-Video-Editing/RULES.md "Captions"): write what the speaker SAYS in English
letters, keep English words English, follow the Telugu words and order, fix mishearings from the English meaning, never translate, never add words;
digits for numbers; when the Telugu is empty or looped rebuild from the English and its neighbours and mark confidence `low`.

check: validates that file, and writes a review sheet (time, caption, confidence, what was heard, meaning) for the owner to correct before render.
--resolved writes the final phrase list (start, end, text, confidence) that render_short.py takes with --captions; it splits each phrase into the style's word groups. Exit 1 on an error; warnings (low confidence, too fast to read) do not fail but are listed.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
MODEL = "mlx-community/whisper-large-v3-mlx"
SR = 16000
TELUGU = re.compile(r"[\u0C00-\u0C7F]")


def reexec_in_venv():
    try:
        import numpy, mlx_whisper  # noqa
        return
    except ImportError:
        py = ROOT / ".venv/bin/python"
        if not py.is_file() or os.environ.get("MR_REEXEC"):
            sys.exit("needs MasterRun's .venv with mlx-whisper (python3 -m venv .venv && .venv/bin/pip install mlx-whisper==0.4.3); run mr.py doctor")
        os.execve(str(py), [str(py), *sys.argv], {**os.environ, "MR_REEXEC": "1"})


def split_phrases(x, min_pause=0.18, short=0.7, longest=3.2):
    """Speech runs between real pauses (>= min_pause below the speech level), tiny runs merged forward, long ones cut at their quietest 10 ms."""
    import numpy as np
    hop = SR // 100
    n = len(x) // hop
    if n < 5: return []
    lev = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-9)
    loud = lev[lev > np.percentile(lev, 30)]
    ref = float(np.median(loud)) if len(loud) else float(np.median(lev))
    low = lev <= ref - 14
    pauses, i = [], 0
    while i < n:
        if low[i]:
            j = i
            while j < n and low[j]: j += 1
            if j - i >= int(min_pause * 100): pauses.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    dur, t, runs = n / 100, 0.0, []
    for ps, pe in pauses:
        if ps - t > 0.05: runs.append([t, ps])
        t = pe
    if dur - t > 0.05: runs.append([t, dur])
    merged = []
    for r in runs:
        if merged and (r[1] - r[0] < short or merged[-1][1] - merged[-1][0] < short) and r[1] - merged[-1][0] <= longest: merged[-1][1] = r[1]
        else: merged.append(r)
    out = []
    for s0, e0 in merged:
        while e0 - s0 > longest:
            lo, hi = int((s0 + 1.2) * 100), int(min(e0 - 0.8, s0 + longest - 0.2) * 100)
            if hi <= lo: break
            k = lo + int(np.argmin(lev[lo:hi])); out.append((s0, k / 100)); s0 = k / 100
        out.append((s0, e0))
    return [(round(a, 2), round(b, 2)) for a, b in out]


def trim_loop(text, min_repeat=3):
    """Whisper in a language it half-knows repeats one word. Keep the text up to the second repeat; say whether it looped."""
    w = text.split()
    for i in range(len(w) - min_repeat + 1):
        if all(w[i + k] == w[i] for k in range(min_repeat)): return " ".join(w[: i + 1]), True
    for n in (2, 3, 4):   # repeated short phrases
        for i in range(len(w) - n * 3 + 1):
            if all(w[i + k * n: i + k * n + n] == w[i: i + n] for k in range(3)): return " ".join(w[: i + n]), True
    return text, False


def listen(a):
    reexec_in_venv()
    import numpy as np, mlx_whisper, wave
    tr = json.loads(Path(a.transcript).read_text()) if a.transcript else {"segments": []}
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "a.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a.start), "-t", str(a.end - a.start), "-i", a.video, "-vn", "-ac", "1", "-ar", str(SR), str(wav)], check=True)
        w = wave.open(str(wav)); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    spans = split_phrases(x)
    out = []
    for i, (s, e) in enumerate(spans):
        print(f"listening {i + 1}/{len(spans)}", file=sys.stderr, flush=True)
        seg = x[max(0, int((s - 0.1) * SR)): int((e + 0.1) * SR)]
        te, looped = "", False
        if len(seg) >= 0.3 * SR:
            r = mlx_whisper.transcribe(seg, path_or_hf_repo=MODEL, language="te", task="transcribe", condition_on_previous_text=False, temperature=0.0,
                                       compression_ratio_threshold=None, logprob_threshold=None, sample_len=96, verbose=None)
            te, looped = trim_loop(" ".join(q["text"].strip() for q in r["segments"] if q["no_speech_prob"] < 0.6).strip())
        gs, ge = a.start + s, a.start + e
        en = " ".join(q["text"] for q in tr["segments"] if q["start"] < ge and q["end"] > gs)
        out.append({"i": i, "start": s, "end": e, "telugu": te, "telugu_looped": looped, "english": en})
    doc = {"video": a.video, "clip_start": a.start, "clip_end": a.end, "duration": round(a.end - a.start, 2),
           "note": "telugu = rough Whisper Telugu for this window only; english = meaning of the overlapping lines. Write what was SAID in English letters.", "phrases": out}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    empty = sum(1 for p in out if not p["telugu"]); lp = sum(1 for p in out if p["telugu_looped"])
    print(f"{len(out)} phrases ({empty} with no Telugu heard, {lp} looped) -> {a.out}")


def check(a):
    heard = json.loads(Path(a.phrases).read_text()); cap = json.loads(Path(a.captions).read_text())
    ph = {p["i"]: p for p in heard["phrases"]}; dur = heard["duration"]
    errs, warns, rows, last_end = [], [], [], 0.0
    items = cap["phrases"] if isinstance(cap, dict) else cap
    if not items: errs.append("no captions")
    seen = set()
    for n, c in enumerate(items):
        i = c.get("i"); src = ph.get(i) if i is not None else None
        if i is not None and src is None: errs.append(f"caption {n}: no phrase {i} in the phrases file")
        s, e = c.get("start", src["start"] if src else None), c.get("end", src["end"] if src else None)
        text = (c.get("text") or "").strip(); conf = c.get("confidence")
        tag = f"caption {n} (phrase {i})"
        if s is None or e is None: errs.append(f"{tag}: no start/end"); continue
        if not text: errs.append(f"{tag}: empty text"); continue
        if TELUGU.search(text): errs.append(f"{tag}: contains Telugu script; captions are written in English letters")
        if conf not in ("high", "medium", "low"): errs.append(f"{tag}: confidence must be high, medium or low")
        if not (0 <= s < e <= dur + 0.25): errs.append(f"{tag}: times {s}-{e} outside the short (0-{dur})")
        if s < last_end - 0.05: errs.append(f"{tag}: starts at {s} before the previous caption ends ({last_end})")
        last_end = max(last_end, e)
        words = len(text.split()); rate = words / max(0.1, e - s)
        if rate > 3.6: warns.append(f"{tag}: {words} words in {e - s:.1f}s ({rate:.1f}/s) is too fast to read; shorten or widen")
        if conf == "low": warns.append(f"{tag}: LOW confidence, the owner should check \"{text}\"")
        if i is not None: seen.add(i)
        rows.append((s, e, text, conf, src))
    for i, p in ph.items():
        if i not in seen and (p["telugu"] or p["english"]) and (p["end"] - p["start"]) >= 0.5: warns.append(f"phrase {i} ({p['start']}-{p['end']}s) has speech but no caption")
    if a.resolved and not errs:
        Path(a.resolved).write_text(json.dumps({"phrases": [{"start": s, "end": e, "text": t, "confidence": cf} for s, e, t, cf, _ in rows]}, ensure_ascii=False, indent=1))
    if a.review:
        L = ["# Caption review", "", "Correct any wrong word in the **Caption** column (edit `captions.json`, or tell the agent). Timing stays as measured. Check LOW and MEDIUM lines first.", "",
             "| Time | Caption | Confidence | Heard (rough Telugu) | Meaning |", "|---|---|---|---|---|"]
        for s, e, t, cf, src in rows:
            L.append(f"| {s:.1f}-{e:.1f} | {t} | {cf} | {(src or {}).get('telugu', '')} | {(src or {}).get('english', '')} |")
        Path(a.review).write_text("\n".join(L) + "\n")
    for w in warns: print("warning: " + w, file=sys.stderr)
    for e_ in errs: print("error: " + e_, file=sys.stderr)
    cnt = {k: sum(1 for r in rows if r[3] == k) for k in ("high", "medium", "low")}
    print(json.dumps({"ok": not errs, "captions": len(rows), "confidence": cnt, "warnings": len(warns), "errors": len(errs)}))
    sys.exit(1 if errs else 0)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("listen"); l.add_argument("--video", required=True); l.add_argument("--start", type=float, required=True); l.add_argument("--end", type=float, required=True)
    l.add_argument("--transcript"); l.add_argument("--out", required=True)
    c = sub.add_parser("check"); c.add_argument("--phrases", required=True); c.add_argument("--captions", required=True); c.add_argument("--review"); c.add_argument("--resolved")
    a = ap.parse_args(); {"listen": listen, "check": check}[a.cmd](a)


if __name__ == "__main__":
    main()
