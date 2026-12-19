#!/usr/bin/env python3
"""List candidate shorts from a transcript, scored on what makes a clip work on its own. A shortlist for the agent to read, never a decision.

  find_moments.py Projects/<id>/Analysis/transcript.json [--min 20] [--max 60] [--top 12] [--pauses pauses.json] [--profile content-profile.json] [--out moments.json]

Candidates are windows of whole sentences, trimmed at pauses where known. Score (0-100) from heuristics:
  hook (first sentence has a number, a contrast, a question, a superlative or a surprise word, and is not a filler opener), self-contained (no leading
  "so/and/but/this/that/it/they" referring back; no "as I said"), payoff (a number, a lesson cue or a result near the end), density (words per second in a healthy
  range), numbers/entities, emotion words, a question at the start (podcast). Penalties: starts mid-thought, ends mid-sentence, long windows with no number
  or turn, pronoun-heavy starts, greetings/sponsor reads. Overlaps are removed (best kept).
Every candidate lists its reasons and warnings so the agent can judge. Speaker identity is NOT known here; the agent reads the transcript for who speaks.
"""
import argparse, json, re, sys
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("transcript"); ap.add_argument("--min", type=float, default=20); ap.add_argument("--max", type=float, default=60)
ap.add_argument("--top", type=int, default=12); ap.add_argument("--pauses"); ap.add_argument("--profile"); ap.add_argument("--out")
a = ap.parse_args()
segs = json.load(open(a.transcript))["segments"]
pauses = json.load(open(a.pauses))["pauses"] if a.pauses else []
mode = json.load(open(a.profile)).get("speaker_mode") if a.profile else None

NUM = re.compile(r"\d[\d,.]*\s?(%|percent|crore|lakh|million|billion|thousand|x\b|times)?|\b(19|20)\d\d\b", re.I)
SURPRISE = re.compile(r"\b(never|nobody|no one|everyone|most people|surpris|shock|mistake|secret|wrong|biggest|worst|best|only|fail|collaps|bankrupt|doubled|tripled|zero|lost|million|billion|crore)\b", re.I)
CONTRAST = re.compile(r"\b(but|however|instead|actually|yet|not .{1,25}, but|vs\.?|than)\b", re.I)
LESSON = re.compile(r"\b(lesson|takeaway|the key|the rule|remember|what i learned|that.s why|which is why|so the|the result|in the end|as a result)\b", re.I)
EMOTION = re.compile(r"\b(afraid|fear|cried|proud|hard|struggl|painful|dream|lost everything|sacrific|alone|worried|angry|grateful|heartbreak|exhaust)\b", re.I)
BACKREF = re.compile(r"^\s*(so|and|but|because|this|that|these|those|it|they|he|she|which|also|then|anyway|right|yeah|well|okay)\b", re.I)
BACKPHRASE = re.compile(r"\b(as i said|as i mentioned|like i said|earlier|last time|previous|we talked about|you asked|going back to)\b", re.I)
FILLER_OPEN = re.compile(r"^\s*(hi|hello|welcome|thank you|thanks|good morning|let me|so today|in this video|um+|uh+)\b", re.I)
SPONSOR = re.compile(r"\b(sponsor|promo code|use code|subscribe|link in the description|brought to you by|discount)\b", re.I)

def words(t): return len(re.findall(r"\w+", t))
cands = []
n = len(segs)
for i in range(n):
    for j in range(i, n):
        s0, e0 = segs[i]["start"], segs[j]["end"]; d = e0 - s0
        if d < a.min: continue
        if d > a.max: break
        text = " ".join(x["text"] for x in segs[i:j + 1]); first = segs[i]["text"]; last = segs[j]["text"].strip()
        sc, why, warn = 40.0, [], []
        if NUM.search(first) or SURPRISE.search(first) or first.strip().endswith("?"): sc += 12; why.append("opens with a number, surprise or question")
        elif CONTRAST.search(first): sc += 5; why.append("opens on a contrast")
        if FILLER_OPEN.search(first): sc -= 18; warn.append("opens with a greeting or filler")
        if BACKREF.search(first): sc -= 10; warn.append("starts mid-thought (begins with a connector/pronoun)")
        if BACKPHRASE.search(text): sc -= 12; warn.append("refers to something outside the clip")
        if SPONSOR.search(text): sc -= 40; warn.append("contains a sponsor/promo read")
        tail = " ".join(x["text"] for x in segs[max(i, j - 1):j + 1])
        if NUM.search(tail) or LESSON.search(tail): sc += 10; why.append("ends on a result or lesson")
        if not re.search(r"[.!?\"')]$", last): sc -= 8; warn.append("last sentence may be cut off")
        nn = len(NUM.findall(text)); sc += min(10, 3 * nn); 
        if nn: why.append(f"{nn} figure(s)")
        if CONTRAST.search(text): sc += 3
        em = len(EMOTION.findall(text)); sc += min(6, 2 * em)
        if em: why.append("emotional language")
        wps = words(text) / d
        if 2.0 <= wps <= 3.6: sc += 6; why.append("good speaking density")
        elif wps < 1.4: sc -= 8; warn.append("sparse speech")
        elif wps > 4.2: sc -= 4; warn.append("very dense: hard to caption")
        if mode == "podcast" and first.strip().endswith("?"): sc += 4
        if d > 45 and nn == 0 and not CONTRAST.search(text): sc -= 6; warn.append("long with no number or turn")
        if 25 <= d <= 45: sc += 4
        # trim to pauses if close
        st, en = s0, e0
        if pauses:
            before = [p["end"] for p in pauses if abs(p["end"] - s0) <= 0.8 and p["end"] <= segs[i]["start"] + 0.05]
            after = [p["start"] for p in pauses if abs(p["start"] - e0) <= 0.8 and p["start"] >= segs[j]["end"] - 0.05]
            st = max(before) if before else s0; en = min(after) if after else e0
        cands.append({"start": round(st, 2), "end": round(en, 2), "duration": round(en - st, 2), "score": round(max(0, min(100, sc)), 1), "hook": first.strip(),
                      "ends_with": last, "reasons": why, "warnings": warn, "transcript": text})
cands.sort(key=lambda c: -c["score"])
out, taken = [], []
for c in cands:
    if any(c["start"] < t1 and c["end"] > t0 for t0, t1 in taken): continue
    out.append(c); taken.append((c["start"], c["end"]))
    if len(out) >= a.top: break
out.sort(key=lambda c: c["start"])
res = {"method": "heuristic shortlist: read each in context before proposing it", "count": len(out), "candidates": out}
if a.out: Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(res, indent=2)); print(f"{len(out)} candidates -> {a.out}")
else: print(json.dumps(res, indent=2))
