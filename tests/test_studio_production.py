"""Production requests bind only to verified artifacts in their project."""
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_data as sd
import studio_production as production
import studio_workflow as workflow
import marketing_studio


class ProductionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / "projects/alpha"
        sd.save(self.p / "project.json", {})
        self.article = {"id": "bai", "slug": "bai", "docs": [{"path": "knowledge/3-seo/content/1-outlines/Outline-bai.md"}]}

    def request(self, **kwargs):
        row = sd.create_request(self.p, dict(kind="seo", title="Chủ đề", brief="Lên dàn ý", **kwargs))
        return self.p / "knowledge/work-requests" / row["id"]

    def test_manifest_resolves_actual_slug_and_ignores_unknown_target(self):
        folder = self.request()
        sd.save(folder / "outputs.json", {"seo_slug": "bai"})
        rows = sd.requests(self.p)
        production.attach(self.p, rows, [self.article], [])
        self.assertEqual(rows[0]["production"], {"kind": "seo", "id": "bai"})
        sd.save(folder / "outputs.json", {"seo_slug": "other-project-bai"})
        rows = sd.requests(self.p)
        production.attach(self.p, rows, [self.article], [])
        self.assertNotIn("production", rows[0])

    def test_legacy_exact_path_matches_but_similar_title_does_not(self):
        folder = self.request()
        result = folder / "result.md"
        result.write_text("# Bài tương tự")
        rows = sd.requests(self.p)
        production.attach(self.p, rows, [self.article], [])
        self.assertNotIn("production", rows[0])
        result.write_text(self.article["docs"][0]["path"])
        rows = sd.requests(self.p)
        production.attach(self.p, rows, [self.article], [])
        self.assertEqual(rows[0]["production"]["id"], "bai")

    def test_explicit_continuation_binds_before_agent_runs(self):
        self.request(target="bai")
        rows = sd.requests(self.p)
        production.attach(self.p, rows, [self.article], [])
        self.assertEqual(rows[0]["production"]["id"], "bai")

    def test_ambiguous_results_and_invalid_manifests_stay_unbound(self):
        folder = self.request()
        other = {"id": "khac", "slug": "khac", "docs": [{"path": "knowledge/3-seo/content/1-outlines/Outline-khac.md"}]}
        (folder / "result.md").write_text(self.article["docs"][0]["path"] + "\n" + other["docs"][0]["path"])
        for manifest in ([], "wrong", {"seo_slug": "../beta"}):
            sd.save(folder / "outputs.json", manifest)
            rows = sd.requests(self.p)
            production.attach(self.p, rows, [self.article, other], [])
            self.assertNotIn("production", rows[0])

    def test_target_traversal_rejected(self):
        with self.assertRaises(sd.StudioError):
            self.request(target="../../beta")

    def test_binding_does_not_invalidate_edit_version(self):
        self.request(target="bai")
        rows = sd.requests(self.p)
        original = workflow.token(rows[0])
        production.attach(self.p, rows, [self.article], [])
        self.assertEqual(workflow.token(rows[0]), original)

    def test_tasks_keep_destination_without_storing_editor_content(self):
        release = threading.Event()
        app = marketing_studio.App(self.p.parent.parent, runner=lambda *args: release.wait(2))
        try:
            one = app.enqueue("alpha", "qa", {"path": "knowledge/outline.md", "content": "private editor text"})["task"]
            two = app.enqueue("alpha", "render_video", {"ref": "VID-test"})["task"]
            self.assertEqual(one["context"], {"path": "knowledge/outline.md"})
            self.assertEqual(two["context"], {"ref": "VID-test"})
            self.assertNotEqual(one["created"], two["created"])
            self.assertEqual(app.tasks("alpha")[0]["id"], two["id"])
        finally:
            release.set()
            app.pool.shutdown(wait=True)


if __name__ == "__main__":
    unittest.main()
