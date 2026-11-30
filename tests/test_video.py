"""Behavioral checks for project isolation, approvals and engine failures; no live TTS calls."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import video
import video_tts
import campaign
import activity_log


class VideoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / "projects/fixture"
        self.project.mkdir(parents=True)
        self.cfg = {"host": "https://fixture.example", "primary_cta_path": "/start", "own_domains": ["fixture.example"]}
        for name, value in (("PROOT", self.project), ("PROJECT", "fixture"), ("CFG", self.cfg)):
            p = patch.object(video, name, value); p.start(); self.addCleanup(p.stop)
        self.source = self.project / "source.md"
        self.source.write_text("Nguồn nội bộ đã kiểm chứng", encoding="utf-8")
        self.job = video.new_job("fixture", "Video thử", str(self.source))
        self.v = self.job / "v1"
        self.script = {"title": "Video thử", "cta_url": "https://fixture.example/start", "scenes": [
            {"heading": "Chuẩn bị trước khi bắt đầu", "text": "Đọc thông tin", "narration": "Đọc thông tin trước khi bắt đầu.",
             "duration": 30, "sources": []}]}
        video.write_json(self.v / "script.json", self.script)

    def script_approved(self):
        self.assertTrue(video.qa(self.job, "script")["passed"])
        video.approve(self.job, "script", "test reviewer", "Test fixture, not production approval")

    def prepared(self):
        self.script_approved()
        brand = self.project / "knowledge/1-brand/brand.json"
        brand.parent.mkdir(parents=True)
        video.write_json(brand, {"fixture": True})
        video.write_json(self.v / "brand.json", {"fixture": True})
        video.write_json(self.v / "prepared.json", {"script_hash": video.script_hash(self.v), "engine": video.read_json(video.ENGINE_SPEC)})
        (self.v / "scene/index.html").write_text("scene")
        video.write_json(self.v / "render.json", {"ok": True})
        (self.v / "out.mp4").write_bytes(b"fake mp4 for gate test")
        video.write_json(self.v / "render-input.json", {"hash": video.tree_hash(self.v)})

    def test_new_is_scoped_and_does_not_overwrite(self):
        self.assertEqual(video.find("fixture"), self.job)
        with self.assertRaises(FileExistsError):
            video.new_job("fixture", "Other", str(self.source))
        outside = self.root / "other.md"; outside.write_text("other")
        with self.assertRaises(ValueError):
            video.new_job("other", "Other", str(outside))

    def test_symlink_escape_is_rejected(self):
        link = self.project / "linked.md"; link.symlink_to(self.root / "outside.md")
        with self.assertRaises(ValueError): video.input_file(link)

    def test_other_project_manifest_is_rejected(self):
        m = video.read_json(self.job / "job.json"); m["project"] = "other"
        video.write_json(self.job / "job.json", m)
        with self.assertRaises(ValueError): video.find("fixture")

    def test_cannot_build_before_script_approval(self):
        with self.assertRaises(ValueError): video.prepare(self.job)
        with self.assertRaises(ValueError): video.run_media(self.job, "render")

    def test_script_change_invalidates_approval(self):
        self.script_approved()
        self.script["scenes"][0]["heading"] = "Đổi tiêu đề"
        video.write_json(self.v / "script.json", self.script)
        with self.assertRaises(ValueError): video.require_script(self.job)
        self.assertIn("cần duyệt lại", video.summary()[0]["status"])

    def test_qa_two_round_limit_and_idempotence(self):
        self.script["scenes"][0]["heading"] = ""
        video.write_json(self.v / "script.json", self.script)
        self.assertFalse(video.qa(self.job, "script")["passed"])
        video.qa(self.job, "script")
        self.assertEqual(video.read_json(self.job / "job.json")["qa_rounds"]["script"], 1)
        self.script["scenes"][0]["text"] = "Thay đổi"
        video.write_json(self.v / "script.json", self.script); video.qa(self.job, "script")
        self.script["scenes"][0]["text"] = "Thay đổi lần nữa"
        video.write_json(self.v / "script.json", self.script)
        with self.assertRaisesRegex(ValueError, "hai vòng"): video.qa(self.job, "script")

    def test_numbers_need_existing_whitelisted_source(self):
        self.script["scenes"][0]["text"] = "Kiểm tra 3 thông tin"
        video.write_json(self.v / "script.json", self.script)
        self.assertTrue(any("cần nguồn" in x for x in video.script_issues(self.job)[0]))
        self.script["scenes"][0]["sources"] = ["https://untrusted.example/facts"]
        video.write_json(self.v / "script.json", self.script)
        self.assertTrue(any("whitelist" in x for x in video.script_issues(self.job)[0]))
        self.script["scenes"][0]["sources"] = [str(self.source)]
        video.write_json(self.v / "script.json", self.script)
        self.assertFalse(video.script_issues(self.job)[0])

    def test_content_claims_and_duration_fail(self):
        self.script["scenes"][0].update(narration="Cam kết lợi nhuận", duration=15)
        video.write_json(self.v / "script.json", self.script)
        errors = video.script_issues(self.job)[0]
        self.assertTrue(any("COMP-promise" in x for x in errors))
        self.assertTrue(any("thời lượng" in x for x in errors))

    def test_render_failure_sets_error(self):
        self.prepared()
        with patch.object(video, "bridge", side_effect=RuntimeError("engine timeout")):
            with self.assertRaises(RuntimeError): video.run_media(self.job, "render")
        self.assertEqual(video.read_json(self.job / "job.json")["status"], "Lỗi engine")

    def test_silent_render_is_not_approvable(self):
        self.prepared()
        with patch.object(video, "bridge", return_value={"ok": True, "issues": ["Thiếu audio stream"]}):
            self.assertFalse(video.qa(self.job, "video")["passed"])
        with self.assertRaises(ValueError): video.approve(self.job, "video", "test", "watched")

    def test_inputs_changing_after_render_fail_qa(self):
        self.prepared()
        (self.v / "scene/index.html").write_text("new scene")
        with patch.object(video, "bridge", return_value={"ok": True, "issues": []}):
            self.assertFalse(video.qa(self.job, "video")["passed"])

    def test_approved_video_is_immutable_and_revision_starts_fresh(self):
        self.prepared()
        with patch.object(video, "bridge", return_value={"ok": True, "issues": []}):
            self.assertTrue(video.qa(self.job, "video")["passed"])
        with self.assertRaises(ValueError): video.approve(self.job, "video", "test", "")
        video.approve(self.job, "video", "test", "Test fixture watched and checked")
        with self.assertRaises(ValueError): video.run_media(self.job, "render")
        with self.assertRaises(ValueError): video.prepare(self.job)
        new = video.revise(self.job, "User requested a new brief")
        self.assertEqual(new.name, "v2")
        self.assertTrue((self.v / "approved/out.mp4").exists())
        self.assertIsNone(video.read_json(self.job / "job.json")["script_approval"])

    def test_exclusive_lock(self):
        with video.locked(self.job):
            with self.assertRaises(ValueError):
                with video.locked(self.job): pass
        self.assertFalse((self.job / ".lock").exists())

    def test_campaign_counts_video_jobs_not_render_artifacts(self):
        base = self.project / "knowledge/6-campaigns"
        job = base / "CMP-261129-example"
        (job / "video/VID-example").mkdir(parents=True)
        (job / "brief.md").write_text("Status: Brief")
        (job / "video/VID-example/job.json").write_text("{}")
        (job / "video/random.mp4").write_bytes(b"video")
        self.assertEqual(campaign.summary(base)[0]["files"]["video"], 1)

    def test_classify_video_activity(self):
        self.assertEqual(activity_log.classify("knowledge/4-channels/video/VID-x/v1/script.json")[0], "video")
        self.assertEqual(activity_log.classify("knowledge/6-campaigns/CMP-x/video/VID-x/job.json")[0], "video")

    def test_dashboard_shows_script_gate_and_review_link(self):
        import build_work_dashboard as dashboard
        import registry
        self.assertTrue(video.qa(self.job, "script")["passed"])
        video.review_page(self.job)
        with patch.object(dashboard, "PROOT", self.project), patch.object(registry, "load", return_value=[]), \
                patch.object(campaign, "summary", return_value=[]):
            result = dashboard.channels_view([], {"counts": {}, "labels": activity_log.DOMAIN_LABEL})
        card = next(c for c in result["cards"] if c["domain"] == "video")
        pending = next(p for p in result["pending"] if p["domain"] == "video")
        self.assertIn("review.html", card["reviews"][0]["path"])
        self.assertIn("--stage script", pending["cmd"])

    def test_malformed_schema_reports_errors(self):
        for data in ([], {"title": None, "scenes": []}, {"title": "x", "scenes": [None]},
                     {"title": "x", "scenes": [{"duration": 30, "heading": 4}]}):
            video.write_json(self.v / "script.json", data)
            self.assertTrue(video.script_issues(self.job)[0])


class TTSTest(unittest.TestCase):
    def test_unknown_provider_and_empty_text_fail(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): video_tts.synthesize("text", Path(d), provider="google")
            with self.assertRaises(ValueError): video_tts.synthesize("", Path(d))

    def test_cache_reuse_and_voice_separation(self):
        with tempfile.TemporaryDirectory() as d:
            def run(args, **kwargs):
                Path(args[args.index("--write-media")+1]).write_bytes(b"audio")
                return type("R", (), {"returncode": 0, "stderr": ""})()
            with patch.object(video_tts.subprocess, "run", side_effect=run) as proc, patch.object(video_tts, "probe_duration", return_value=2):
                a = video_tts.synthesize("xin chào", Path(d))
                b = video_tts.synthesize("xin chào", Path(d))
                c = video_tts.synthesize("xin chào", Path(d), voice="vi-VN-HoaiMyNeural")
                self.assertEqual(a["file"], b["file"])
                self.assertNotEqual(a["file"], c["file"])
                self.assertEqual(proc.call_count, 2)

    def test_failed_tts_does_not_cache_silence(self):
        with tempfile.TemporaryDirectory() as d:
            r = type("R", (), {"returncode": 1, "stderr": "network unavailable"})()
            with patch.object(video_tts.subprocess, "run", return_value=r):
                with self.assertRaises(RuntimeError): video_tts.synthesize("text", Path(d))
            self.assertFalse(list(Path(d).glob("*.mp3")))


if __name__ == "__main__":
    unittest.main()
