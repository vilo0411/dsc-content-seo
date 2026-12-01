"""Local Studio behavior: project isolation, review versions, scheduling and HTTP boundary."""
import http.client
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_data as sd
import studio_worker as sw
import marketing_studio as ms


class StudioFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for slug in ("alpha", "beta"):
            p = self.root / "projects" / slug
            sd.save(p / "project.json", {"slug": slug, "name": slug})
            (p / "knowledge/4-channels/social").mkdir(parents=True)
            (p / "knowledge/4-channels/social/copy.md").write_text("# Bản nháp\n", encoding="utf-8")
        self.p = sd.project("alpha", self.root)

    def channel(self):
        return sd.save_channel(self.p, {"name": "Kiến thức", "goal": "Giải thích kiến thức", "platforms": [{"platform": "facebook"}]})

    def schedule_data(self):
        ch = self.channel()
        return dict(title="Đăng bài", channel_id=ch["id"], platform="facebook", scheduled_at="2026-12-01T09:00:00+07:00")


class StudioTest(StudioFixture):
    def test_paths_cannot_leave_selected_project(self):
        for path in ("../beta/project.json", "knowledge/../../beta/project.json", "knowledge/raw/secrets.json", "knowledge/.secret"):
            with self.subTest(path=path), self.assertRaises(sd.StudioError): sd.file_path(self.p, path)
        with self.assertRaises(sd.StudioError): sd.project("../beta", self.root)

    def test_symlink_read_and_write_escape_rejected(self):
        (self.p / "knowledge/escape").symlink_to(self.root / "projects/beta/knowledge", target_is_directory=True)
        with self.assertRaises(sd.StudioError): sd.file_path(self.p, "knowledge/escape/4-channels/social/copy.md")
        (self.p / "knowledge/4-channels/channels").symlink_to(self.root / "projects/beta", target_is_directory=True)
        with self.assertRaises(sd.StudioError): self.channel()

    def test_requests_store_channel_context_and_stay_isolated(self):
        ch = self.channel()
        row = sd.create_request(self.p, {"kind": "creative", "title": "Ảnh social", "brief": "Dựng carousel", "channel_id": ch["id"]})
        self.assertEqual(row["skill"], "creative")
        self.assertIn("Giải thích kiến thức", (self.p / "knowledge/work-requests" / row["id"] / "brief.md").read_text())
        self.assertEqual(len(sd.requests(self.p)), 1)
        self.assertEqual(sd.requests(sd.project("beta", self.root)), [])
        with self.assertRaises(sd.StudioError): sd.request_by_id(sd.project("beta", self.root), row["id"])

    def test_campaign_traversal_rejected(self):
        with self.assertRaises(sd.StudioError):
            sd.create_request(self.p, {"kind": "seo", "title": "Bài", "brief": "Viết", "campaign_id": "../../../../beta"})

    def test_manual_schedule_requires_configured_platform_and_timezone(self):
        data = self.schedule_data()
        row = sd.schedule(self.p, data)
        self.assertEqual(row["status"], "Planned")
        for changes in ({"platform": "tiktok"}, {"scheduled_at": "2026-12-01T09:00"}, {"status": "Posted"}, {"status": "PublishNow"}):
            with self.subTest(changes=changes), self.assertRaises(sd.StudioError): sd.schedule(self.p, {**data, **changes})
        posted = sd.schedule(self.p, {**data, "id": row["id"], "status": "Posted", "published_url": "https://example.com/post/1"})
        self.assertEqual(posted["status"], "Posted")
        self.assertEqual(len(sd.publications(self.p)), 1)

    def test_final_files_readonly(self):
        self.assertFalse(sd.editable(self.p, self.p / "knowledge/3-seo/content/3-finalized/Final-bai.md"))
        self.assertFalse(sd.editable(self.p, self.p / "knowledge/4-channels/social/approved/copy.md"))
        self.assertTrue(sd.editable(self.p, self.p / "knowledge/4-channels/social/copy.md"))

    def test_format_suggestions_use_catalog_and_goal(self):
        catalog = [{"id": "009", "name": "Terminal"}, {"id": "042", "name": "Bauhaus"}]
        rows = sd.suggested_formats({"goal": "Bản tin số liệu"}, catalog)
        self.assertEqual([x["id"] for x in rows], ["009"])
        self.assertEqual(sd.suggested_formats({"goal": "Bản tin"}, []), [])

    def test_concurrent_edit_does_not_overwrite(self):
        file = self.p / "knowledge/4-channels/social/copy.md"
        with patch("activity_log.emit"), patch.object(sw, "qa_file") as qa:
            with self.assertRaises(sd.StudioError):
                sw.action(self.p, "save_document", {"path": sd.rel(self.p, file), "content": "Nội dung mới", "note": "Sửa", "expected_hash": "old"})
            self.assertIn("Bản nháp", file.read_text())
            qa.assert_not_called()

    def test_save_preserves_backup_and_reports_failed_qa(self):
        file = self.p / "knowledge/4-channels/social/copy.md"
        old = sd.sha(file)
        with patch("activity_log.emit"), patch.object(sw, "qa_file", return_value={"passed": False}):
            result = sw.action(self.p, "save_document", {"path": sd.rel(self.p, file), "content": "# Đã sửa", "note": "Sửa tiêu đề", "expected_hash": old})
        self.assertTrue(result["saved"])
        self.assertFalse(result["qa"]["passed"])
        self.assertTrue((self.p / "cache/studio/backups" / (old + ".md")).is_file())

    def test_creative_review_rejects_changed_version(self):
        file = self.p / "knowledge/4-channels/social/design.json"
        sd.save(file, {"version": 2})
        with patch("activity_log.emit"), patch.object(sw, "must") as command:
            with self.assertRaises(sd.StudioError):
                sw.action(self.p, "approve_creative", {"path": sd.rel(self.p, file), "expected_hash": "old", "confirmed": True, "note": "Đã xem"})
            command.assert_not_called()

    def test_creative_hash_covers_rendered_files_and_copy(self):
        file = self.p / "knowledge/4-channels/social/creatives/design.json"
        sd.save(file, {"version": 1, "source": "copy.md"})
        sd.save(file.parent / "v1/qa.json", {"passed": True})
        png = file.parent / "v1/one.png"; png.write_bytes(b"image1")
        before = sd.review_hash(self.p, file)
        png.write_bytes(b"image2")
        after = sd.review_hash(self.p, file)
        self.assertNotEqual(before, after)
        (file.parent.parent / "copy.md").write_text("Changed source")
        self.assertNotEqual(after, sd.review_hash(self.p, file))

    def test_seo_edit_logs_before_writing_and_checks_quality(self):
        file = self.p / "knowledge/3-seo/content/2-drafts/Draft-bai.md"
        file.parent.mkdir(parents=True)
        file.write_text("---\nCreated: 2026-01-01\nUpdated: 2026-01-01\n---\nBản cũ")
        def record(script, *args):
            self.assertEqual(script, "revision_log.py")
            self.assertIn("Bản cũ", file.read_text())
            return {"passed": True}
        with patch("activity_log.emit"), patch.object(sw, "must", side_effect=record), patch.object(sw, "qa_file", return_value={"passed": True}) as qa:
            sw.action(self.p, "save_document", {"path": sd.rel(self.p, file), "content": "---\nUpdated: 2026-01-01\n---\nBản mới", "note": "Theo feedback", "expected_hash": sd.sha(file)})
            qa.assert_called_once()
        self.assertIn("Updated: " + sd.now()[:10], file.read_text())

    def test_proposal_approval_delegates_full_workflow(self):
        file = self.p / "knowledge/3-seo/content/1-outlines/Proposal-bai.md"
        file.parent.mkdir(parents=True); file.write_text("# Proposal")
        with patch("activity_log.emit"), patch.object(sw, "run_agent", return_value={"message": "queued"}) as agent, patch.object(sw, "must") as command:
            sw.action(self.p, "approve_seo", {"path": sd.rel(self.p, file), "confirmed": True, "expected_hash": sd.sha(file), "author_changes": "không"})
            agent.assert_called_once()
            command.assert_not_called()
        self.assertEqual(sd.requests(self.p)[0]["skill"], "approve")


