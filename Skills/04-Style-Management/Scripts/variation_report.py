#!/usr/bin/env python3
"""Show how different the styles really are, and flag pairs that differ only in colour or font.

  variation_report.py [Styles/<id> ...]        (default: every style in Styles/)

Two styles count as *distinct* when they differ in at least MIN_DIMS of the structural dimensions below. Colour and font alone never count.
Prints a matrix of differing-dimension counts and exits 1 if any pair falls below the minimum.
"""
import itertools, json, os, sys
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
MIN_DIMS = 5

sys.path.insert(0, str(Path(__file__).resolve().parent))
from style_dims import dims

paths = [Path(x) for x in sys.argv[1:]] or sorted(p for p in (ROOT / "Styles").iterdir() if (p / "style-config.json").is_file())
cfg = {p.name: json.load(open(p / "style-config.json")) for p in paths}
D = {k: dims(v) for k, v in cfg.items()}
names = list(D)
bad = []
print(f"{'':36}" + "".join(f"{n.split('-')[1]:>4}" for n in names))
for a in names:
    row = []
    for b in names:
        n = sum(D[a][k] != D[b][k] for k in D[a]) if a != b else 0
        row.append(f"{n:>4}" if a != b else "   -")
        if a != b and a < b and n < MIN_DIMS: bad.append((a, b, n))
    print(f"{a[:35]:36}" + "".join(row))
print(f"\n{len(D[names[0]])} structural dimensions compared; two styles must differ in at least {MIN_DIMS}.")
for a, b, n in bad: print(f"TOO SIMILAR: {a} vs {b}: only {n} differing dimensions")
sys.exit(1 if bad else 0)
