#!/usr/bin/env python3
"""First-pass business-content profile from a transcript: category, tone, speaker mode, facts (numbers with context) and entities.

  classify_content.py Projects/<id>/Analysis/transcript.json [--window 60] [--out Projects/<id>/Analysis/content-profile.draft.json]

A HEURISTIC DRAFT. It counts category cue-words per window and extracts every number with its surrounding words, so the agent starts from evidence,
not a blank page. The agent must read the context, correct the labels, and verify facts before anything is drawn (skill 01 writes the final
content-profile.json). Nothing here is ever treated as verified: every fact has "verified": false.
Categories and tones come from References/Business-Playbook/taxonomy.json.
"""
import argparse, collections, json, os, re, sys
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
TAX = json.load(open(ROOT / "References/Business-Playbook/taxonomy.json"))

CUES = {
 "business_case_study": ["case study", "strategy", "decision", "problem", "result", "approach", "executed", "how they", "what they did", "playbook"],
 "company_success_failure": ["collapsed", "bankrupt", "bankruptcy", "shut down", "failed", "failure", "went from", "turnaround", "downfall", "rise", "fall of", "insolvency", "biggest mistake", "success"],
 "startup_journey": ["startup", "first customer", "garage", "bootstrapped", "seed round", "ran out of money", "pivot", "early days", "mvp", "first employee", "launched in"],
 "business_model": ["makes money", "make money", "revenue model", "business model", "subscription", "margin", "unit economics", "pricing", "commission", "freemium", "per order", "cost structure"],
 "marketing_branding": ["campaign", "brand", "branding", "positioning", "advertis", "marketing", "customers think", "slogan", "packaging", "influencer", "loyalty"],
 "founder_story": ["founder", "co-founder", "ceo", "he grew up", "she grew up", "his father", "her father", "dropped out", "he started", "she started", "childhood", "his journey", "her journey"],
 "podcast_interview": ["welcome to", "my guest", "thank you for having", "tell me about", "you said", "what do you think", "great question", "joining us", "on the show"],
 "industry_analysis": ["industry", "market size", "market share", "competitors", "sector", "the market", "demand", "supply chain", "regulation", "growth rate", "cagr"],
 "financial_insight": ["revenue", "profit", "valuation", "crore", "lakh", "billion", "million", "ebitda", "cash flow", "funding", "stock", "ipo", "loss"],
 "business_lesson": ["lesson", "takeaway", "rule", "the mistake", "remember", "the key is", "the secret", "what i learned", "principle", "advice", "always", "never"],
 "business_fact": ["did you know", "most people don't", "surprising", "fun fact", "believe it or not", "turns out", "the biggest", "the largest", "only"],
 "corporate_history": ["founded in", "in 19", "in 20", "renamed", "acquired", "merged", "decades", "history", "originally", "years later", "was established"],
}
TONES = {
 "emotional": ["struggle", "cried", "lost everything", "family", "afraid", "fear", "hard", "pain", "dream", "heartbreak", "sacrifice", "alone", "hopeless"],
 "analytical": ["percent", "%", "ratio", "compared", "data", "numbers", "growth", "margin", "increase", "decrease", "average", "rate"],
 "instructional": ["step", "first,", "second,", "you should", "how to", "tip", "rule", "make sure", "start by", "avoid"],
 "investigative": ["hidden", "secret", "scandal", "controvers", "allegation", "alleged", "regulator", "investigation", "fraud", "audit", "what they didn't", "cover"],
 "conversational": ["you know", "i think", "right?", "yeah", "so basically", "i mean", "honestly", "kind of", "sort of"],
 "inspirational": ["never give up", "believe", "persisted", "turned around", "against all odds", "vision", "resilien", "built from", "dream big", "succeeded"],
}
NUM = re.compile(r"(?P<cur>₹|rs\.?|inr|usd|\$|us\$|eur|€|£)?\s?(?P<n>\d[\d,]*(?:\.\d+)?)\s?(?P<u>%|percent|per cent|crore|crores|lakh|lakhs|million|billion|trillion|thousand|k\b|x\b|times|years?|months?|days?|employees|customers|users|stores|outlets)?", re.I)
YEAR = re.compile(r"^(19|20)\d\d$")

