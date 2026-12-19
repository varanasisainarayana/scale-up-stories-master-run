#!/usr/bin/env python3
"""mr.py: the one command-line helper every MasterRun skill uses.

It keeps project state, approvals, the duplicate-publish ledger, the asset log and secrets in one tested place,
so the AI agent never edits those files by hand. Standard library only (Python 3.9+), no network.

  mr.py doctor [--json]                         what this Mac can do
  mr.py new-project "<title>" [--id ID]         create Projects/<id>/ with a manifest
  mr.py status [<project>] [--json]             list projects, or show one
  mr.py set-state <project> "<state>" [--reason TEXT]
  mr.py set-input <project> <key> <path>        register master_video | script | transcript | case_study | instructions (stores path + sha256)
  mr.py record <project> <section> <id> (--file F | --json S)   store a short, render, task ...
  mr.py hash <project> <kind> <item>            the content hash an approval is bound to
  mr.py approve <project> <kind> (<item>... | --all) [--note TEXT] [--by NAME]
  mr.py reject  <project> <kind> <item>... --reason TEXT
  mr.py check-approval <project> <kind> <item>  exit 0 only if approved and unchanged since
  mr.py render-id <short_id> <style_id> <source_hash> <style_hash>
  mr.py publish-claim <task_id> [--release]     refuse a second claim of the same task
  mr.py ledger [--task ID]                      show the publishing ledger
  mr.py asset-log <project> --name N --source URL --licence L [--path P]
  mr.py permission grant|revoke|check|list <project> [<tool>] [--note TEXT]   the owner's yes for an outside tool, per project
        tools: chrome-web (search and save web pictures), canva-ai (AI mood images), stock-api, blender, font-download, app:<name>, mcp:<name>
  mr.py secret status                           which account credentials are found (.env, YouTube client JSON, Keychain), never the values
  mr.py secret set|has|get|delete <name>        `set` writes .env (or --keychain); `get` is for scripts only
  mr.py log "<message>" [--level L] [--project P]
  mr.py schedule-status                         what is scheduled, from Publishing/Schedules/
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import getpass
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[2])
KEYCHAIN_SERVICE = "MasterRun"

STATES = [
    "Created", "Analyzing", "Shorts extracted", "Awaiting shorts approval", "Styling and editing",
    "Awaiting video approval", "Ready for distribution", "Awaiting publishing approval",
    "Scheduled", "Published", "Analytics available",
]
# approval kind -> (the manifest section its items live in, what the item's hash covers)
APPROVAL_KINDS = {
    "shorts": "shorts",
    "style": "styles",
    "video": "renders",
    "distribution": "distribution",
    "publishing": "tasks",
}
INPUT_KEYS = ("master_video", "script", "transcript", "case_study", "instructions")
SECTIONS = {"shorts", "styles", "renders", "distribution", "tasks", "analysis"}
PROJECT_DIRS = ["Analysis", "Extracted-Shorts", "Styled-Videos", "Approvals", "Final-Exports", "Work"]


# ---------------------------------------------------------------- basics
def now() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def die(msg: str, code: int = 1) -> "None":
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return default
    except json.JSONDecodeError as e:
        die(f"{path} is not valid JSON: {e}")


def write_json(path: Path, data) -> None:
    """Write atomically, so an interrupted run never leaves a half-written manifest."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def sha(data: bytes | str) -> str:
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def deep_merge(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in b.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def settings() -> dict:
    return deep_merge(read_json(ROOT / "Config/settings.json", {}), read_json(ROOT / "Config/local.json", {}))


def log(message: str, level: str = "info", project: str | None = None, **extra) -> None:
    (ROOT / "Logs").mkdir(exist_ok=True)
    line = {"at": now(), "level": level, "project": project, "message": message, **extra}
    with open(ROOT / "Logs/mr.log", "a") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- permissions
PERMISSION_TOOLS = ("chrome-web", "canva-ai", "stock-api", "blender", "font-download")


def permission(action: str, pid: str, tool: str | None, note: str, by: str) -> None:
    """The owner's per-project yes for an outside tool or app. Recorded only when the owner said yes in chat; never inferred.
    `check` exits 0 only when granted and not revoked, so scripts and the agent can gate on it."""
    if action != "list" and not tool: die("name the tool, e.g. chrome-web")
    if tool and not (tool in PERMISSION_TOOLS or tool.startswith(("app:", "mcp:"))):
        die(f"unknown tool '{tool}'. Known: {', '.join(PERMISSION_TOOLS)}, app:<name>, mcp:<name>")
    m = load(pid); perms = m.setdefault("permissions", {})
    if action == "list":
        for k, v in sorted(perms.items()): print(f"{k:<16} {'GRANTED' if v.get('granted') else 'revoked'}  {v.get('at', '')}  {v.get('note', '')}")
        if not perms: print("no permissions recorded: ask the owner before using any outside tool")
        return
    if action == "check":
        ok = bool(perms.get(tool, {}).get("granted"))
        print(f"{'yes' if ok else 'no'}: {tool} {'is allowed' if ok else 'is NOT allowed'} for {pid}" + ("" if ok else ". Ask the owner, then: mr.py permission grant " + f"{pid} {tool} --note '<their words>'"))
        sys.exit(0 if ok else 1)
    perms[tool] = {"granted": action == "grant", "at": now(), "by": by, "note": note}
    save(pid, m); log(f"permission {action} {tool}: {note}", "info", pid)
    print(f"{tool}: {'granted' if action == 'grant' else 'revoked'} for {pid}")


# ---------------------------------------------------------------- projects
def project_dir(pid: str) -> Path:
    p = ROOT / "Projects" / pid
    if not p.is_dir():
        die(f"no project '{pid}'. Projects: {', '.join(list_projects()) or 'none'}")
    return p


def list_projects() -> list[str]:
    base = ROOT / "Projects"
    return sorted(d.name for d in base.iterdir() if d.is_dir() and (d / "manifest.json").exists()) if base.is_dir() else []


def load(pid: str) -> dict:
    return read_json(project_dir(pid) / "manifest.json")


def save(pid: str, m: dict) -> None:
    m["updated_at"] = now()
    write_json(project_dir(pid) / "manifest.json", m)


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:40] or "project"


