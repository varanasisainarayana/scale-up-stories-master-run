"""Tests for the business-content tools: pause tightening maths, music selection rules, style recommendation, beat planning, fact extraction, style variety."""
import importlib.util, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S = ROOT / "Skills"
PY = sys.executable

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.argv = [name]; spec.loader.exec_module(m); return m

def run(*args, **kw):
    return subprocess.run([PY, *map(str, args)], capture_output=True, text=True, **kw)

TRANSCRIPT = {"duration": 60, "segments": [
    {"id": 1, "start": 0.0, "end": 5.0, "text": "Did you know Amul makes more than 60,000 crore a year?"},
    {"id": 2, "start": 5.0, "end": 9.0, "text": "In 1946 it began as a small farmers cooperative."},
    {"id": 3, "start": 9.0, "end": 14.0, "text": "Sales grew from 100 crore in 2010 to 500 crore in 2020."},
    {"id": 4, "start": 14.0, "end": 19.0, "text": "They expanded into Dubai and Singapore."},
    {"id": 5, "start": 19.0, "end": 25.0, "text": "The lesson is simple. The key is to own the supply chain."},
    {"id": 6, "start": 25.0, "end": 30.0, "text": "That is why it still works today."}]}


class Tighten(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("rs", S / "06-Video-Editing/Scripts/render_short.py"); cls.rs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cls.rs)

    def test_long_pause_is_shortened_not_removed(self):
        segs = self.rs.tighten_segments(20.0, [{"start": 5.0, "end": 7.0}], 0.5, 0.2)
        kept = sum(b - a for a, b, _ in segs)
        self.assertAlmostEqual(kept, 20.0 - 2.0 + 0.2, places=2)

    def test_short_pause_untouched(self):
        segs = self.rs.tighten_segments(20.0, [{"start": 5.0, "end": 5.3}], 0.5, 0.2)
        self.assertEqual(len(segs), 1)

    def test_time_remap_is_monotonic_and_lands_after_cut(self):
        segs = self.rs.tighten_segments(20.0, [{"start": 5.0, "end": 7.0}], 0.5, 0.2)
        tm = self.rs.make_remap(segs)
        self.assertAlmostEqual(tm(3.0), 3.0, places=2)
        self.assertAlmostEqual(tm(10.0), 10.0 - 1.8, places=2)
        ts = [tm(x / 10) for x in range(0, 200)]
        self.assertEqual(ts, sorted(ts))


class EvidenceDevices(unittest.TestCase):
    """chips, pills, number stamps with pills, mono moments, scrim: the devices found in the user's own edits"""
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("rs2", S / "06-Video-Editing/Scripts/render_short.py"); cls.rs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cls.rs)
        cls.style = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json")); cls.style["minimal_overlays"] = False   # the devices themselves; minimal mode is tested in Minimal

    def ass(self, plan):
        return self.rs.build_ass(self.style, 1080, 1920, [], plan, 30.0)

    def test_chip_and_stamped_number_with_pill(self):
        txt, warn = self.ass({"broll": [{"start": 0, "end": 3, "file": "x", "chip": "Marvel Comics - 1998 offer", "stamp": {"big": "$25 million", "pill": "The package"}}]})
        self.assertIn("MARVEL COMICS - 1998 OFFER", txt); self.assertIn("$25 MILLION", txt); self.assertIn("THE PACKAGE", txt); self.assertEqual(warn, [])

    def test_stacked_pills_sit_above_captions_and_inside_safe_zone(self):
        txt, warn = self.ass({"pills": [{"start": 1, "end": 4, "text": "A - IPL", "color": "#4A56B8", "row": 1}, {"start": 1, "end": 4, "text": "B - PSL", "color": "#2E9E5B", "row": 2}]})
        ys = [int(l.split("\\pos(540,")[1].split(")")[0]) for l in txt.splitlines() if l.startswith("Dialogue") and ",Pill," in l]
        self.assertEqual(len(ys), 2); self.assertGreater(ys[0], ys[1]); self.assertEqual(warn, [])

    def test_pill_inside_platform_ui_zone_is_warned(self):
        _, warn = self.ass({"pills": [{"start": 1, "end": 4, "text": "low", "y_pct": 95}]}); self.assertTrue(any("UI zone" in w for w in warn))

    def test_sub_line_of_a_stamp_can_be_smaller(self):
        st = json.loads(json.dumps(self.style)); st["broll"]["stamp"]["sub_scale"] = 0.3
        txt, _ = self.rs.build_ass(st, 1080, 1920, [], {"broll": [{"start": 0, "end": 3, "file": "x", "stamp": "2 Lakh / deliveries per day"}]}, 30.0)
        self.assertIn("\\fs33", txt)                                              # 112 px * 0.3


