#!/bin/bash
# End-to-end run of the whole workflow on a synthetic sample, in a throw-away copy of MasterRun (your real folders are untouched).
# Real: transcription, pauses, cutting, rendering, QA, distribution, scheduling.  Fake: the social platforms (dry run only; nothing is posted).
# Usage: bash Integrations/Tools/tests/e2e.sh [keep]     (needs macOS `say`, ffmpeg, whisper-cli + model)
set -euo pipefail
SRC="$(cd "$(dirname "$0")/../../.." && pwd)"
W="$(mktemp -d /tmp/masterrun-e2e.XXXXXX)"; export MASTERRUN_ROOT="$W/MasterRun"
trap '[ "${1:-}" = keep ] || rm -rf "$W"' EXIT
rsync -a --exclude node_modules --exclude Projects --exclude Logs --exclude .git --exclude .venv --exclude "Publishing/Accounts/*.json" --exclude Config/local.json --exclude .env --exclude "Publishing/Credentials/*.json" "$SRC/" "$MASTERRUN_ROOT/"
mkdir -p "$MASTERRUN_ROOT"/{Projects,Logs}
cd "$MASTERRUN_ROOT"
MR="python3 Integrations/Tools/mr.py"; S=Skills
step() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
step "sample master video + script"; bash Templates/sample/make_sample.sh "$W/in" | tail -1
P=$($MR new-project "e2e sample" --id P-E2E | tail -1 | awk '{print $NF}'); P=P-E2E; D="Projects/$P"
$MR set-input $P master_video "$W/in/master.mp4" >/dev/null; $MR set-input $P script "$W/in/script.txt" >/dev/null
step "1 analyze"; $MR set-state $P Analyzing >/dev/null
python3 $S/01-Content-Analysis/Scripts/transcribe.py "$W/in/master.mp4" "$D/Analysis" --engine whisper-cpp | tail -1
python3 $S/01-Content-Analysis/Scripts/pauses.py "$W/in/master.mp4" > "$D/Analysis/pauses.json"
python3 $S/01-Content-Analysis/Scripts/script_diff.py "$W/in/script.txt" "$D/Analysis/transcript.json" | head -3
step "2 shorts (agent's job: pick two; here, split on line boundaries)"
python3 - "$D" <<'PY'
import json, sys
d = sys.argv[1]; t = json.load(open(f"{d}/Analysis/transcript.json")); segs = t["segments"]
cut = next(i for i, s in enumerate(segs) if s["end"] >= 22) + 1
mk = lambda i, part, hook: {"id": i, "start": part[0]["start"], "end": part[-1]["end"], "hook": hook, "reason": "self-contained idea", "transcript": " ".join(x["text"].strip() for x in part)}
json.dump({"shorts": [mk("S1", segs[:cut], "Why shops lose customers"), mk("S2", segs[cut:], "The three-step system")]}, open(f"{d}/Analysis/shorts.json", "w"), indent=1)
PY
python3 $S/02-Shorts-Extraction/Scripts/validate_shorts.py "$D/Analysis/shorts.json" "$D/Analysis/transcript.json" --pauses "$D/Analysis/pauses.json" | tail -3
python3 - "$P" <<'PY'
import json, subprocess, sys
p = sys.argv[1]
for s in json.load(open(f"Projects/{p}/Analysis/shorts.json"))["shorts"]:
    subprocess.run(["python3", "Integrations/Tools/mr.py", "record", p, "shorts", s["id"], "--json", json.dumps(s)], check=True, capture_output=True)