ap = argparse.ArgumentParser(); ap.add_argument("transcript"); ap.add_argument("--window", type=float, default=60.0); ap.add_argument("--out")
a = ap.parse_args()
tr = json.load(open(a.transcript)); segs = tr["segments"]; dur = tr.get("duration") or segs[-1]["end"]
text_of = lambda ss: " ".join(s["text"] for s in ss).lower()
def score(table, text):
    return {k: sum(text.count(w) for w in ws) for k, ws in table.items()}

# per window labels
wins = []
t = 0.0
while t < dur:
    ss = [s for s in segs if s["start"] >= t and s["start"] < t + a.window]
    if ss:
        txt = text_of(ss); cs, ts = score(CUES, txt), score(TONES, txt)
        top = max(cs, key=cs.get) if any(cs.values()) else None
        tt = max(ts, key=ts.get) if any(ts.values()) else None
        wins.append({"start": round(ss[0]["start"], 2), "end": round(ss[-1]["end"], 2), "category": top, "tone": tt, "cues": {k: v for k, v in cs.items() if v}})
    t += a.window
whole = collections.Counter(); wt = collections.Counter()
for w in wins:
    for k, v in w["cues"].items(): whole[k] += v
alltxt = text_of(segs)
for k, v in score(TONES, alltxt).items(): wt[k] = v
questions = sum(1 for s in segs if s["text"].strip().endswith("?"))
turns = sum(1 for s in segs if re.match(r"^\s*(yeah|right|so|well|okay|exactly|absolutely)[,. ]", s["text"].lower()))
speaker_mode = "podcast" if (questions / max(1, len(segs)) > 0.18 or whole.get("podcast_interview", 0) >= 2) else "presenter"
ranked = [k for k, _ in whole.most_common() if k != "podcast_interview" or speaker_mode == "podcast"] or ["business_case_study"]
primary = ranked[0]; secondary = ranked[1:3]
if speaker_mode == "podcast" and "podcast_interview" not in [primary] + secondary: secondary = ["podcast_interview"] + secondary[:1]
tone = [k for k, _ in wt.most_common(2) if wt[k] > 0] or ["analytical"]

# facts: numbers with context and the nearest time
facts, fid = [], 0
for s in segs:
    for m in NUM.finditer(s["text"]):
        n_raw = m.group("n").replace(",", ""); u = (m.group("u") or "").lower(); cur = (m.group("cur") or "").lower()
        if not (u or cur) and not YEAR.match(n_raw): continue   # a bare number with no unit or currency is rarely a fact ("10 questions"); the agent can add it by hand
        fid += 1
        a0, b0 = max(0, m.start() - 60), min(len(s["text"]), m.end() + 60)
        facts.append({"id": f"F{fid}", "at": round(s["start"], 2), "text": s["text"][a0:b0].strip(), "value": float(n_raw), "unit": u or None, "currency": cur or None,
                      "kind": "year" if YEAR.match(n_raw) and not u else "stat", "source": "spoken", "verified": False})
caps = collections.Counter()
for s in segs:
    for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-zA-Z&]{2,}(?:\s[A-Z][a-zA-Z&]{2,})*)", s["text"]): caps[m.group(1)] += 1
stop = {"The", "This", "That", "They", "Then", "There", "And", "But", "Their", "Here", "What", "When", "Why", "How", "Most", "Your"}
names = [k for k, v in caps.most_common(15) if k not in stop]
profile = {"method": "heuristic draft: the agent must read the context, correct this and verify every fact", "title": Path(a.transcript).resolve().parent.parent.name,
           "primary": primary, "secondary": secondary, "tone": tone, "speaker_mode": speaker_mode,
           "entities": {"candidates": names, "note": "capitalised phrases; Whisper often garbles proper nouns, check spelling against the script"},
           "facts": facts, "segments": wins, "needs_confirmation": [n for n in names[:8]],
           "category_scores": dict(whole.most_common()), "tone_scores": dict(wt.most_common())}
out = json.dumps(profile, indent=2)
if a.out: Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(out); print(f"{primary} / {', '.join(secondary)} | {speaker_mode} | tone {', '.join(tone)} | {len(facts)} numbers found -> {a.out}")
else: print(out)
