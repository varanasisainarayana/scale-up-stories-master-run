"""Tests for the publishing pipeline with a FAKE network: approvals, duplicates, failure handling, limits, missed runs.
Run: python3 -m unittest Skills/09-Scheduling-Publishing/Scripts/test_publish.py   (nothing here talks to YouTube or Instagram)."""
import datetime as dt, importlib.util, json, os, shutil, sys, tempfile, unittest
from pathlib import Path

TMP = tempfile.mkdtemp(); ROOT = Path(TMP); os.environ["MASTERRUN_ROOT"] = TMP
REAL = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
mr = load("mr", REAL / "Integrations/Tools/mr.py"); mr.ROOT = ROOT
runner = load("publish_runner", HERE / "publish_runner.py"); runner.ROOT = ROOT; runner.mr = mr
import adapters

NOW = dt.datetime(2026, 12, 20, 9, 0, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30)))


class Fake:
    def __init__(self, fail_put=False, auth_fail=False): self.calls, self.fail_put, self.auth_fail = [], fail_put, auth_fail
    def __call__(self, method, url, headers=None, data=None, timeout=300):
        self.calls.append((method, url.split("?")[0]))
        if "oauth2.googleapis.com/token" in url: return (401, {}, b"{}") if self.auth_fail else (200, {}, b'{"access_token":"t"}')
        if "uploadType=resumable" in url: return 200, {"Location": "https://upload.example/u1"}, b"{}"
        if url.startswith("https://upload.example"): return (500, {}, b"boom") if self.fail_put else (200, {}, b'{"id":"VID123"}')
        if url.endswith("/media") or "/media?" in url: return 200, {}, b'{"id":"CONT1"}'
        if "rupload" in url: return 200, {}, b"{}"
        if "fields=status_code" in url: return 200, {}, b'{"status_code":"FINISHED"}'
        if "media_publish" in url: return 200, {}, b'{"id":"IGMEDIA1"}'
        if "fields=permalink" in url: return 200, {}, b'{"permalink":"https://instagram.com/reel/abc"}'
        return 404, {}, b"{}"


