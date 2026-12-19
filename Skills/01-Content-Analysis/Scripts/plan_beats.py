#!/usr/bin/env python3
"""Suggest visual treatments for a clip from what is SAID (patterns in each sentence, with the sentences around it), as a starting list.

  plan_beats.py Projects/<id>/Analysis/transcript.json --start 120.0 --end 158.0 [--style Styles/<id>/style-config.json] [--out Work/S1-beats.json]

For every sentence it checks meaning patterns (growth, decline, founder, expansion, comparison, strategy change, market share, product launch, lesson,
a single striking figure), reads the numbers in that sentence AND its neighbours, and proposes: a treatment, the Remotion template, the data the template
needs, which of that data the speaker actually said (`found`), and what is `missing`. A beat with missing data is NOT drawable until the user or a cited
source supplies it. The agent keeps a beat only if the context supports it. If --style is given, beats are limited to the style's allowed kinds and cover.
Times in the output are relative to --start (the clip), as the plan expects.
"""
import argparse, json, re, sys
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("transcript"); ap.add_argument("--start", type=float, required=True); ap.add_argument("--end", type=float, required=True)
ap.add_argument("--style"); ap.add_argument("--out")
a = ap.parse_args()
segs = [s for s in json.load(open(a.transcript))["segments"] if s["end"] > a.start and s["start"] < a.end]
NUM = re.compile(r"(?P<cur>₹|rs\.?|usd|\$)?\s?(?P<n>\d[\d,]*(?:\.\d+)?)\s?(?P<u>%|percent|crore|crores|lakh|lakhs|million|billion|thousand|x\b|times)?", re.I)
YEAR = re.compile(r"\b(19|20)\d\d\b")
def nums(t):
    out = []
    for m in NUM.finditer(t):
        n = m.group("n").replace(",", ""); u = (m.group("u") or "").lower(); c = (m.group("cur") or "")
        if not (u or c) and not YEAR.fullmatch(n): 
            continue
        out.append({"text": m.group(0).strip(), "value": float(n), "unit": u or None, "currency": c or None, "is_year": bool(YEAR.fullmatch(n)) and not u})
    return out

