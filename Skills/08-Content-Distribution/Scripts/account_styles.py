#!/usr/bin/env python3
"""Which style each distribution account posts in. Each account has exactly ONE style (field `style` in Publishing/Accounts/<id>.json);
many accounts may share a style.

  account_styles.py list                                   accounts grouped by style
  account_styles.py set <Style-id> <account_id> ...        give these accounts this style
  account_styles.py set <Style-id> --all [--platform instagram|youtube]
"""
import argparse, json, os, sys
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
ACC = ROOT / "Publishing/Accounts"


def load():
    return {f: json.loads(f.read_text()) for f in sorted(ACC.glob("*.json"))}


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    s = sub.add_parser("set"); s.add_argument("style"); s.add_argument("accounts", nargs="*"); s.add_argument("--all", action="store_true"); s.add_argument("--platform")
    a = ap.parse_args(); accts = load()
    if a.cmd == "list":
        by = {}
        for d in accts.values(): by.setdefault(d.get("style") or "(no style)", []).append(f"{d['account_id']} ({d['platform']}{'' if d.get('active', True) else ', inactive'})")
        for st, lst in sorted(by.items()): print(f"{st}: {len(lst)} account(s)\n  " + "\n  ".join(lst))
        if not accts: print("no accounts in Publishing/Accounts/")
        return
    if not (ROOT / "Styles" / a.style / "style-config.json").is_file(): sys.exit(f"no style {a.style} in Styles/")
    ids = {d["account_id"] for d in accts.values()}
    if not a.all:
        bad = [x for x in a.accounts if x not in ids]
        if bad or not a.accounts: sys.exit(f"unknown or no accounts: {bad or 'name some, or --all'}")
    n = 0
    for f, d in accts.items():
        if (a.all and (not a.platform or d["platform"] == a.platform)) or d["account_id"] in a.accounts:
            d["style"] = a.style; d["preferred_styles"] = [a.style]; f.write_text(json.dumps(d, indent=2) + "\n"); n += 1
    print(f"{a.style}: set on {n} account(s)")


if __name__ == "__main__":
    main()