def new_project(title: str, pid: str | None = None) -> str:
    pid = pid or f"P-{dt.date.today():%Y%m%d}-{slug(title)}"
    p = ROOT / "Projects" / pid
    if p.exists():
        die(f"project '{pid}' already exists; pass --id to choose another id")
    for d in PROJECT_DIRS:
        (p / d).mkdir(parents=True)
    m = {
        "id": pid, "title": title, "created_at": now(), "updated_at": now(),
        "state": "Created", "history": [{"at": now(), "state": "Created", "reason": "project created"}],
        "inputs": {"master_video": None, "script": None, "transcript": None, "case_study": None, "instructions": None},
        "shorts": {}, "styles": {}, "renders": {}, "distribution": {}, "tasks": {}, "analysis": {},
        "approvals": [],
    }
    write_json(p / "manifest.json", m)
    log("project created", project=pid, title=title)
    return pid


def set_state(pid: str, target: str, reason: str = "") -> None:
    if target not in STATES:
        die(f"unknown state '{target}'. States: {' | '.join(STATES)}")
    m = load(pid)
    cur, i, j = m["state"], STATES.index(m["state"]), STATES.index(target)
    if j == i:
        return
    if j > i + 1:
        die(f"cannot jump from '{cur}' to '{target}'; the next state is '{STATES[i + 1]}'")
    if j < i and not reason:
        die("going back needs --reason (for example 'style rejected, regenerating')")
    m["state"] = target
    m["history"].append({"at": now(), "state": target, "from": cur, "reason": reason})
    save(pid, m)
    log(f"state {cur} -> {target}", project=pid, reason=reason)