class T(unittest.TestCase):
    def setUp(self):
        for d in ("Config", "Publishing/Accounts", "Publishing/Schedules", "Publishing/Publishing-History", "Projects", "Logs"):
            shutil.rmtree(ROOT / d, ignore_errors=True)
        (ROOT / "Config").mkdir(); (ROOT / "Config/settings.json").write_text(json.dumps({"publishing": {"dry_run_default": False, "grace_hours": 6, "retry": {"max": 2, "wait_minutes": 10}}}))
        for d in ("Publishing/Accounts", "Publishing/Schedules", "Publishing/Publishing-History"): (ROOT / d).mkdir(parents=True)
        (ROOT / "Publishing/Accounts/yt1.json").write_text(json.dumps({"account_id": "yt1", "platform": "youtube", "daily_limit": 1, "auth": {"keychain": {"client_id": "a", "client_secret": "b", "refresh_token": "c"}}}))
        (ROOT / "Publishing/Accounts/ig1.json").write_text(json.dumps({"account_id": "ig1", "platform": "instagram", "daily_limit": 5, "auth": {"ig_user_id": "123", "api_version": "v21.0", "keychain": {"access_token": "d"}}}))
        runner.secret = lambda n: "x"
        self.pid = mr.new_project("t", "P1")
        P = mr.project_dir(self.pid); (P / "Styled-Videos/r1.mp4").write_bytes(b"video-bytes")
        m = mr.load(self.pid); m["renders"]["R1"] = {"file": "Styled-Videos/r1.mp4", "status": "rendered", "style": "S"}; mr.save(self.pid, m)

    def task(self, tid, platform="youtube", at=NOW, meta=None):
        acct = "yt1" if platform == "youtube" else "ig1"
        m = mr.load(self.pid); m["distribution"][tid] = {"render_id": "R1", "account_id": acct, "platform": platform, "metadata": meta or {"title": "T", "caption": "C"}}; mr.save(self.pid, m)
        m["tasks"][tid] = {"task_id": tid, "publish_at": at.isoformat(), "render_id": "R1", "account_id": acct, "metadata": m["distribution"][tid]["metadata"]}; mr.save(self.pid, m)
        sf = ROOT / f"Publishing/Schedules/{self.pid}.json"; s = json.loads(sf.read_text()) if sf.exists() else {"project": self.pid, "tasks": []}
        s["tasks"].append({"task_id": tid, "render_id": "R1", "account_id": acct, "platform": platform, "publish_at": at.isoformat(), "status": "scheduled", "attempts": 0}); sf.write_text(json.dumps(s))
    def approve_all(self, tid):
        mr.decide(self.pid, "video", ["R1"], "approved", "", "t"); mr.decide(self.pid, "distribution", [tid], "approved", "", "t"); mr.decide(self.pid, "publishing", [tid], "approved", "", "t")
    def status(self, tid):
        return next(t for t in json.loads((ROOT / f"Publishing/Schedules/{self.pid}.json").read_text())["tasks"] if t["task_id"] == tid)

    def test_dry_run_changes_nothing(self):
        self.task("R1@yt1"); self.approve_all("R1@yt1"); (ROOT / "Config/settings.json").write_text(json.dumps({"publishing": {"dry_run_default": True}}))
        fake = Fake(); res = runner.run(True, now=NOW, http=fake)    # --live is refused while dry_run_default is true
        self.assertEqual(fake.calls, []); self.assertEqual(res[0][1], "dry-run: would publish")
        self.assertEqual(self.status("R1@yt1")["status"], "scheduled")           # untouched, so it still posts once live
        self.assertTrue(mr.claim("R1@yt1")); self.assertFalse((ROOT / "Publishing/Publishing-History/history.jsonl").exists())

    def test_blocked_without_approval(self):
        self.task("R1@yt1"); fake = Fake(); runner.run(True, now=NOW, http=fake)
        self.assertEqual(self.status("R1@yt1")["status"], "blocked"); self.assertEqual(fake.calls, [])

    def test_live_youtube_publishes_once_and_never_twice(self):
        self.task("R1@yt1"); self.approve_all("R1@yt1"); fake = Fake()
        runner.run(True, now=NOW, http=fake); st = self.status("R1@yt1")
        self.assertEqual((st["status"], st["post_id"]), ("published", "VID123")); n = len(fake.calls)
        runner.run(True, now=NOW + dt.timedelta(minutes=5), http=fake); self.assertEqual(len(fake.calls), n)
        self.assertFalse(mr.claim("R1@yt1"))                        # the ledger remembers

    def test_native_youtube_scheduling_uploads_early_as_private_with_publishAt(self):
        later = NOW + dt.timedelta(hours=20); self.task("R1@yt1", at=later); self.approve_all("R1@yt1"); sent = []
        class Spy(Fake):
            def __call__(s, method, url, headers=None, data=None, timeout=300):
                if "uploadType=resumable" in url: sent.append(json.loads(data))
                return super().__call__(method, url, headers, data, timeout)
        runner.run(True, now=NOW, http=Spy())
        self.assertEqual(sent[0]["status"]["privacyStatus"], "private"); self.assertEqual(sent[0]["status"]["publishAt"], later.isoformat())

    def test_upload_failure_after_start_needs_check_and_is_never_retried(self):
        self.task("R1@yt1"); self.approve_all("R1@yt1"); fake = Fake(fail_put=True)
        runner.run(True, now=NOW, http=fake); self.assertEqual(self.status("R1@yt1")["status"], "needs_check")
        n = len(fake.calls); runner.run(True, now=NOW + dt.timedelta(hours=1), http=fake); self.assertEqual(len(fake.calls), n)

    def test_login_failure_is_retried_later_then_gives_up(self):
        self.task("R1@yt1"); self.approve_all("R1@yt1"); fake = Fake(auth_fail=True); t = NOW
        for i in range(4):
            runner.run(True, now=t, http=fake); t += dt.timedelta(minutes=11)
        self.assertEqual(self.status("R1@yt1")["status"], "failed"); self.assertEqual(self.status("R1@yt1")["attempts"], 3)

    def test_changing_the_caption_after_approval_blocks_the_post(self):
        self.task("R1@yt1"); self.approve_all("R1@yt1")
        m = mr.load(self.pid); m["distribution"]["R1@yt1"]["metadata"]["title"] = "Edited after approval"; mr.save(self.pid, m)
        runner.run(True, now=NOW, http=Fake()); self.assertEqual(self.status("R1@yt1")["status"], "blocked")

    def test_replacing_the_video_after_approval_blocks_the_post(self):
        self.task("R1@yt1"); self.approve_all("R1@yt1"); (mr.project_dir(self.pid) / "Styled-Videos/r1.mp4").write_bytes(b"different")
        runner.run(True, now=NOW, http=Fake()); self.assertEqual(self.status("R1@yt1")["status"], "blocked")

    def test_daily_limit_defers_the_second_post(self):
        self.task("R1@yt1", at=NOW); self.approve_all("R1@yt1")
        m = mr.load(self.pid); m["renders"]["R2"] = {"file": "Styled-Videos/r1.mp4", "status": "rendered", "style": "S"}; mr.save(self.pid, m); self.task("R2@yt1", at=NOW)
        m = mr.load(self.pid); m["distribution"]["R2@yt1"]["render_id"] = "R2"; mr.save(self.pid, m)
        mr.decide(self.pid, "video", ["R2"], "approved", "", "t"); mr.decide(self.pid, "distribution", ["R2@yt1"], "approved", "", "t"); mr.decide(self.pid, "publishing", ["R2@yt1"], "approved", "", "t")
        sf = ROOT / f"Publishing/Schedules/{self.pid}.json"; s = json.loads(sf.read_text()); s["tasks"][1]["render_id"] = "R2"; sf.write_text(json.dumps(s))
        runner.run(True, now=NOW, http=Fake())
        self.assertEqual({self.status("R1@yt1")["status"], self.status("R2@yt1")["status"]}, {"published", "scheduled"})

    def test_overdue_after_sleep_becomes_missed_not_posted(self):
        self.task("R1@yt1", at=NOW - dt.timedelta(hours=8)); self.approve_all("R1@yt1"); fake = Fake()
        runner.run(True, now=NOW, http=fake); self.assertEqual(self.status("R1@yt1")["status"], "missed"); self.assertEqual(fake.calls, [])

    def test_instagram_flow(self):
        self.task("R1@ig1", platform="instagram"); self.approve_all("R1@ig1"); fake = Fake()
        runner.run(True, now=NOW, http=fake, sleep=lambda s: None); st = self.status("R1@ig1")
        self.assertEqual((st["status"], st["post_id"], st["post_url"]), ("published", "IGMEDIA1", "https://instagram.com/reel/abc"))
        self.assertEqual([c[1].split("/")[-1] for c in fake.calls if "graph" in c[1] and "media" in c[1].split("/")[-1]][:2], ["media", "media_publish"])


if __name__ == "__main__":
    unittest.main()
