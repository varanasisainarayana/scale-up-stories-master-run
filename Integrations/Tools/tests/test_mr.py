"""Tests for mr.py: state machine, approvals voiding on change, the duplicate-publish ledger. Run: python3 -m unittest discover Integrations/Tools/tests"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]


class MR(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "Config").mkdir()
        (self.root / "Config/settings.json").write_text("{}")
        self.env = {**os.environ, "MASTERRUN_ROOT": str(self.root)}

    def tearDown(self):
        self.tmp.cleanup()

    def mr(self, *args, ok=True):
        r = subprocess.run([sys.executable, str(TOOLS / "mr.py"), *args], capture_output=True, text=True, env=self.env)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        else:
            self.assertNotEqual(r.returncode, 0, r.stdout)
        return r.stdout.strip()

    def project(self):
        return self.mr("new-project", "Test Case", "--id", "P1")

    def test_state_machine_forward_one_step_and_back_needs_reason(self):
        self.project()
        self.mr("set-state", "P1", "Analyzing")
        self.mr("set-state", "P1", "Awaiting video approval", ok=False)          # skipping ahead is refused
        self.mr("set-state", "P1", "Shorts extracted")
        self.mr("set-state", "P1", "Created", ok=False)                           # back without a reason is refused
        self.mr("set-state", "P1", "Analyzing", "--reason", "re-run")
        self.assertIn("Analyzing", self.mr("status", "P1"))

    def test_approval_is_voided_when_the_short_changes(self):
        self.project()
        self.mr("record", "P1", "shorts", "S1", "--json", json.dumps({"start": 1.0, "end": 31.0, "hook": "a"}))
        self.mr("check-approval", "P1", "shorts", "S1", ok=False)                  # never reviewed
        self.mr("approve", "P1", "shorts", "S1")
        self.mr("check-approval", "P1", "shorts", "S1")
        self.mr("record", "P1", "shorts", "S1", "--json", json.dumps({"end": 33.5}))
        self.assertIn("changed since it was approved", self.mr("check-approval", "P1", "shorts", "S1", ok=False))

    def test_video_approval_is_bound_to_the_file_bytes(self):
        self.project()
        f = self.root / "Projects/P1/Styled-Videos/a.mp4"
        f.write_bytes(b"one")
        self.mr("record", "P1", "renders", "R1", "--json", json.dumps({"file": "Styled-Videos/a.mp4", "status": "rendered"}))
        self.mr("approve", "P1", "video", "R1")
        self.mr("check-approval", "P1", "video", "R1")
        f.write_bytes(b"two")
        self.mr("check-approval", "P1", "video", "R1", ok=False)

    def test_reject_then_check_fails_and_reason_is_kept(self):
        self.project()
        self.mr("record", "P1", "shorts", "S1", "--json", "{}")
        self.mr("reject", "P1", "shorts", "S1", "--reason", "too long")
        out = self.mr("check-approval", "P1", "shorts", "S1", ok=False)
        self.assertIn("rejected: too long", out)

    def test_bulk_approve_all(self):
        self.project()
        for i in (1, 2, 3):
            self.mr("record", "P1", "shorts", f"S{i}", "--json", json.dumps({"n": i}))
        self.mr("approve", "P1", "shorts", "--all")
        for i in (1, 2, 3):
            self.mr("check-approval", "P1", "shorts", f"S{i}")

    def test_ledger_refuses_second_claim_and_allows_after_release(self):
        self.mr("publish-claim", "R1@ig1")
        self.mr("publish-claim", "R1@ig1", ok=False)
        self.mr("publish-claim", "R1@yt1")                                         # a different account is fine
        self.mr("publish-claim", "R1@ig1", "--release")
        self.mr("publish-claim", "R1@ig1")

    def test_render_id_is_stable_and_changes_with_inputs(self):
        a = self.mr("render-id", "S1", "style-01", "aaa", "bbb")
        self.assertEqual(a, self.mr("render-id", "S1", "style-01", "aaa", "bbb"))
        self.assertNotEqual(a, self.mr("render-id", "S1", "style-01", "aaa", "ccc"))

    def test_unknown_project_and_kind_are_clear_errors(self):
        self.mr("status", "nope", ok=False)
        self.project()
        self.mr("approve", "P1", "bogus", "x", ok=False)

    def test_set_input_stores_path_and_hash_and_rejects_bad_input(self):
        self.project(); f = self.root / "m.mp4"; f.write_bytes(b"abc")
        self.assertIn("master_video", self.mr("set-input", "P1", "master_video", str(f)))
        m = json.loads((self.root / "Projects/P1/manifest.json").read_text())["inputs"]["master_video"]
        self.assertEqual((m["path"], m["bytes"]), (str(f.resolve()), 3)); self.assertEqual(len(m["sha256"]), 64)
        self.mr("set-input", "P1", "master_video", str(self.root / "nope.mp4"), ok=False)
        self.mr("set-input", "P1", "bogus", str(f), ok=False)

    def test_tool_added_fields_do_not_void_an_approval_but_reviewed_fields_do(self):
        self.project()
        rec = {"id": "S1", "start": 1.0, "end": 30.0, "hook": "h", "reason": "r", "transcript": "t"}
        self.mr("record", "P1", "shorts", "S1", "--json", json.dumps(rec)); self.mr("approve", "P1", "shorts", "S1")
        self.mr("record", "P1", "shorts", "S1", "--json", json.dumps({**rec, "clip": "Extracted-Shorts/S1.mp4", "clip_start": 0.9, "clip_end": 30.1}))
        self.assertIn("approved", self.mr("check-approval", "P1", "shorts", "S1"))          # rendering added clip times: still approved
        self.mr("record", "P1", "shorts", "S1", "--json", json.dumps({**rec, "end": 35.0}))
        self.assertIn("changed since it was approved", self.mr("check-approval", "P1", "shorts", "S1", ok=False))

    def test_secret_from_environment_is_never_written_to_disk(self):
        self.env["MR_SECRET_YOUTUBE_ACC1_TOKEN"] = "abc"
        self.assertEqual(self.mr("secret", "get", "youtube:acc1:token"), "abc")
        self.assertEqual(list(self.root.rglob("*abc*")), [])


if __name__ == "__main__":
    unittest.main()