class Music(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); M = Path(self.d) / "Assets/Audio/Music"; (M / "corporate").mkdir(parents=True)
        for n in ("ok", "nc", "short", "ai"): (M / f"corporate/{n}.mp3").write_bytes(b"x")
        base = {"category": "corporate", "instrumental": True, "commercial_ok": True, "licence": "CC BY", "source_url": "https://x", "duration": 120, "bpm": 100}
        (M / "catalog.json").write_text(json.dumps({"tracks": [
            {**base, "file": "corporate/ok.mp3", "title": "OK"},
            {**base, "file": "corporate/nc.mp3", "title": "NC", "licence": "CC BY-NC 4.0"},
            {**base, "file": "corporate/short.mp3", "title": "Short", "duration": 10},
            {**base, "file": "corporate/gone.mp3", "title": "Gone"},
            {**base, "file": "corporate/ai.mp3", "title": "AI", "commercial_ok": False}]}))

    def sel(self, *a):
        return run(S / "05-Asset-Generation/Scripts/select_music.py", *a, env={**os.environ, "MASTERRUN_ROOT": self.d})

    def test_only_cleared_tracks_are_offered(self):
        r = self.sel("--category", "corporate", "--seconds", "40"); j = json.loads(r.stdout)
        self.assertEqual([c["track"] for c in j["choices"]], ["corporate/ok.mp3"])
        why = {x["track"]: x["why"] for x in j["rejected"]}
        self.assertIn("NC", why["corporate/nc.mp3"]); self.assertIn("shorter", why["corporate/short.mp3"])
        self.assertIn("missing", why["corporate/gone.mp3"]); self.assertIn("commercial", why["corporate/ai.mp3"])

    def test_empty_category_fails_clearly(self):
        r = self.sel("--category", "suspense"); self.assertEqual(r.returncode, 1); self.assertIn("No usable", json.loads(r.stdout)["note"])

    def test_none_is_not_an_error(self):
        self.assertEqual(self.sel("--category", "none").returncode, 0)