P = [
 ("growth", r"\b(grew|growth|rose|increased|jumped|doubled|tripled|surged|climbed|reached|crossed|went up|up from|scaled)\b", "BarGrowth", "growth chart (bars from zero)", ["2+ dated values", "unit", "source"]),
 ("decline", r"\b(fell|dropped|declined|plunged|collapsed|shrank|lost|losses|went down|bankrupt|shut down|wiped out)\b", "BarGrowth", "decline chart (honest axis, no dramatic zoom)", ["2+ dated values", "unit", "source"]),
 ("founder", r"\b(founded|co-?founded|founder|started (?:the|a|his|her) (?:company|business|startup)|began|set up|launched (?:the|a) company)\b", "FounderCard", "founder photo, name, year", ["name", "role/company", "licensed photo with credit"]),
 ("expansion", r"\b(expanded|expansion|entered|opened (?:in|a)|launched in|moved to|went global|international(?:ly)?|overseas|new market)\b", "RouteMap", "route map of places", ["places with order", "lat/lon of each", "source"]),
 ("comparison", r"\b(vs\.?|versus|compared (?:to|with)|than|rival|competitor|competing|outsold|overtook|bigger than|smaller than)\b", "Comparison", "side-by-side bars", ["two labelled values", "the same unit", "source"]),
 ("strategy_change", r"\b(pivot(?:ed)?|changed (?:its|their|the) strategy|shifted|switched|new strategy|rebrand|restructur|moved away from|stopped selling)\b", "Timeline", "timeline of the change", ["2-6 dated milestones", "source"]),
 ("market_share", r"\b(market share|share of the market|controls? \d|captured|dominat|leader in|\d+ ?% of the market)\b", "Share", "share bar", ["parts that sum to <= 100", "labels", "source"]),
 ("product_launch", r"\b(launched|introduced|unveiled|released|rolled out)\b.{0,40}\b(product|app|phone|model|service|platform|range|version|brand)\b", "LogoCard", "company logo / product showcase", ["company name", "real logo or product asset with source"]),
 ("lesson", r"\b(the lesson|the takeaway|the key is|the rule|remember|the secret|what i learned|the mistake|here's the thing|principle)\b", "LessonCard", "highlighted typography of the speaker's sentence", ["the sentence, verbatim"]),
 ("model_explained", r"\b(makes? money|business model|revenue model|how it works|step one|first,|then,|finally,|pays? (?:for|per))\b", "Flow", "flow diagram of the mechanism", ["3-5 steps in the speaker's order"]),
]
beats = []
for i, s in enumerate(segs):
    text = s["text"].strip(); t0 = max(0.0, s["start"] - a.start); t1 = min(a.end, s["end"]) - a.start
    ctx = " ".join(x["text"] for x in segs[max(0, i - 1): i + 2])
    sn = nums(text); cn = nums(ctx)
    hit = False
    for kind, pat, tpl, label, needs in P:
        if re.search(pat, text, re.I):
            found = [n["text"] for n in cn]
            missing = list(needs)
            if tpl in ("BarGrowth", "Comparison", "Share", "Timeline"):
                vals = [n for n in cn if not n["is_year"]]
                years = [n for n in cn if n["is_year"]]
                if tpl == "BarGrowth" and len(vals) >= 2: missing = [m for m in missing if "values" not in m]
                if tpl == "Comparison" and len(vals) >= 2: missing = [m for m in missing if "values" not in m and "unit" not in m]
                if tpl == "Timeline" and len(years) >= 2: missing = [m for m in missing if "milestones" not in m]
                if tpl == "Share" and len(vals) >= 2: missing = [m for m in missing if "parts" not in m]
            if tpl == "LessonCard": missing = []
            if tpl == "BarGrowth" and len([n for n in cn if not n["is_year"]]) < 2 and sn:
                tpl, label = "NumberCard", "one figure as a number card (a chart needs 2+ values)"
                missing = ["unit and what it measures", "source"] if not sn[0]["unit"] else ["source"]
            beats.append({"start": round(t0, 2), "end": round(t1, 2), "text": text, "meaning": kind, "treatment": label, "template": tpl,
                          "found_in_speech": found, "missing_data": missing, "drawable_now": missing in ([], ["source"]),   # a source is the speaker's own words unless you cite another
                          "confidence": "medium" if (tpl in ("LessonCard", "Flow", "NumberCard") or found) else "low",
                          "note": "Confirm from context; the speaker's own words are the source unless you cite another."})
            hit = True; break
    if not hit and sn and any(n["unit"] in ("%", "percent", "crore", "crores", "lakh", "lakhs", "million", "billion", "x", "times") or n["currency"] for n in sn):
        beats.append({"start": round(t0, 2), "end": round(t1, 2), "text": text, "meaning": "striking_figure", "treatment": "one figure as a number card", "template": "NumberCard",
                      "found_in_speech": [n["text"] for n in sn], "missing_data": ["what it measures", "source"], "drawable_now": False, "confidence": "medium", "note": "A single number: a card, not a chart."})
# limit by the style
allowed_cover = 100
if a.style:
    st = json.load(open(a.style)); bl = st.get("broll", {})
    allowed_cover = bl.get("max_cover_pct", 100) if bl.get("enabled") else 0
    kinds = " ".join(bl.get("kinds", []))
    tpl_kind = {"BarGrowth": ["chart"], "NumberCard": ["number", "chart", "graphic"], "Comparison": ["comparison", "chart"], "Timeline": ["timeline"], "Share": ["share", "chart"], "Flow": ["flow", "diagram"],
                "LessonCard": ["lesson"], "FounderCard": ["photo", "founder"], "RouteMap": ["map"], "LogoCard": ["logo", "product", "stock"]}
    if bl.get("enabled"):
        beats = [b for b in beats if any(k in kinds for k in tpl_kind.get(b["template"], [])) or "graphic" in kinds]
    else:
        beats = []
    first, last = bl.get("first_seconds_clear", 0), bl.get("last_seconds_clear", 0); L = a.end - a.start
    beats = [b for b in beats if b["start"] >= first and b["end"] <= L - last + 0.01]
dur = a.end - a.start
cover = sum(min(5.0, b["end"] - b["start"] + 1.5) for b in beats)
res = {"clip_seconds": round(dur, 2), "style": Path(a.style).parent.name if a.style else None, "allowed_cover_pct": allowed_cover,
       "suggested_cover_pct": round(100 * cover / dur, 1) if dur else 0, "beats": beats,
       "reminder": "Suggestions only. Drop any beat whose data are not stated or sourced; keep the speaker on screen for emotional lines; never exceed the cover limit."}
out = json.dumps(res, indent=2)
if a.out: Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(out); print(f"{len(beats)} suggested beats (~{res['suggested_cover_pct']}% cover) -> {a.out}")
else: print(out)