# ---------------------------------------------------------------- hashing and approvals
# The fields a person actually reviewed. Anything the tools add later (clip times, status, retries, post ids) is not part of
# what was approved, so it must not void the approval.
APPROVED_FIELDS = {
    "shorts": ("id", "start", "end", "hook", "reason", "transcript"),
    "distribution": ("render_id", "account_id", "platform", "metadata"),
    "publishing": ("render_id", "account_id", "metadata", "publish_at"),
}


def item_hash(pid: str, kind: str, item: str) -> str:
    """What an approval is bound to: change this and the approval no longer counts."""
    m, p = load(pid), project_dir(pid)
    section = APPROVAL_KINDS.get(kind) or die(f"unknown approval kind '{kind}'. Kinds: {', '.join(APPROVAL_KINDS)}")
    rec = m[section].get(item)
    if rec is None:
        die(f"'{item}' is not recorded under {section} in {pid}; record it first with `mr.py record`")
    if kind == "video":
        f = p / rec.get("file", "")
        if not rec.get("file") or not f.is_file():
            die(f"render '{item}' has no file on disk ({rec.get('file')}); it cannot be approved")
        return file_sha(f)
    if kind == "style":
        cfg = ROOT / "Styles" / item / "style-config.json"
        if cfg.is_file():
            return sha(canon(read_json(cfg)))
    if kind in APPROVED_FIELDS:
        rec = {k: rec[k] for k in APPROVED_FIELDS[kind] if k in rec}
    return sha(canon(rec))


def latest_approval(m: dict, kind: str, item: str) -> dict | None:
    for a in reversed(m["approvals"]):
        if a["kind"] == kind and a["item"] == item:
            return a
    return None


def approval_valid(pid: str, kind: str, item: str) -> tuple[bool, str]:
    m = load(pid)
    a = latest_approval(m, kind, item)
    if a is None:
        return False, "never reviewed"
    if a["decision"] != "approved":
        return False, f"rejected: {a.get('reason', '')}"
    if a["hash"] != item_hash(pid, kind, item):
        return False, "changed since it was approved; ask again"
    return True, "approved"