class Styles(unittest.TestCase):
    def test_every_style_validates(self):
        for d in sorted((ROOT / "Styles").iterdir()):
            r = run(S / "04-Style-Management/Scripts/validate_style.py", d); self.assertEqual(r.returncode, 0, d.name + r.stdout)

    def test_styles_are_structurally_distinct(self):
        r = run(S / "04-Style-Management/Scripts/variation_report.py"); self.assertEqual(r.returncode, 0, r.stdout)

    def test_validator_rejects_captions_in_platform_ui_zone(self):
        c = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json")); c["typography"]["y_pct"] = 92
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "style-config.json"; f.write_text(json.dumps(c))
            r = run(S / "04-Style-Management/Scripts/validate_style.py", f); self.assertEqual(r.returncode, 1); self.assertIn("UI zone", r.stdout)

    def test_validator_rejects_logo(self):
        c = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json")); c["branding"]["logo"] = "logo.png"
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "style-config.json"; f.write_text(json.dumps(c))
            r = run(S / "04-Style-Management/Scripts/validate_style.py", f); self.assertEqual(r.returncode, 1)

    def test_recommendation_follows_content(self):
        d, env = temp_root()
        p = d / "p.json"
        p.write_text(json.dumps({"primary": "financial_insight", "secondary": ["business_fact"], "tone": ["analytical"], "speaker_mode": "presenter"}))
        top = json.loads(run(S / "04-Style-Management/Scripts/recommend_style.py", "--profile", p, "--duration", "60", "--json", env=env).stdout)
        self.assertEqual(top["ranking"][0]["style"], "Style-01-ScaleUp-Master")
        p.write_text(json.dumps({"primary": "podcast_interview", "secondary": [], "tone": ["conversational"], "speaker_mode": "podcast"}))
        top = json.loads(run(S / "04-Style-Management/Scripts/recommend_style.py", "--profile", p, "--duration", "45", "--json", env=env).stdout)
        self.assertEqual(top["ranking"][0]["style"], "Style-02-Test-Podcast")

    def test_missing_assets_lower_the_score_and_exclusion_wins(self):
        d, env = temp_root()
        p = d / "p.json"; p.write_text(json.dumps({"primary": "financial_insight", "secondary": [], "tone": ["analytical"], "speaker_mode": "presenter"}))
        a = {r["style"]: r["score"] for r in json.loads(run(S / "04-Style-Management/Scripts/recommend_style.py", "--profile", p, "--json", env=env).stdout)["ranking"]}
        b = {r["style"]: r["score"] for r in json.loads(run(S / "04-Style-Management/Scripts/recommend_style.py", "--profile", p, "--assets", "photos", "--exclude", "Style-02-Test-Podcast", "--json", env=env).stdout)["ranking"]}
        self.assertLess(b["Style-01-ScaleUp-Master"], a["Style-01-ScaleUp-Master"]); self.assertLess(b["Style-02-Test-Podcast"], -50)

    def test_single_style_recommendation_is_the_master(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "p.json"; p.write_text(json.dumps({"primary": "business_lesson", "secondary": ["business_model"], "tone": ["analytical"], "speaker_mode": "presenter"}))
            j = json.loads(run(S / "04-Style-Management/Scripts/recommend_style.py", "--profile", p, "--count", "3", "--json").stdout)
            self.assertEqual([r["style"] for r in j["ranking"]], ["Style-01-ScaleUp-Master"]); self.assertEqual(len(set(j["variation_set"])), len(j["variation_set"]))


def temp_root():
    """A throwaway MasterRun root with the master style and a synthetic podcast variant, so ranking logic can be tested with one real style."""
    d = Path(tempfile.mkdtemp()); (d / "Styles").mkdir(); (d / "References").mkdir()
    (d / "References/Business-Playbook").symlink_to(ROOT / "References/Business-Playbook")
    (d / "Styles/Style-01-ScaleUp-Master").symlink_to(ROOT / "Styles/Style-01-ScaleUp-Master")
    v = d / "Styles/Style-02-Test-Podcast"; v.mkdir()
    c = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json")); c["id"] = "Style-02-Test-Podcast"
    c["fit"] = {**c["fit"], "categories": ["podcast_interview"], "tones": ["conversational"], "speaker_modes": ["podcast"], "needs": []}
    (v / "style-config.json").write_text(json.dumps(c))
    for f in ("STYLE.md", "RULES.md", "EDITING_PROMPT.md"): (v / f).write_text("test")
    return d, {**os.environ, "MASTERRUN_ROOT": str(d)}


class Performance(unittest.TestCase):
    def test_analytics_nudge_needs_three_posts_per_style_and_uses_latest_snapshot(self):
        d, _ = temp_root(); (d / "Publishing/Publishing-History").mkdir(parents=True); (d / "Analytics/Instagram").mkdir(parents=True)
        c = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json")); c["id"] = "Style-03-Test-Variant"
        v = d / "Styles/Style-03-Test-Variant"; v.mkdir(); (v / "style-config.json").write_text(json.dumps(c))
        for f in ("STYLE.md", "RULES.md", "EDITING_PROMPT.md"): (v / f).write_text("test")
        hist, snaps = [], []
        for style, views in (("Style-01-ScaleUp-Master", 9000), ("Style-03-Test-Variant", 1000)):
            for i in range(3):
                tid = f"S{i}-{style}-abcd1234@ig"; hist.append({"task_id": tid, "render_id": f"S{i}-{style}-abcd1234", "account_id": "ig", "status": "published"})
                snaps += [{"at": "2030-01-01T00:00", "task_id": tid, "account_id": "ig", "metrics": {"views": 1}}, {"at": "2030-01-05T00:00", "task_id": tid, "account_id": "ig", "metrics": {"views": views}}]
        (d / "Publishing/Publishing-History/history.jsonl").write_text("\n".join(map(json.dumps, hist))); (d / "Analytics/Instagram/snapshots.jsonl").write_text("\n".join(map(json.dumps, snaps)))
        acct = d / "ig.json"; acct.write_text(json.dumps({"account_id": "ig"}))
        prof = d / "p.json"; prof.write_text(json.dumps({"primary": "financial_insight", "secondary": [], "tone": ["analytical"], "speaker_mode": "presenter"}))
        env = {**os.environ, "MASTERRUN_ROOT": str(d)}
        r = json.loads(run(S / "04-Style-Management/Scripts/recommend_style.py", "--profile", prof, "--account", acct, "--analytics", "Analytics", "--json", env=env).stdout)
        sc = {x["style"]: x for x in r["ranking"]}
        self.assertTrue(any("low confidence" in w for w in sc["Style-01-ScaleUp-Master"]["why"]))
        base = {x["style"]: x["score"] for x in json.loads(run(S / "04-Style-Management/Scripts/recommend_style.py", "--profile", prof, "--json", env=env).stdout)["ranking"]}
        self.assertAlmostEqual(sc["Style-01-ScaleUp-Master"]["score"] - base["Style-01-ScaleUp-Master"], 2.0, places=1)           # best performer +2
        self.assertAlmostEqual(sc["Style-03-Test-Variant"]["score"] - base["Style-03-Test-Variant"], -2.0, places=1)


class Analysis(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.t = Path(self.d) / "analysis/transcript.json"; self.t.parent.mkdir(); self.t.write_text(json.dumps(TRANSCRIPT))

    def test_facts_are_numbers_with_context_and_never_verified(self):
        j = json.loads(run(S / "01-Content-Analysis/Scripts/classify_content.py", self.t).stdout)
        vals = {f["value"] for f in j["facts"]}
        self.assertTrue({60000.0, 1946.0, 100.0, 500.0} <= vals)
        self.assertTrue(all(f["verified"] is False for f in j["facts"]))
        self.assertIn(j["primary"], json.load(open(ROOT / "References/Business-Playbook/taxonomy.json"))["categories"])

    def test_beats_use_neighbouring_numbers_and_flag_missing_data(self):
        j = json.loads(run(S / "01-Content-Analysis/Scripts/plan_beats.py", self.t, "--start", "0", "--end", "30").stdout)
        by = {b["meaning"]: b for b in j["beats"]}
        self.assertEqual(by["growth"]["template"], "BarGrowth")                        # two values said around it
        self.assertEqual(by["expansion"]["template"], "RouteMap"); self.assertIn("lat/lon of each", by["expansion"]["missing_data"])
        self.assertFalse(by["expansion"]["drawable_now"])                              # places need coordinates + a source
        self.assertEqual(by["lesson"]["template"], "LessonCard")

    def test_style_limits_remove_beats_outside_allowed_kinds(self):
        c = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json")); c["broll"]["first_seconds_clear"] = 2.0; c["broll"]["kinds"] = ["press-photo", "light-card"]
        sf = Path(tempfile.mkdtemp()) / "style-config.json"; sf.write_text(json.dumps(c))
        j = json.loads(run(S / "01-Content-Analysis/Scripts/plan_beats.py", self.t, "--start", "0", "--end", "30", "--style", sf).stdout)
        self.assertNotIn("RouteMap", {b["template"] for b in j["beats"]})              # a podcast style has no map beats
        for b in j["beats"]: self.assertGreaterEqual(b["start"], 2.0)                  # first seconds stay clear

    def test_moments_start_on_sentences_and_skip_promos(self):
        T = json.loads(json.dumps(TRANSCRIPT)); T["segments"].append({"id": 7, "start": 30, "end": 55, "text": "Use code SAVE for a discount, link in the description. Subscribe now."})
        self.t.write_text(json.dumps(T))
        j = json.loads(run(S / "02-Shorts-Extraction/Scripts/find_moments.py", self.t, "--min", "15", "--max", "35", "--top", "5").stdout)
        self.assertGreaterEqual(j["count"], 1)
        best = max(j["candidates"], key=lambda c: c["score"]); self.assertNotIn("code SAVE", best["transcript"])


class TranscribeEngine(unittest.TestCase):
    """The large-v3 engine is chosen only when it is really ready, and says what is missing otherwise (no network, no 3 GB download)."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); os.environ["MASTERRUN_ROOT"] = self.tmp.name; os.environ["HF_HUB_CACHE"] = str(Path(self.tmp.name) / "hub")
        self.m = load(S / "01-Content-Analysis/Scripts/transcribe.py", "transcribe_t")
    def tearDown(self):
        os.environ.pop("MASTERRUN_ROOT", None); os.environ.pop("HF_HUB_CACHE", None); self.tmp.cleanup()
    def test_not_ready_without_venv_and_says_why(self):
        self.assertFalse(self.m.mlx_ready()); self.assertIn(".venv", self.m.mlx_why())
    def test_missing_model_is_named_not_downloaded(self):
        v = Path(self.tmp.name) / ".venv/bin"; v.mkdir(parents=True); (v / "python").symlink_to(sys.executable)
        sub = subprocess.run([sys.executable, "-c", "import importlib.util,sys;sys.exit(0 if importlib.util.find_spec('mlx_whisper') else 1)"]).returncode
        why = self.m.mlx_why()
        self.assertTrue("not installed" in why or "not in the Hugging Face cache" in why)
        if sub == 0: self.assertIn("not in the Hugging Face cache", why)
    def test_explicit_mlx_engine_fails_clearly_when_not_ready(self):
        v = Path(self.tmp.name) / "a.mp4"; v.write_bytes(b"x")
        r = run(S / "01-Content-Analysis/Scripts/transcribe.py", v, Path(self.tmp.name) / "o", "--engine", "mlx", env={**os.environ})
        self.assertEqual(r.returncode, 2); self.assertIn("not ready", r.stderr)


class Captions(unittest.TestCase):
    """Roman-script captions: loops are trimmed, written captions are checked, and the renderer splits them by the style's group size."""
    def setUp(self):
        self.m = load(S / "06-Video-Editing/Scripts/caption_phrases.py", "caption_phrases_t")
        self.r = load(S / "06-Video-Editing/Scripts/render_short.py", "render_short_c")
        self.tmp = tempfile.TemporaryDirectory(); self.d = Path(self.tmp.name)
        self.ph = self.d / "p.json"
        self.ph.write_text(json.dumps({"duration": 10, "phrases": [
            {"i": 0, "start": 0.0, "end": 2.0, "telugu": "ముంబైలో", "telugu_looped": False, "english": "In Mumbai"},
            {"i": 1, "start": 2.2, "end": 4.0, "telugu": "", "telugu_looped": False, "english": "Do you know"}]}))
    def tearDown(self): self.tmp.cleanup()
    def chk(self, caps, *extra):
        c = self.d / "c.json"; c.write_text(json.dumps(caps))
        return run(S / "06-Video-Editing/Scripts/caption_phrases.py", "check", "--phrases", self.ph, "--captions", c, *extra)
    def test_loop_is_trimmed_and_flagged(self):
        t, looped = self.m.trim_loop("సార్ సార్ సార్ సార్ సార్ సార్"); self.assertTrue(looped); self.assertEqual(t, "సార్")
        self.assertFalse(self.m.trim_loop("నాకు కాల్ వచ్చింది సార్")[1])
    def test_good_captions_pass_and_write_resolved_file(self):
        out = self.d / "r.json"
        r = self.chk({"phrases": [{"i": 0, "text": "Mumbai lo Tappawallas", "confidence": "medium"}, {"i": 1, "text": "meeku telusa?", "confidence": "low"}]}, "--resolved", out, "--review", self.d / "rv.md")
        self.assertEqual(r.returncode, 0, r.stderr); self.assertIn("LOW", r.stderr)
        doc = json.loads(out.read_text()); self.assertEqual(doc["phrases"][0]["start"], 0.0); self.assertIn("Mumbai", (self.d / "rv.md").read_text())
    def test_telugu_script_is_refused(self):
        r = self.chk({"phrases": [{"i": 0, "text": "ముంబైలో", "confidence": "high"}]}); self.assertEqual(r.returncode, 1); self.assertIn("Telugu script", r.stderr)
    def test_overlap_empty_and_outside_are_errors(self):
        r = self.chk({"phrases": [{"i": 0, "text": "a b", "confidence": "high"}, {"i": 1, "start": 1.0, "end": 3.0, "text": "c d", "confidence": "high"}]}); self.assertEqual(r.returncode, 1)
        r = self.chk({"phrases": [{"i": 0, "text": "", "confidence": "high"}]}); self.assertEqual(r.returncode, 1)
        r = self.chk({"phrases": [{"i": 0, "start": 9.0, "end": 14.0, "text": "x y", "confidence": "high"}]}); self.assertEqual(r.returncode, 1)
    def test_too_fast_is_warned_not_failed(self):
        r = self.chk({"phrases": [{"i": 0, "text": "one two three four five six seven eight nine ten", "confidence": "high"}]}); self.assertEqual(r.returncode, 0); self.assertIn("too fast", r.stderr)
    def test_renderer_groups_phrases_by_style_size(self):
        cues = self.r.cues_from_phrases({"phrases": [{"start": 0, "end": 3, "text": "a b c d e f g"}]}, 3)
        self.assertEqual([c["text"] for c in cues], ["a b c", "d e f", "g"]); self.assertAlmostEqual(cues[-1]["end"], 3.0, places=2)
        fin = [{"start": 0, "end": 1, "text": "x"}]; self.assertEqual(self.r.cues_from_phrases(fin, 3), fin)


class SplitAndCards(unittest.TestCase):
    """Bugs found rendering the GTA test: a second split beat showed a black half; captions collided with a full-screen card's source line."""
    def setUp(self): self.r = load(S / "06-Video-Editing/Scripts/render_short.py", "render_short_s")
    def style(self, layout):
        return {"format": {"width": 1080, "height": 1920, "fps": 30}, "editing": {}, "visuals": {}, "broll": {"layout": layout, "split_pct": 50}, "typography": {"y_pct": 71}, "captions": {}}
    def test_every_split_beat_gets_its_own_speaker_copy(self):
        plan = {"broll": [{"start": 1, "end": 3, "file": "a.mp4", "kind": "graphic", "layout": "split"}, {"start": 5, "end": 7, "file": "b.mp4", "kind": "graphic", "layout": "split"}]}
        g, _ = self.r.video_graph(self.style("split"), {"w": 3840, "h": 2160}, plan, "x.ass", [], lambda t: t, 10, Path("."))
        self.assertIn("[alt]split=2[alt1][alt2]", g); self.assertIn("[alt1]overlay", g); self.assertIn("[alt2]overlay", g)
        self.assertEqual(g.count("[alt]split"), 1); self.assertNotIn("[alt]overlay", g)   # the label is consumed once, by the split
    def test_single_split_beat_still_works(self):
        plan = {"broll": [{"start": 1, "end": 3, "file": "a.mp4", "kind": "graphic", "layout": "split"}]}
        g, _ = self.r.video_graph(self.style("split"), {"w": 3840, "h": 2160}, plan, "x.ass", [], lambda t: t, 10, Path("."))
        self.assertIn("[alt]null[alt1]", g); self.assertIn("[alt1]overlay", g)
    def test_captions_drop_below_a_full_screen_card(self):
        plan = {"broll": [{"start": 2, "end": 5, "file": "c.mp4", "kind": "graphic", "layout": "full"}]}
        ass, _ = self.r.build_ass(self.style("full-screen") | {"typography": {"y_pct": 71, "caption_size": 66}, "captions": {"on_card_y_pct": True}}, 1080, 1920, [{"start": 3, "end": 4, "text": "on card"}, {"start": 6, "end": 7, "text": "off card"}], plan, 10)
        lines = [l for l in ass.splitlines() if l.startswith("Dialogue") and ",Cap," in l]
        self.assertIn("\\pos(540,1536)", lines[0]); self.assertNotIn("\\pos(540,1536)", lines[1])
    def test_card_can_be_moved_off_the_face(self):
        plan = {"broll": [{"start": 1, "end": 3, "file": "a.mp4", "kind": "graphic", "layout": "card", "y_pct": 42}]}
        g, _ = self.r.video_graph(self.style("card"), {"w": 3840, "h": 2160}, plan, "x.ass", [], lambda t: t, 10, Path("."))
        self.assertIn("overlay=64:806", g)   # 42% of 1920


class HouseStyle(unittest.TestCase):
    """The ScaleUp master style's devices, measured from the owner's edits."""
    @classmethod
    def setUpClass(cls):
        cls.r = load(S / "06-Video-Editing/Scripts/render_short.py", "render_short_h")
        cls.style = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json"))
    def test_title_hook_two_lines_second_in_accent(self):
        txt, _ = self.r.build_ass(self.style, 1080, 1920, [], {"hook": {"text": "IPL ki BYE BYE / PSL ki ENDUKU?", "seconds": 1.4}}, 30)
        line = [l for l in txt.splitlines() if ",Title," in l and l.startswith("Dialogue")][0]
        self.assertIn("\\pos(540,960)", line); self.assertIn("IPL ki BYE BYE\\N{\\c&H002A20E8}PSL ki ENDUKU?", line)
    def test_tag_lower_third_has_text_and_underline(self):
        txt, warn = self.r.build_ass(self.style, 1080, 1920, [], {"broll": [{"start": 1, "end": 3, "file": "x", "tag": "GB200 Compute Tray | Foxconn"}]}, 30)
        tags = [l for l in txt.splitlines() if ",Tag," in l]
        self.assertEqual(len(tags), 2); self.assertIn("GB200 Compute Tray", tags[0]); self.assertIn("\\p1}m 0 0", tags[1]); self.assertEqual(warn, [])
    def test_captions_keep_the_house_lane_over_cards(self):
        txt, _ = self.r.build_ass(self.style, 1080, 1920, [{"start": 3, "end": 4, "text": "on card"}], {"broll": [{"start": 2, "end": 5, "file": "c.mp4", "kind": "graphic"}]}, 10)
        self.assertNotIn("\\pos(540,1536)", txt)
    def test_logo_plates_blur_fit_push_and_dim_in_graph(self):
        plan = {"broll": [{"start": 1, "end": 3, "file": "a.jpg", "kind": "footage", "fit": "blur", "stamp": "DEC 8"}], "_logo_items": [{"start": 1, "end": 3, "file": "l.png", "pos": "top", "idx": 2}]}
        g, _ = self.r.video_graph(self.style, {"w": 1080, "h": 1920}, plan, "x.ass", [], lambda t: t, 10, Path("."))
        self.assertIn("boxblur=60:8", g); self.assertIn("color=black@0.28", g); self.assertIn("*(1+0.06*t/", g); self.assertIn("[2:v]fps=30", g); self.assertIn("y=364-h/2", g)
    def test_plate_is_a_white_rounded_rectangle(self):
        from PIL import Image
        d = Path(tempfile.mkdtemp()); Image.new("RGBA", (400, 100), (200, 0, 0, 255)).save(d / "l.png")
        self.r.make_plate(str(d / "l.png"), d / "p.png", 130)
        im = Image.open(d / "p.png"); self.assertEqual(im.height, 130); self.assertEqual(im.getpixel((0, 0))[3], 0); self.assertEqual(im.getpixel((10, im.height // 2))[:3], (255, 255, 255))
    def test_end_card_adds_the_handle_card(self):
        d = Path(tempfile.mkdtemp()); v = d / "v.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=1080x1920:r=30:d=1", "-f", "lavfi", "-i", "sine=f=440:d=1:sample_rate=48000",
                        "-ac", "2", "-shortest", "-c:v", "libx264", "-c:a", "aac", str(v)], check=True)
        sys.path.insert(0, str(S / "06-Video-Editing/Scripts")); import end_card
        end_card.append(str(v), "scaleup_bites", str(d / "o.mp4"), self.style)
        self.assertAlmostEqual(end_card.probe(str(d / "o.mp4"))["dur"], 3.0, delta=0.15)


class Permissions(unittest.TestCase):
    """Outside tools need the owner's yes per project, recorded, and checked by the scripts."""
    def test_grant_check_revoke_and_web_fetch_refuses_without_it(self):
        d = Path(tempfile.mkdtemp()); env = {**os.environ, "MASTERRUN_ROOT": str(d)}
        for sub in ("Projects", "Logs", "Config"): (d / sub).mkdir()
        (d / "Config/settings.json").write_text("{}")
        self.assertEqual(run(ROOT / "Integrations/Tools/mr.py", "new-project", "t", "--id", "T1", env=env).returncode, 0)
        chk = lambda: run(ROOT / "Integrations/Tools/mr.py", "permission", "check", "T1", "chrome-web", env=env).returncode
        self.assertEqual(chk(), 1)
        r = run(S / "05-Asset-Generation/Scripts/fetch_web_asset.py", "image", "https://example.com/a.jpg", "--project", "T1", "--beat", "b1", "--what", "x", env=env)
        self.assertNotEqual(r.returncode, 0); self.assertIn("NOT allowed", r.stderr + r.stdout)
        run(ROOT / "Integrations/Tools/mr.py", "permission", "grant", "T1", "chrome-web", "--note", "owner said yes in chat", env=env); self.assertEqual(chk(), 0)
        run(ROOT / "Integrations/Tools/mr.py", "permission", "revoke", "T1", "chrome-web", env=env); self.assertEqual(chk(), 1)
        self.assertNotEqual(run(ROOT / "Integrations/Tools/mr.py", "permission", "grant", "T1", "anything", env=env).returncode, 0)


class PlanCheck(unittest.TestCase):
    def test_chips_coverage_and_logging_are_enforced(self):
        d = Path(tempfile.mkdtemp()); img = d / "a.jpg"; img.write_bytes(b"x")
        plan = d / "p.json"; style = ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json"
        plan.write_text(json.dumps({"hook": {"text": "A / B"}, "broll": [{"start": 1, "end": 3, "file": str(img), "kind": "footage"}]}))
        r = run(S / "06-Video-Editing/Scripts/plan_check.py", plan, "--style", style, "--duration", "10")
        self.assertEqual(r.returncode, 1); self.assertIn("needs a label", r.stderr); self.assertIn("cut-aways cover 20%", r.stderr)
        plan.write_text(json.dumps({"hook": {"text": "A / B"}, "broll": [{"start": i * 1.0, "end": i * 1.0 + 0.6, "file": str(img), "kind": "footage", "chip": "x"} for i in range(10)]}))
        r = run(S / "06-Video-Editing/Scripts/plan_check.py", plan, "--style", style, "--duration", "10")
        self.assertEqual(r.returncode, 0, r.stderr); self.assertNotIn("cut-aways cover", r.stderr)


class Minimal(unittest.TestCase):
    """The owner's rule: one label at a time."""
    @classmethod
    def setUpClass(cls):
        cls.r = load(S / "06-Video-Editing/Scripts/render_short.py", "render_short_m")
        cls.style = json.load(open(ROOT / "Styles/Style-01-ScaleUp-Master/style-config.json"))
    def dl(self, txt, kind): return [l for l in txt.splitlines() if l.startswith("Dialogue") and f",{kind}," in l]
    def test_no_caption_under_the_title_hook(self):
        txt, _ = self.r.build_ass(self.style, 1080, 1920, [{"start": 0, "end": 1.0, "text": "under hook"}, {"start": 1.0, "end": 2.0, "text": "crosses end"}, {"start": 3, "end": 4, "text": "after"}],
                                  {"hook": {"text": "A / B", "seconds": 1.5}}, 10)
        caps = self.dl(txt, "Cap"); self.assertEqual(len(caps), 2); self.assertNotIn("under hook", txt); self.assertIn("0:00:01.50", caps[0])
    def test_stamp_beats_show_only_the_stamp(self):
        txt, _ = self.r.build_ass(self.style, 1080, 1920, [], {"broll": [{"start": 0, "end": 3, "file": "x", "chip": "Source", "tag": "Tag", "stamp": {"big": "$25 MILLION", "pill": "APPU"}}]}, 10)
        self.assertEqual(len(self.dl(txt, "Stamp")), 1); self.assertEqual(self.dl(txt, "Chip"), []); self.assertEqual(self.dl(txt, "Pill"), []); self.assertEqual(self.dl(txt, "Tag"), [])
    def test_chip_kept_when_no_stamp(self):
        txt, _ = self.r.build_ass(self.style, 1080, 1920, [], {"broll": [{"start": 0, "end": 3, "file": "x", "chip": "Mitchell Marsh"}]}, 10)
        self.assertEqual(len(self.dl(txt, "Chip")), 1)
    def test_logo_plate_replaces_a_pill(self):
        txt, _ = self.r.build_ass(self.style, 1080, 1920, [], {"logos": [{"start": 2, "end": 4, "file": "l.png"}], "pills": [{"start": 2.5, "end": 3.5, "text": "SAME GAME"}, {"start": 6, "end": 7, "text": "ALONE"}]}, 10)
        pills = self.dl(txt, "Pill"); self.assertEqual(len(pills), 1); self.assertIn("ALONE", pills[0])
    def test_plain_border_pictures_are_shown_whole(self):
        from PIL import Image, ImageDraw
        d = Path(tempfile.mkdtemp()); im = Image.new("RGB", (1170, 800), (0, 0, 0)); ImageDraw.Draw(im).rectangle([400, 200, 770, 600], fill=(255, 255, 255)); im.save(d / "plain.png")
        noisy = Image.effect_noise((1170, 800), 80).convert("RGB"); noisy.save(d / "noisy.png")
        self.assertTrue(self.r.plain_border(str(d / "plain.png"))); self.assertFalse(self.r.plain_border(str(d / "noisy.png")))
        g, _ = self.r.video_graph(self.style, {"w": 1080, "h": 1920}, {"broll": [{"start": 0, "end": 2, "file": "p.png", "kind": "footage", "fit": "contain"}]}, "x.ass", [], lambda t: t, 5, Path("."))
        self.assertIn("pad=1080:1920", g)


class OneShortPerAccount(unittest.TestCase):
    """A case study posts ONE short per account, in the account's own style."""
    def setUp(self):
        d = Path(tempfile.mkdtemp()); self.d = d; self.env = {**os.environ, "MASTERRUN_ROOT": str(d)}
        for sub in ("Projects", "Logs", "Config", "Publishing/Accounts"): (d / sub).mkdir(parents=True)
        (d / "Config/settings.json").write_text(json.dumps({"distribution": {"same_video_same_platform": "warn"}}))
        (d / "Styles").mkdir(); (d / "Styles/Style-01-ScaleUp-Master").symlink_to(ROOT / "Styles/Style-01-ScaleUp-Master")
        for aid, plat in (("ig-a", "instagram"), ("ig-b", "instagram"), ("ig-c", "instagram"), ("yt-a", "youtube")):
            (d / f"Publishing/Accounts/{aid}.json").write_text(json.dumps({"account_id": aid, "platform": plat, "handle": "@" + aid, "style": "Style-01-ScaleUp-Master", "caption_rules": {}}))
        mr_ = lambda *a: run(ROOT / "Integrations/Tools/mr.py", *a, env=self.env)
        mr_("new-project", "t", "--id", "T1")
        for sid in ("S1", "S2"): mr_("record", "T1", "shorts", sid, "--json", json.dumps({"start": 0, "end": 30, "hook": "h", "reason": "r"}))
        mr_("approve", "T1", "shorts", "--all")
        self.dist = lambda *a: run(S / "08-Content-Distribution/Scripts/distribution.py", *a, env=self.env)
    def asg(self): return json.loads((self.d / "Projects/T1/Approvals/assignments.json").read_text())
    def test_every_account_gets_one_short_and_platform_spreads_first(self):
        r = self.dist("assign", "T1"); self.assertEqual(r.returncode, 0, r.stderr)
        a = self.asg(); self.assertEqual(set(a), {"ig-a", "ig-b", "ig-c", "yt-a"})
        self.assertEqual({a["ig-a"], a["ig-b"]}, {"S1", "S2"})                       # two IG accounts get different shorts before any repeat
        self.assertIn('"renders_needed": 2', r.stdout)                                # 2 shorts x 1 style, not shorts x accounts
    def test_pins_and_missing_style(self):
        self.dist("assign", "T1", "--set", "ig-c=S2"); self.assertEqual(self.asg()["ig-c"], "S2")
        f = self.d / "Publishing/Accounts/ig-b.json"; x = json.loads(f.read_text()); x.pop("style"); f.write_text(json.dumps(x))
        r = self.dist("assign", "T1", "--clear"); self.assertNotEqual(r.returncode, 0); self.assertIn("without a style", r.stderr)
    def test_validate_refuses_two_posts_on_one_account_and_follows_policy(self):
        mf = self.d / "Projects/T1/manifest.json"; m = json.loads(mf.read_text())
        md = lambda c: {"caption": c}
        m["distribution"] = {"R1@ig-a": {"render_id": "R1", "account_id": "ig-a", "platform": "instagram", "metadata": md("one")},
                             "R2@ig-a": {"render_id": "R2", "account_id": "ig-a", "platform": "instagram", "metadata": md("two")}}
        mf.write_text(json.dumps(m)); r = self.dist("validate", "T1"); self.assertEqual(r.returncode, 1); self.assertIn("ONE short per account", r.stdout)
        m["distribution"] = {"R1@ig-a": {"render_id": "R1", "account_id": "ig-a", "platform": "instagram", "metadata": md("one")},
                             "R1@ig-b": {"render_id": "R1", "account_id": "ig-b", "platform": "instagram", "metadata": md("two")}}
        mf.write_text(json.dumps(m)); r = self.dist("validate", "T1"); self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("same video", r.stderr)
        (self.d / "Config/local.json").write_text(json.dumps({"distribution": {"same_video_same_platform": "refuse"}}))
        self.assertEqual(self.dist("validate", "T1").returncode, 1)
    def test_account_styles_tool(self):
        r = run(S / "08-Content-Distribution/Scripts/account_styles.py", "list", env=self.env); self.assertIn("Style-01-ScaleUp-Master: 4 account(s)", r.stdout)
        r = run(S / "08-Content-Distribution/Scripts/account_styles.py", "set", "Style-99-None", "ig-a", env=self.env); self.assertNotEqual(r.returncode, 0)


class EnvSecrets(unittest.TestCase):
    """The two private things (one Meta token, one Google client JSON) come from .env; scripts never print them."""
    def setUp(self):
        d = Path(tempfile.mkdtemp()); self.d = d
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("MR_SECRET_") and k not in ("META_ACCESS_TOKEN", "YOUTUBE_CLIENT_SECRET_FILE")}
        self.env["MASTERRUN_ROOT"] = str(d)
        for sub in ("Projects", "Logs", "Config", "Publishing/Accounts", "Publishing/Credentials"): (d / sub).mkdir(parents=True)
        (d / "Config/settings.json").write_text("{}")
    def get(self, name): return run(ROOT / "Integrations/Tools/mr.py", "secret", "get", name, env=self.env)
    def test_meta_token_youtube_json_and_channel_login(self):
        (self.d / ".env").write_text("# private\nMETA_ACCESS_TOKEN='EAAtest123'\nYOUTUBE_REFRESH_TOKEN_YT_SNAP=rt-1\nINSTAGRAM_ACCESS_TOKEN_IG_B=special\n")
        (self.d / "Publishing/Credentials/youtube_client_secret.json").write_text(json.dumps({"installed": {"client_id": "cid.apps", "client_secret": "csec"}}))
        self.assertEqual(self.get("instagram:ig-a:access-token").stdout.strip(), "EAAtest123")      # shared Meta token
        self.assertEqual(self.get("instagram:ig-b:access-token").stdout.strip(), "special")         # per-account override
        self.assertEqual(self.get("youtube:yt-anything:client-id").stdout.strip(), "cid.apps")
        self.assertEqual(self.get("youtube:yt-anything:client-secret").stdout.strip(), "csec")
        self.assertEqual(self.get("youtube:yt-snap:refresh-token").stdout.strip(), "rt-1")
        self.assertNotEqual(self.get("youtube:yt-other:refresh-token").returncode, 0)
        r = run(ROOT / "Integrations/Tools/mr.py", "secret", "has", "instagram:ig-a:access-token", env=self.env)
        self.assertIn("yes (.env", r.stdout); self.assertNotIn("EAAtest123", r.stdout)
    def test_env_write_is_private_and_replaces(self):
        sys_env = dict(os.environ); os.environ["MASTERRUN_ROOT"] = str(self.d)
        try:
            m = load(ROOT / "Integrations/Tools/mr.py", "mr_env")
            m.env_write("YOUTUBE_REFRESH_TOKEN_YT_A", "one"); m.env_write("YOUTUBE_REFRESH_TOKEN_YT_A", "two")
            txt = (self.d / ".env").read_text(); self.assertEqual(txt.count("YOUTUBE_REFRESH_TOKEN_YT_A"), 1); self.assertIn("=two", txt)
            self.assertEqual((self.d / ".env").stat().st_mode & 0o777, 0o600)
        finally:
            os.environ.clear(); os.environ.update(sys_env)
    def test_status_lists_missing_without_values(self):
        (self.d / "Publishing/Accounts/ig-a.json").write_text(json.dumps({"account_id": "ig-a", "platform": "instagram", "auth": {"keychain": {"access_token": "instagram:ig-a:access-token"}}}))
        (self.d / ".env").write_text("META_ACCESS_TOKEN=secretvalue\n")
        r = run(ROOT / "Integrations/Tools/mr.py", "secret", "status", env=self.env)
        self.assertIn("instagram: 1 of 1", r.stdout); self.assertNotIn("secretvalue", r.stdout)


if __name__ == "__main__":
    unittest.main()