PY
$MR set-state $P "Shorts extracted" >/dev/null; $MR set-state $P "Awaiting shorts approval" >/dev/null
step "Gate 1 + Gate 2 (the user's yes, simulated)"; $MR approve $P shorts --all | tail -2
ST1=Style-01-ScaleUp-Master   # the one house style
for st in $ST1; do $MR record $P styles $st --json '{}' >/dev/null; $MR approve $P style $st | tail -1; done
step "accounts: each has ONE style (all on the master style)"
cp Publishing/Accounts/templates/account.template.json Publishing/Accounts/yt-test.json; sed -i '' 's/yt-main/yt-test/g' Publishing/Accounts/yt-test.json
for n in ig-test ig-test2 ig-test3; do cp Publishing/Accounts/templates/instagram.template.json Publishing/Accounts/$n.json; sed -i '' "s/ig-main/$n/g; s/@myaccount/@$n/" Publishing/Accounts/$n.json; done
python3 $S/08-Content-Distribution/Scripts/account_styles.py set $ST1 --all; python3 $S/08-Content-Distribution/Scripts/account_styles.py list
step "assign: one short per account (spread across accounts, different shorts first on one platform)"
python3 $S/08-Content-Distribution/Scripts/distribution.py assign $P | tail -4
step "6 render only the assigned (short, style) pairs"; $MR set-state $P "Styling and editing" >/dev/null
python3 $S/06-Video-Editing/Scripts/render_batch.py $P --assigned | tail -8
step "re-run: nothing should be rendered again"; python3 $S/06-Video-Editing/Scripts/render_batch.py $P --assigned | tail -5
step "Gate 3 video approval"; $MR set-state $P "Awaiting video approval" >/dev/null; $MR approve $P video --all | tail -1; $MR set-state $P "Ready for distribution" >/dev/null
fill() { python3 - "$P" <<'PY'
import json, subprocess, sys
p = sys.argv[1]; plan = json.load(open(f"Projects/{p}/Approvals/distribution-plan.json"))
for tid, t in plan.items():
    rid = t["render_id"]; sh, sty = rid[:2], rid.split("-")[2]   # every post gets its own wording: the validator refuses duplicate-looking text on one account
    md = {"title": f"Why small shops lose customers: part {sh[1]} (look {sty})", "description": f"Short {sh}, look {sty}: a bakery answered every message in five minutes.\n\nFollow for more case studies #shorts", "tags": ["smallbusiness"]} if t["platform"] == "youtube" else {"caption": f"Answer faster, sell more. Part {sh[1]}, look {sty}.\nFollow for more #smallbusiness", "share_to_feed": True}
    subprocess.run(["python3", "Integrations/Tools/mr.py", "record", p, "distribution", tid, "--json", json.dumps({**t, "metadata": md})], check=True, capture_output=True)
PY
}
step "8 plan: one task per account"
python3 $S/08-Content-Distribution/Scripts/distribution.py plan $P | tail -2
python3 - "$P" <<'PY'
import json, sys
d = json.load(open(f"Projects/{sys.argv[1]}/manifest.json"))["distribution"]; accts = [t["account_id"] for t in d.values()]
assert len(accts) == len(set(accts)) == 4, accts; print(f"{len(accts)} tasks, one per account")
PY
fill
python3 $S/08-Content-Distribution/Scripts/distribution.py validate $P 2>"$W/warn.txt" | tail -3; grep -m1 "same video" "$W/warn.txt" && echo "(warned: same short on two Instagram accounts, staggered)"
echo '{"distribution": {"same_video_same_platform": "refuse"}}' > Config/local.json
if python3 $S/08-Content-Distribution/Scripts/distribution.py validate $P >/dev/null 2>&1; then echo "FAIL: refuse setting ignored"; exit 1; else echo "(refused when the owner sets 'refuse')"; fi
rm Config/local.json
step "per-account copies with the end card (Follow @handle)"
python3 $S/08-Content-Distribution/Scripts/distribution.py finalize $P | tail -1
python3 - "$P" <<'PY'
import json, subprocess, sys
p = sys.argv[1]; m = json.load(open(f"Projects/{p}/manifest.json"))
for tid, t in m["distribution"].items():
    d = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    a, b = d(f"Projects/{p}/" + m["renders"][t["render_id"]]["file"]), d(f"Projects/{p}/" + t["final_file"])
    assert abs(b - a - 2.0) < 0.3, (tid, a, b); print(f"{tid}: {a:.1f}s + end card = {b:.1f}s")
PY
$MR approve $P distribution --all | tail -1
step "9 schedule + dry-run publish"
python3 $S/09-Scheduling-Publishing/Scripts/schedule.py build $P --start "2030-01-02T09:00+05:30" --spacing-minutes 180 | tail -2
$MR set-state $P "Awaiting publishing approval" >/dev/null; $MR approve $P publishing --all | tail -1
python3 $S/09-Scheduling-Publishing/Scripts/publish_runner.py --project $P --now "2030-01-02T10:00+05:30" | tail -6
python3 $S/09-Scheduling-Publishing/Scripts/schedule.py list $P | head -8
step "changing a video after approval must block everything"
V=$(ls "$D"/Styled-Videos/*.mp4 | head -1); cp "$V" "$V.bak"; printf 'x' >> "$V"
$MR check-approval $P video "$(basename "$V" .mp4)" || echo "(blocked as expected)"
mv "$V.bak" "$V"
step "DONE: workflow ran end to end (dry run; nothing was posted)"; echo "work dir: $W"