def decide(pid: str, kind: str, items: list[str], decision: str, note: str, by: str) -> None:
    m = load(pid)
    section = APPROVAL_KINDS.get(kind) or die(f"unknown approval kind '{kind}'")
    if not items:
        die("name at least one item, or pass --all")
    for item in items:
        h = item_hash(pid, kind, item)
        rec = {"at": now(), "kind": kind, "item": item, "decision": decision, "hash": h, "by": by}
        rec["reason" if decision == "rejected" else "note"] = note
        m["approvals"].append(rec)
        with open(project_dir(pid) / "Approvals" / f"{kind}.jsonl", "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        log(f"{decision} {kind} {item}", project=pid)
    save(pid, m)


# ---------------------------------------------------------------- ledger (duplicate publishing guard)
def ledger_path() -> Path:
    return ROOT / "Publishing/Publishing-History/ledger.jsonl"


def ledger_rows() -> list[dict]:
    p = ledger_path()
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def claim(task_id: str, release: bool = False) -> bool:
    """Claim a publishing task once. The lock makes two runners racing for the same task safe."""
    p = ledger_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        rows = [json.loads(x) for x in f.read().splitlines() if x.strip()]
        state = None
        for r in rows:
            if r["task"] == task_id:
                state = r["event"]
        if release:
            if state == "claimed":
                f.write(json.dumps({"at": now(), "task": task_id, "event": "released"}) + "\n")
            return True
        if state in ("claimed", "published"):
            return False
        f.write(json.dumps({"at": now(), "task": task_id, "event": "claimed"}) + "\n")
        return True


# ---------------------------------------------------------------- secrets (macOS Keychain)
def keychain(args: list[str], stdin: str | None = None) -> subprocess.CompletedProcess:
    if not shutil.which("security"):
        die("the macOS `security` tool is missing; secrets need macOS Keychain, or set the environment variable named in Publishing/Credentials")
    return subprocess.run(["security", *args], capture_output=True, text=True, input=stdin)


ENV_FILE = ROOT / ".env"
YT_JSON_DEFAULT = "Publishing/Credentials/youtube_client_secret.json"


def dotenv() -> dict:
    """KEY=VALUE lines of MasterRun's private .env (git-ignored). Comments and blank lines are skipped; quotes are removed."""
    out = {}
    if ENV_FILE.is_file():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line: continue
            k, v = line.split("=", 1); v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'": v = v[1:-1]
            out[k.strip()] = v
    return out


def env_write(key: str, value: str) -> None:
    """Set KEY=value in .env (created with owner-only permissions), replacing an existing line."""
    lines = ENV_FILE.read_text().splitlines() if ENV_FILE.is_file() else []
    lines = [l for l in lines if not l.strip().startswith(key + "=")] + [f"{key}={value}"]
    ENV_FILE.write_text("\n".join(lines) + "\n"); os.chmod(ENV_FILE, 0o600)


def env_key(s: str) -> str:
    return re.sub(r"\W", "_", s).upper()


def secret_lookup(name: str) -> tuple[str | None, str]:
    """(value, where) for a secret name used in account files. Order: process environment, .env, the YouTube client JSON, the Keychain.
    Friendly .env names: META_ACCESS_TOKEN (every Instagram account, unless INSTAGRAM_ACCESS_TOKEN_<ACCOUNT> is set),
    YOUTUBE_CLIENT_SECRET_FILE (the Google OAuth client JSON; default Publishing/Credentials/youtube_client_secret.json),
    YOUTUBE_REFRESH_TOKEN_<ACCOUNT> (written by connect_youtube.py), PEXELS_API_KEY, PIXABAY_API_KEY, or MR_SECRET_<NAME> for anything."""
    de = dotenv(); get = lambda k: os.environ.get(k) or de.get(k)
    v = get("MR_SECRET_" + env_key(name))
    if v: return v, "environment/.env"
    parts = name.split(":")
    if len(parts) == 3 and parts[0] == "instagram" and parts[2] == "access-token":
        v = get("INSTAGRAM_ACCESS_TOKEN_" + env_key(parts[1])) or get("META_ACCESS_TOKEN")
        if v: return v, ".env (Meta access token)"
    if len(parts) == 3 and parts[0] == "youtube" and parts[2] in ("client-id", "client-secret"):
        f = Path(get("YOUTUBE_CLIENT_SECRET_FILE") or YT_JSON_DEFAULT).expanduser()
        f = f if f.is_absolute() else ROOT / f
        if f.is_file():
            try:
                j = json.loads(f.read_text()); c = j.get("installed") or j.get("web") or j
                v = c.get("client_id" if parts[2] == "client-id" else "client_secret")
                if v: return v, "YouTube client JSON"
            except Exception:
                pass
    if len(parts) == 3 and parts[0] == "youtube" and parts[2] == "refresh-token":
        v = get("YOUTUBE_REFRESH_TOKEN_" + env_key(parts[1]))
        if v: return v, ".env (channel login)"
    if len(parts) == 2 and parts[1] == "api-key":
        v = get(env_key(parts[0]) + "_API_KEY")
        if v: return v, ".env"
    r = keychain(["find-generic-password", "-s", KEYCHAIN_SERVICE, "-a", name, "-w"])
    if r.returncode == 0 and r.stdout.strip(): return r.stdout.strip(), "Keychain"
    return None, ""


def secret(action: str, name: str, store: str = "env") -> None:
    if action == "has":
        v, where = secret_lookup(name)
        print(f"yes ({where})" if v else "no")
        sys.exit(0 if v else 1)
    if action == "get":                                   # for scripts only; never shown to the user
        v, _ = secret_lookup(name)
        if not v: die(f"secret '{name}' is not set. See .env.example (or: mr.py secret set {name})")
        print(v)
    elif action == "set":
        value = getpass.getpass(f"Value for {name} (hidden): ")
        if not value: die("empty value, nothing saved")
        if store == "keychain":
            r = keychain(["add-generic-password", "-U", "-s", KEYCHAIN_SERVICE, "-a", name, "-w", value])
            if r.returncode: die(r.stderr.strip() or "Keychain refused the value")
            print(f"saved '{name}' in the Keychain (service {KEYCHAIN_SERVICE})")
        else:
            env_write("MR_SECRET_" + env_key(name), value); print(f"saved '{name}' in .env (private, not in git)")
    elif action == "delete":
        r = keychain(["delete-generic-password", "-s", KEYCHAIN_SERVICE, "-a", name])
        print("deleted from the Keychain" if r.returncode == 0 else "not in the Keychain (edit .env to remove a value there)")
    elif action == "status":
        accts = sorted((ROOT / "Publishing/Accounts").glob("*.json"))
        rows = []
        for f in accts:
            a = json.loads(f.read_text())
            for k, n in (a.get("auth", {}).get("keychain", {}) or {}).items():
                v, where = secret_lookup(n); rows.append((a["platform"], a["account_id"], k, where if v else "MISSING"))
        for plat in ("instagram", "youtube"):
            sub = [r for r in rows if r[0] == plat]
            if not sub: continue
            print(f"{plat}: {sum(1 for r in sub if r[3] != 'MISSING')} of {len(sub)} credentials found")
            for r in sub:
                if r[3] == "MISSING": print(f"  missing {r[1]} {r[2]}")
        if ENV_FILE.is_file() and ENV_FILE.stat().st_mode & 0o077: print("warning: .env can be read by other users on this Mac: chmod 600 .env")


# ---------------------------------------------------------------- doctor
def which(cmd: str) -> str | None:
    return shutil.which(cmd)


def app_installed(name: str) -> bool:
    return any((Path(base) / f"{name}.app").exists() for base in ("/Applications", str(Path.home() / "Applications")))


def doctor(as_json: bool) -> int:
    cfg = settings()
    model = Path(os.path.expanduser(cfg.get("transcription", {}).get("model_path", "")))
    checks: list[dict] = []

    def add(group: str, name: str, ok: bool, detail: str, need: str, fix: str):
        checks.append({"group": group, "name": name, "ok": ok, "detail": detail, "need": need, "fix": fix})

    py = sys.version_info
    add("core", "Python 3.9+", py >= (3, 9), f"{py.major}.{py.minor}.{py.micro}", "required", "brew install python@3.12")
    add("core", "ffmpeg", bool(which("ffmpeg")), which("ffmpeg") or "not found", "required", "brew install ffmpeg")
    add("core", "ffprobe", bool(which("ffprobe")), which("ffprobe") or "not found", "required", "installs with ffmpeg")
    add("core", "git", bool(which("git")), which("git") or "not found", "recommended", "xcode-select --install")
    add("transcribe", "whisper-cli", bool(which("whisper-cli")), which("whisper-cli") or "not found", "required for transcripts", "brew install whisper-cpp")
    add("transcribe", "whisper model", model.is_file(), str(model) if model.is_file() else f"missing: {model}", "required for transcripts",
        "download a ggml model (small or large-v3) and set transcription.model_path in Config/local.json")
    vpy = ROOT / ".venv/bin/python"
    mlx_ok = vpy.is_file() and subprocess.run([str(vpy), "-c", "import mlx_whisper"], capture_output=True).returncode == 0
    hub = Path(os.environ.get("HF_HUB_CACHE") or Path(os.environ.get("HF_HOME") or Path.home() / ".cache/huggingface") / "hub") / "models--mlx-community--whisper-large-v3-mlx/snapshots"
    mlx_model = hub.is_dir() and any((d / "weights.npz").is_file() for d in hub.iterdir())
    add("transcribe", "Whisper large-v3 (MLX)", mlx_ok and mlx_model, "ready (Telugu-English podcasts)" if mlx_ok and mlx_model else ("model not downloaded (about 3 GB)" if mlx_ok else "not installed"),
        "needed for Telugu-English speech; the small model cannot decode Telugu", "python3 -m venv .venv && .venv/bin/pip install mlx-whisper==0.4.3, then fetch mlx-community/whisper-large-v3-mlx once")
    add("graphics", "node + npx", bool(which("node") and which("npx")), which("node") or "not found", "needed for Remotion graphics", "brew install node")
    rem = ROOT / "Integrations/Tools/remotion/node_modules"
    add("graphics", "Remotion installed", rem.is_dir(), "installed" if rem.is_dir() else "not installed yet",
        "needed for number cards, logo cards, pills", "cd Integrations/Tools/remotion && npm install")
    add("assets", "yt-dlp", bool(which("yt-dlp")), which("yt-dlp") or "not found", "optional (reference videos by link)", "brew install yt-dlp")
    add("agent", "claude (CLI)", bool(which("claude")), which("claude") or "not found", "optional (the agent itself may be the desktop app)", "npm i -g @anthropic-ai/claude-code")
    add("secrets", "macOS Keychain", bool(which("security")), "available" if which("security") else "not macOS", "required for publishing", "use environment variables MR_SECRET_<NAME>")
    for app, need in (("Google Chrome", "browser research and sign-ins"), ("Blender", "optional 3D or advanced animation"),
                      ("DaVinci Resolve", "optional finishing"), ("Edits", "optional editing app")):
        ok = app_installed(app)
        add("apps", app, ok, "installed" if ok else "not installed", need if "optional" in need else f"recommended: {need}", f"install {app} if you want it")
    sched = ROOT / "Publishing/Schedules"
    add("publishing", "scheduler job (launchd)", Path(os.path.expanduser("~/Library/LaunchAgents/com.masterrun.publisher.plist")).exists(),
        "installed" if Path(os.path.expanduser("~/Library/LaunchAgents/com.masterrun.publisher.plist")).exists() else "not installed",
        "needed only for scheduled posts", "python3 Skills/09-Scheduling-Publishing/Scripts/install_scheduler.py (asks your approval first)")
    found = total = 0
    for f in sorted((ROOT / "Publishing/Accounts").glob("*.json")):
        for nm in (json.loads(f.read_text()).get("auth", {}).get("keychain", {}) or {}).values():
            total += 1; found += bool(secret_lookup(nm)[0])
    add("publishing", "account credentials", total > 0 and found == total, f"{found} of {total} found (.env / YouTube JSON / Keychain)",
        "needed only for live posting", "cp .env.example .env, add META_ACCESS_TOKEN and the YouTube client JSON (Publishing/Credentials/README.md); mr.py secret status")
    add("publishing", "accounts configured", any((ROOT / "Publishing/Accounts").glob("*.json")), f"{len(list((ROOT / 'Publishing/Accounts').glob('*.json')))} account file(s)",
        "needed before distribution", "copy a template from Publishing/Accounts/templates/ and fill it in")
    add("disk", "free disk space (GB)", shutil.disk_usage(ROOT).free / 1e9 > 10, f"{shutil.disk_usage(ROOT).free / 1e9:.0f} GB free", "10 GB or more", "free some space")

    required_bad = [c for c in checks if not c["ok"] and c["need"].startswith("required")]
    if as_json:
        print(json.dumps({"ok": not required_bad, "checks": checks}, indent=2))
    else:
        group = None
        for c in checks:
            if c["group"] != group:
                group = c["group"]
                print(f"\n[{group}]")
            print(f"  {'OK ' if c['ok'] else 'MISSING'}  {c['name']:<28} {c['detail']}" + ("" if c["ok"] else f"\n           need: {c['need']}; fix: {c['fix']}"))
        print("\nReady for the core workflow." if not required_bad else f"\n{len(required_bad)} required item(s) missing. Fix them before running the workflow.")
    return 1 if required_bad else 0


# ---------------------------------------------------------------- misc commands
def schedule_status() -> None:
    rows = []
    for f in sorted((ROOT / "Publishing/Schedules").glob("*.json")):
        s = read_json(f, {})
        for t in s.get("tasks", []):
            rows.append((s.get("project", f.stem), t.get("task_id"), t.get("account"), t.get("publish_at"), t.get("status")))
    if not rows:
        print("nothing scheduled")
    for r in rows:
        print(" | ".join(str(x) for x in r))


def cmd_status(pid: str | None, as_json: bool) -> None:
    if not pid:
        out = [{"id": p, "state": load(p)["state"], "title": load(p)["title"]} for p in list_projects()]
        print(json.dumps(out, indent=2) if as_json else ("\n".join(f"{o['id']:<40} {o['state']:<28} {o['title']}" for o in out) or "no projects yet"))
        return
    m = load(pid)
    summary = {
        "id": pid, "title": m["title"], "state": m["state"], "inputs": m["inputs"],
        "shorts": len(m["shorts"]), "styles": len(m["styles"]), "renders": {k: v.get("status") for k, v in m["renders"].items()},
        "tasks": {k: v.get("status") for k, v in m["tasks"].items()},
        "approvals": {f"{a['kind']}:{a['item']}": a["decision"] for a in m["approvals"]},
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="mr.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("doctor"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("new-project"); s.add_argument("title"); s.add_argument("--id")
    s = sub.add_parser("status"); s.add_argument("project", nargs="?"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("set-state"); s.add_argument("project"); s.add_argument("state"); s.add_argument("--reason", default="")
    s = sub.add_parser("set-input"); [s.add_argument(x) for x in ("project", "key", "path")]
    s = sub.add_parser("record"); s.add_argument("project"); s.add_argument("section"); s.add_argument("id")
    g = s.add_mutually_exclusive_group(required=True); g.add_argument("--file"); g.add_argument("--json")
    s = sub.add_parser("hash"); [s.add_argument(a) for a in ("project", "kind", "item")]
    s = sub.add_parser("approve"); s.add_argument("project"); s.add_argument("kind"); s.add_argument("items", nargs="*")
    s.add_argument("--all", action="store_true"); s.add_argument("--note", default=""); s.add_argument("--by", default="user")
    s = sub.add_parser("reject"); s.add_argument("project"); s.add_argument("kind"); s.add_argument("items", nargs="+")
    s.add_argument("--reason", required=True); s.add_argument("--by", default="user")
    s = sub.add_parser("check-approval"); [s.add_argument(a) for a in ("project", "kind", "item")]
    s = sub.add_parser("render-id"); [s.add_argument(a) for a in ("short_id", "style_id", "source_hash", "style_hash")]
    s = sub.add_parser("publish-claim"); s.add_argument("task_id"); s.add_argument("--release", action="store_true")
    s = sub.add_parser("ledger"); s.add_argument("--task")
    s = sub.add_parser("asset-log"); s.add_argument("project"); s.add_argument("--name", required=True)
    s.add_argument("--source", required=True); s.add_argument("--licence", required=True); s.add_argument("--path", default="")
    s = sub.add_parser("secret"); s.add_argument("action", choices=["set", "has", "get", "delete", "status"]); s.add_argument("name", nargs="?", default="")
    s.add_argument("--keychain", action="store_true", help="set: save in the macOS Keychain instead of .env")
    s = sub.add_parser("log"); s.add_argument("message"); s.add_argument("--level", default="info"); s.add_argument("--project")
    sub.add_parser("schedule-status")
    s = sub.add_parser("permission"); s.add_argument("action", choices=["grant", "revoke", "check", "list"]); s.add_argument("project"); s.add_argument("tool", nargs="?")
    s.add_argument("--note", default=""); s.add_argument("--by", default="owner")
    a = ap.parse_args(argv)

    if a.cmd == "doctor":
        sys.exit(doctor(a.json))
    elif a.cmd == "new-project":
        print(new_project(a.title, a.id))
    elif a.cmd == "status":
        cmd_status(a.project, a.json)
    elif a.cmd == "set-state":
        set_state(a.project, a.state, a.reason)
        print(f"{a.project}: {a.state}")
    elif a.cmd == "set-input":
        if a.key not in INPUT_KEYS:
            die(f"unknown input '{a.key}'. Inputs: {', '.join(INPUT_KEYS)}")
        f = Path(a.path).expanduser().resolve()
        if not f.is_file():
            die(f"file not found: {f}")
        m = load(a.project)
        m["inputs"][a.key] = {"path": str(f), "sha256": file_sha(f), "bytes": f.stat().st_size, "registered_at": now()}
        save(a.project, m)
        log(f"input {a.key} registered", project=a.project, path=str(f))
        print(f"{a.key}: {f} ({f.stat().st_size} bytes, sha256 {m['inputs'][a.key]['sha256'][:12]}...)")
    elif a.cmd == "record":
        if a.section not in SECTIONS:
            die(f"unknown section '{a.section}'. Sections: {', '.join(sorted(SECTIONS))}")
        data = json.loads(a.json) if a.json else read_json(Path(a.file))
        m = load(a.project)
        old = m[a.section].get(a.id)
        m[a.section][a.id] = {**(old or {}), **data, "updated_at": now()}
        save(a.project, m)
        print(f"recorded {a.section}/{a.id}")
    elif a.cmd == "hash":
        print(item_hash(a.project, a.kind, a.item))
    elif a.cmd == "approve":
        items = a.items or (list(load(a.project)[APPROVAL_KINDS.get(a.kind, "shorts")]) if a.all else [])
        decide(a.project, a.kind, items, "approved", a.note, a.by)
        print(f"approved {a.kind}: {', '.join(items)}")
    elif a.cmd == "reject":
        decide(a.project, a.kind, a.items, "rejected", a.reason, a.by)
        print(f"rejected {a.kind}: {', '.join(a.items)}")
    elif a.cmd == "check-approval":
        ok, why = approval_valid(a.project, a.kind, a.item)
        print(f"{'yes' if ok else 'no'}: {why}")
        sys.exit(0 if ok else 1)
    elif a.cmd == "render-id":
        print(f"{a.short_id}-{a.style_id}-{sha(a.source_hash + a.style_hash)[:8]}")
    elif a.cmd == "publish-claim":
        ok = claim(a.task_id, a.release)
        print("claimed" if ok and not a.release else "released" if ok else "refused: already claimed or published")
        sys.exit(0 if ok else 1)
    elif a.cmd == "ledger":
        for r in ledger_rows():
            if not a.task or r["task"] == a.task:
                print(json.dumps(r))
    elif a.cmd == "asset-log":
        p = project_dir(a.project) / "Analysis/assets.json"
        rows = read_json(p, [])
        rows.append({"at": now(), "name": a.name, "source": a.source, "licence": a.licence, "path": a.path})
        write_json(p, rows)
        print(f"logged asset '{a.name}'")
    elif a.cmd == "secret":
        if a.action != "status" and not a.name: die("name the secret, e.g. instagram:ig-main:access-token")
        secret(a.action, a.name, "keychain" if a.keychain else "env")
    elif a.cmd == "log":
        log(a.message, a.level, a.project)
    elif a.cmd == "schedule-status":
        schedule_status()
    elif a.cmd == "permission":
        permission(a.action, a.project, a.tool, a.note, a.by)


if __name__ == "__main__":
    main()