class HttpTest(StudioFixture):
    def setUp(self):
        super().setUp()
        self.calls = []
        def runner(project, action, data):
            self.calls.append((project, action, data))
            if action == "snapshot": return {"project": project}
            return {"passed": True}
        self.app = ms.App(self.root, runner=runner)
        self.server = ms.ThreadingHTTPServer(("127.0.0.1", 0), ms.Handler)
        self.server.app = self.app
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.shutdown)

    def shutdown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join()
        self.app.pool.shutdown(wait=True)

    def request(self, path, method="GET", data=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1])
        c.request(method, path, body=json.dumps(data) if data is not None else None, headers=headers or {})
        r = c.getresponse(); result = (r.status, dict(r.getheaders()), r.read()); c.close(); return result

    def auth(self):
        return {"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{self.server.server_address[1]}", "X-Studio-Token": self.app.token}

    def test_http_project_selection_isolated(self):
        for slug in ("alpha", "beta"):
            code, _, body = self.request(f"/api/projects/{slug}/snapshot")
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(body)["project"], slug)
        self.assertFalse((self.root / ".active-project").exists())

    def test_http_writes_need_origin_token_and_known_action(self):
        path = "/api/projects/alpha/actions"; data = {"action": "run_shell", "data": {"command": "echo test"}}
        self.assertEqual(self.request(path, "POST", data)[0], 403)
        self.assertEqual(self.request(path, "POST", data, {**self.auth(), "Origin": "https://example.com"})[0], 403)
        self.assertEqual(self.request(path, "POST", data, self.auth())[0], 400)
        self.assertEqual(self.calls, [])

    def test_http_document_hash_and_video_range(self):
        code, _, body = self.request("/api/projects/alpha/file-info?path=knowledge/4-channels/social/copy.md")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["hash"], sd.sha(self.p / "knowledge/4-channels/social/copy.md"))
        file = self.p / "knowledge/4-channels/social/out.mp4"; file.write_bytes(b"0123456789")
        code, headers, body = self.request("/files/alpha/knowledge/4-channels/social/out.mp4", headers={"Range": "bytes=2-5"})
        self.assertEqual((code, body, headers["Content-Range"]), (206, b"2345", "bytes 2-5/10"))
        self.assertEqual(self.request("/files/alpha/knowledge/../../beta/project.json")[0], 400)

    def test_duplicate_tasks_do_not_start_twice(self):
        gate = threading.Event(); entered = threading.Event()
        def runner(*args): entered.set(); gate.wait(3); return {"passed": True}
        self.app.runner = runner
        first = self.app.enqueue("alpha", "qa", {"path": "copy.md"})
        self.assertTrue(entered.wait(1))
        second = self.app.enqueue("alpha", "qa", {"path": "copy.md"})
        gate.set()
        self.assertEqual(first["task"]["id"], second["task"]["id"])
        self.assertTrue(second["duplicate"])


if __name__ == "__main__": unittest.main()
