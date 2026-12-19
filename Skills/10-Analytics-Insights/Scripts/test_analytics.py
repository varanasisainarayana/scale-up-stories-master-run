"""Tests for fetch_analytics (fake network) and report (synthetic numbers). Run: python3 -m unittest Skills/10-Analytics-Insights/Scripts/test_analytics.py"""
import importlib.util, json, os, shutil, sys, tempfile, unittest, datetime as dt
from pathlib import Path
TMP = tempfile.mkdtemp(); ROOT = Path(TMP); os.environ["MASTERRUN_ROOT"] = TMP
REAL = Path(__file__).resolve().parents[3]; HERE = Path(__file__).resolve().parent
def load(n, p): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sys.path.insert(0, str(HERE)); fa = load("fetch_analytics", HERE / "fetch_analytics.py"); rp = load("report", HERE / "report.py")
for m in (fa, rp): m.ROOT = ROOT; m.mr.ROOT = ROOT


class T(unittest.TestCase):
    def setUp(self):
        for d in ("Config", "Publishing", "Analytics", "Projects"): shutil.rmtree(ROOT / d, ignore_errors=True)
        (ROOT / "Config").mkdir(); (ROOT / "Config/settings.json").write_text("{}"); (ROOT / "Publishing/Accounts").mkdir(parents=True); (ROOT / "Publishing/Publishing-History").mkdir(parents=True)
        for aid, plat in (("yt1", "youtube"), ("ig1", "instagram")):
            (ROOT / f"Publishing/Accounts/{aid}.json").write_text(json.dumps({"account_id": aid, "platform": plat, "auth": {"ig_user_id": "1", "api_version": "v21.0", "keychain": {"client_id": "a", "client_secret": "b", "refresh_token": "c", "access_token": "d"}}}))
        fa.secret = lambda n: "x"; self.pid = fa.mr.new_project("t", "P1")

    def seed(self, n_a, n_b):
        m = fa.mr.load(self.pid); hist = []
        for style, n, base in (("A", n_a, 1000), ("B", n_b, 300)):
            for i in range(n):
                rid = f"S{style}{i}"; m["shorts"][rid] = {"hook": f"hook {style}{i}"}; m["renders"][rid] = {"short": rid, "style": style}
                tid = f"{rid}@yt1"; hist.append({"task_id": tid, "project": self.pid, "render_id": rid, "account_id": "yt1", "platform": "youtube", "status": "published", "post_id": f"V{rid}", "post_url": f"u/{rid}", "actual_at": f"2026-12-2{i % 5}T{9 + i % 3 * 6:02d}:00:00+05:30"})
                p = ROOT / "Analytics/YouTube/snapshots.jsonl"; p.parent.mkdir(parents=True, exist_ok=True)
                with open(p, "a") as f: f.write(json.dumps({"at": "2026-12-29T00:00:00", "task_id": tid, "metrics": {"views": base + i * 10, "likes": (base + i * 10) // 20}}) + "\n")
        fa.mr.save(self.pid, m); (ROOT / "Publishing/Publishing-History/history.jsonl").write_text("\n".join(json.dumps(h) for h in hist) + "\n")

    def test_fetch_youtube_and_instagram_with_a_fake_network(self):
        (ROOT / "Publishing/Publishing-History/history.jsonl").write_text(
            json.dumps({"task_id": "R@yt1", "project": self.pid, "account_id": "yt1", "platform": "youtube", "status": "published", "post_id": "VID", "actual_at": "2026-12-20T09:00:00+05:30"}) + "\n" +
            json.dumps({"task_id": "R@ig1", "project": self.pid, "account_id": "ig1", "platform": "instagram", "status": "published", "post_id": "MID", "actual_at": "2026-12-20T09:00:00+05:30"}) + "\n" +
            json.dumps({"task_id": "R@dry", "project": self.pid, "account_id": "yt1", "platform": "youtube", "status": "dry_run", "post_id": "X", "actual_at": "2026-12-20T09:00:00+05:30"}) + "\n")
        def http(method, url, headers=None, data=None, timeout=300):
            if "oauth2" in url: return 200, {}, b'{"access_token":"t"}'
            if "youtube/v3/videos" in url: return 200, {}, b'{"items":[{"statistics":{"viewCount":"120","likeCount":"9","commentCount":"2"}}]}'
            if "metric=shares" in url and "," not in url.split("metric=")[1].split("&")[0]: return 400, {}, b"{}"       # one metric rejected
            if "insights" in url and "," in url: return 400, {}, b"{}"
            if "insights" in url: return 200, {}, json.dumps({"data": [{"name": url.split("metric=")[1].split("&")[0], "values": [{"value": 7}]}]}).encode()
        out = fa.collect(http=http)
        self.assertEqual((out["posts"], out["snapshots_written"]), (2, 2))                    # the dry-run row is never read
        self.assertTrue(any("shares" in n for n in out["notes"]))                              # rejected metric noted, not fatal
        yt = json.loads((ROOT / "Analytics/YouTube/snapshots.jsonl").read_text().splitlines()[0])["metrics"]; self.assertEqual(yt["views"], 120)
        ig = json.loads((ROOT / "Analytics/Instagram/snapshots.jsonl").read_text().splitlines()[0])["metrics"]; self.assertEqual(ig["views"], 7); self.assertNotIn("shares", ig)

    def test_report_ranks_styles_and_flags_low_confidence(self):
        self.seed(4, 2); md = rp.build()
        self.assertIn("By style", md); self.assertIn("| A | 4 |", md); self.assertIn("low (under 3 posts)", md)
        self.assertIn("A averages", md); self.assertIn("nothing was changed", md)

    def test_report_makes_no_comparison_from_one_post(self):
        self.seed(1, 1); md = rp.build(); self.assertNotIn("averages", md); self.assertIn("Not enough posts", md)

    def test_report_with_no_posts_says_so(self):
        self.assertIn("nothing to report", rp.build())

    def test_posts_without_numbers_are_counted_but_not_averaged_as_zero(self):
        self.seed(3, 0); os.remove(ROOT / "Analytics/YouTube/snapshots.jsonl"); md = rp.build()
        self.assertIn("No numbers collected yet", md)

if __name__ == "__main__": unittest.main()
