"""Selections, stale versions and revision batches must not change the wrong document."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_annotations as annotations
import studio_data as sd
import studio_quality as quality
import studio_worker as worker


class AnnotationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / "projects/alpha"
        sd.save(self.p / "project.json", {})
        self.path = "knowledge/3-seo/content/1-outlines/bai.md"
        self.file = self.p / self.path
        self.file.parent.mkdir(parents=True)
        self.file.write_text("---\nStatus: Outline\n---\n# Bài\n\nCần hiểu **rủi ro** trước khi đầu tư.\n")

    def data(self, quote="rủi ro", **kwargs):
        return {"path": self.path, "expected_hash": sd.sha(self.file), "note": "Giải thích cụ thể hơn", "reviewer": "Reviewer",
                "anchor": {"exact": quote, "start": 12, "end": 12 + len(quote.encode('utf-16-le')) // 2, "prefix": "Cần hiểu ", "suffix": " trước khi đầu tư."}, **kwargs}

    def test_comment_keeps_quote_version_and_does_not_modify_content(self):
        before = sd.sha(self.file)
        row = annotations.add(self.p, self.data())
        self.assertEqual(row["anchor"]["exact"], "rủi ro")
        self.assertEqual(row["hash"], before)
        self.assertEqual(sd.sha(self.file), before)
        self.assertEqual(annotations.for_document(self.p, self.path)[0]["anchor_status"], "current")

    def test_stale_and_invented_quotes_are_rejected(self):
        data = self.data()
        self.file.write_text("# Bản mới\n")
        with self.assertRaises(sd.StudioError): annotations.add(self.p, data)
        with self.assertRaises(sd.StudioError): annotations.add(self.p, self.data("Không tồn tại"))
        self.assertEqual(annotations.all_comments(self.p), [])

    def test_comment_from_previous_version_cannot_be_sent_silently(self):
        row = annotations.add(self.p, self.data())
        self.file.write_text("# Bản mới\nNội dung đã đổi.")
        self.assertEqual(annotations.for_document(self.p, self.path)[0]["anchor_status"], "previous_version")
        with self.assertRaises(sd.StudioError): annotations.pending(self.p, self.path, [row["id"]], sd.sha(self.file))
        updated = annotations.update(self.p, {"path": self.path, "expected_hash": sd.sha(self.file), "id": row["id"], "operation": "resolve"})
        self.assertEqual(updated["state"], "resolved")

    def test_another_document_cannot_use_comment_ids(self):
        row = annotations.add(self.p, self.data())
        other = "knowledge/3-seo/content/1-outlines/khac.md"
        (self.p / other).write_text(self.file.read_text())
        with self.assertRaises(sd.StudioError): annotations.pending(self.p, other, [row["id"]], sd.sha(self.p / other))

    def test_batch_revision_runs_once_checks_result_and_waits_for_human_review(self):
        one = annotations.add(self.p, self.data())
        two = annotations.add(self.p, self.data(anchor=None, note="Rút ngắn toàn bài"))
        before = sd.sha(self.file)
        def fake_agent(proot, rid):
            request_file, req = sd.request_by_id(proot, rid)
            self.assertEqual(req["skill"], "revise")
            feedback = sd.load(request_file.parent / "feedback.json")
            self.assertEqual(len(feedback["annotations"]), 2)
            self.assertEqual(feedback["hash"], before)
            self.file.write_text("# Bản sửa\nGiải thích mới.")
            return {"request_id": rid, "blocked": False}
        with patch.object(worker, "run_agent", side_effect=fake_agent) as agent, patch.object(worker, "qa_file", return_value={"passed": True}) as qa:
            result = worker.action(self.p, "revise_annotations", {"path": self.path, "expected_hash": before, "annotation_ids": [one["id"], two["id"]]})
        agent.assert_called_once(); qa.assert_called_once()
        self.assertTrue(result["annotations_ready"])
        self.assertEqual({r["state"] for r in annotations.all_comments(self.p)}, {"ready_for_review"})
        self.assertEqual({r["hash"] for r in annotations.all_comments(self.p)}, {before})

    def test_failed_agent_reopens_comments(self):
        row = annotations.add(self.p, self.data())
        with patch.object(worker, "run_agent", side_effect=sd.StudioError("Agent failed")):
            with self.assertRaises(sd.StudioError): worker.action(self.p, "revise_annotations", {"path": self.path, "expected_hash": sd.sha(self.file), "annotation_ids": [row["id"]]})
        self.assertEqual(annotations.all_comments(self.p)[0]["state"], "open")

    def test_cancelling_revision_releases_comments_and_request(self):
        row = annotations.add(self.p, self.data())
        req = sd.create_request(self.p, {"kind": "seo", "title": "Sửa", "brief": "Sửa theo nhận xét"})
        f, raw = sd.request_by_id(self.p, req["id"]);raw["status"]="Agent đang làm";sd.save(f,raw)
        annotations.set_state(self.p, [row["id"]], "queued", request_id=req["id"])
        annotations.release_cancelled(self.p, [row["id"]])
        self.assertEqual(annotations.all_comments(self.p)[0]["state"], "open")
        self.assertEqual(sd.request_by_id(self.p, req["id"])[1]["status"], "Đã dừng lượt sửa")

    def test_automatic_quality_result_is_bound_to_hash(self):
        with patch.object(worker, "command", return_value={"passed": True, "output": "PASS"}) as check:
            one = worker.qa_file(self.p, self.path)
            two = worker.qa_file(self.p, self.path)
            self.assertEqual(one["hash"], two["hash"])
            self.assertEqual(check.call_count, 1)
            self.file.write_text("# Nội dung mới\n")
            self.assertIsNone(quality.read(self.p, self.path))
            worker.qa_file(self.p, self.path)
            self.assertEqual(check.call_count, 2)

    def test_agent_output_is_checked_automatically_before_review(self):
        req = sd.create_request(self.p, {"kind": "seo", "target": "bai", "title": "Bài", "brief": "Outline"})
        file, _ = sd.request_by_id(self.p, req["id"])
        sd.save(file.parent / "outputs.json", {"seo_slug": "bai", "outcome": {"state": "waiting_review", "message": "Outline ready"}})
        with patch.object(worker.shutil, "which", return_value="codex"), patch.object(worker.subprocess, "Popen") as proc, patch.object(worker, "qa_file", return_value={"passed": False, "output": "FAIL"}) as check:
            proc.return_value.returncode = 0
            result = worker.run_agent(self.p, req["id"])
        check.assert_called_once()
        self.assertTrue(result["blocked"])
        self.assertEqual(result["outcome"]["code"], "qa_failed")


if __name__ == "__main__": unittest.main()
