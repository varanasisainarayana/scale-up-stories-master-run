#!/usr/bin/env python3
"""Install or remove the launchd job that runs publish_runner.py in the background, even with no AI chat open.

  install_scheduler.py install --approved [--live]     writes ~/Library/LaunchAgents/com.masterrun.publisher.plist and loads it
  install_scheduler.py uninstall
  install_scheduler.py status

`--approved` is required: the agent must NOT pass it unless the user has said yes to installing a background job on their Mac, after being
told what it does. Without --live the job only does dry runs. What happens when the Mac sleeps, is offline or is off is in SETUP_GUIDE.md:
launchd skips intervals while asleep and runs on wake; tasks overdue by more than grace_hours become `missed` and wait for the user.
"""
import argparse, os, plistlib, subprocess, sys
from pathlib import Path
ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3])
LABEL = "com.masterrun.publisher"; PLIST = Path.home() / f"Library/LaunchAgents/{LABEL}.plist"
ap = argparse.ArgumentParser(); ap.add_argument("action", choices=["install", "uninstall", "status"]); ap.add_argument("--approved", action="store_true"); ap.add_argument("--live", action="store_true")
a = ap.parse_args()
if a.action == "status":
    print("installed" if PLIST.exists() else "not installed"); r = subprocess.run(["launchctl", "list", LABEL], capture_output=True, text=True); print(r.stdout.strip() or "not loaded"); sys.exit(0)
if a.action == "uninstall":
    subprocess.run(["launchctl", "unload", str(PLIST)], capture_output=True); PLIST.unlink(missing_ok=True); print("removed"); sys.exit(0)
if not a.approved: sys.exit("refused: ask the user first. A background job will run every few minutes and, with --live, can post to their accounts. Re-run with --approved once they say yes.")
import json
poll = json.loads((ROOT / "Config/settings.json").read_text()).get("publishing", {}).get("poll_minutes", 5)
cmd = [sys.executable, str(ROOT / "Skills/09-Scheduling-Publishing/Scripts/publish_runner.py")] + (["--live"] if a.live else [])
PLIST.parent.mkdir(parents=True, exist_ok=True)
PLIST.write_bytes(plistlib.dumps({"Label": LABEL, "ProgramArguments": cmd, "StartInterval": poll * 60, "RunAtLoad": True, "WorkingDirectory": str(ROOT),
    "EnvironmentVariables": {"MASTERRUN_ROOT": str(ROOT), "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"}, "StandardOutPath": str(ROOT / "Logs/publisher.out.log"), "StandardErrorPath": str(ROOT / "Logs/publisher.err.log")}))
subprocess.run(["launchctl", "unload", str(PLIST)], capture_output=True); r = subprocess.run(["launchctl", "load", str(PLIST)], capture_output=True, text=True)
print(f"installed ({'LIVE' if a.live else 'dry-run only'}), every {poll} min" if r.returncode == 0 else f"load failed: {r.stderr}")
