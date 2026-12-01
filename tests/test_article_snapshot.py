"""Tests for scripts/article_snapshot.py.  Run: python -m unittest discover tests"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import article_snapshot as snap  # noqa: E402


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self._orig = (snap.ROOT, snap.CONTENT, snap.ARCHIVE, snap.LEDGER, snap.SOURCES)
        snap.ROOT = root
        snap.CONTENT = root / "knowledge/3-seo/content"
        snap.ARCHIVE = snap.CONTENT / "archive"
        snap.LEDGER = root / "knowledge/3-seo/logs/publish-ledger.csv"
        snap.SOURCES = {
            "outline": [snap.CONTENT / "1-outlines" / "{slug}.md"],
            "gate2": [snap.CONTENT / "2-drafts" / "Draft-{slug}.md"],
            "final": [snap.CONTENT / "3-finalized" / "Final-{slug}.md"],
        }
        for d in ("1-outlines", "2-drafts", "3-finalized"):
            (snap.CONTENT / d).mkdir(parents=True)

        self._orig_merged = snap._MERGED
        snap._MERGED = {}   # tests never read the real registry

    def tearDown(self):
        snap.ROOT, snap.CONTENT, snap.ARCHIVE, snap.LEDGER, snap.SOURCES = self._orig
        snap._MERGED = self._orig_merged
        self.tmp.cleanup()

    def test_merged_slug_final_is_optimize_round_of_target(self):
        # rewrite drafted as `new`, published on the old URL `old` (registry: new Merged → old)
        snap._MERGED = {"new": "old"}
        snap.write_ledger({"old": {c: "" for c in snap.LEDGER_COLS} | {"slug": "old", "final": "2026-01-01",
                                                                        "first_live": "seed"}})
        (snap.CONTENT / "1-outlines/new.md").write_text("# Outline", encoding="utf-8")
        (snap.CONTENT / "2-drafts/Draft-new.md").write_text("Bài.", encoding="utf-8")
        (snap.CONTENT / "3-finalized/Final-new.md").write_text("Bài.", encoding="utf-8")
        for stage in ("outline", "gate2", "final"):
            self.assertEqual(self._quiet(snap.snapshot, "new", stage)[0], 0)
        snap.stamp("new", "optimize_live", "2026-02-01")                   # weekly_review --done live new

        rows = snap.read_ledger()
        self.assertNotIn("new", rows)                                       # no fake "new article" row
        self.assertEqual(rows["old"]["final"], "2026-01-01")                # first final kept
        self.assertEqual(rows["old"]["optimize_count"], "1")
        self.assertEqual(rows["old"]["optimize_live"], "2026-02-01")
        self.assertEqual(rows["old"]["outline"], "")                        # intermediate stages not stamped
        self.assertTrue((snap.ARCHIVE / "new/final.md").exists())           # snapshots stay under the file slug

    def test_ledger_slug_follows_chain_and_stops_on_cycle(self):
        snap._MERGED = {"a": "b", "b": "c", "x": "y", "y": "x"}
        self.assertEqual(snap.ledger_slug("a"), "c")
        self.assertIn(snap.ledger_slug("x"), ("x", "y"))
        self.assertEqual(snap.ledger_slug("z"), "z")

    def _quiet(self, fn, *a):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = fn(*a)
        return code, buf.getvalue()

    def test_final_archives_outline_and_diff_shows_only_changes(self):
        (snap.CONTENT / "1-outlines/x.md").write_text("# Outline", encoding="utf-8")
        (snap.CONTENT / "2-drafts/Draft-x.md").write_text("Đoạn A.\n\nĐoạn B cũ.\n\nĐoạn C.", encoding="utf-8")
        self.assertEqual(self._quiet(snap.snapshot, "x", "outline")[0], 0)
        self.assertEqual(self._quiet(snap.snapshot, "x", "gate2")[0], 0)
        (snap.CONTENT / "3-finalized/Final-x.md").write_text("Đoạn A.\n\nĐoạn B mới hẳn.\n\nĐoạn C.", encoding="utf-8")
        self.assertEqual(self._quiet(snap.snapshot, "x", "final")[0], 0)

        self.assertFalse((snap.CONTENT / "1-outlines/x.md").exists())          # moved, not deleted
        self.assertTrue((snap.ARCHIVE / "x/outline.md").exists())
        code, out = self._quiet(snap.diff, "x", "gate2", "final")
        self.assertEqual(code, 0)
        self.assertIn("- Đoạn B cũ.", out)
        self.assertIn("+ Đoạn B mới hẳn.", out)
        self.assertNotIn("Đoạn A.", out.split("\n", 2)[2])                   # unchanged blocks not printed

        ledger = snap.read_ledger()["x"]
        self.assertTrue(ledger["outline"] and ledger["gate2"] and ledger["final"])

    def test_second_gate2_keeps_previous(self):
        draft = snap.CONTENT / "2-drafts/Draft-y.md"
        draft.write_text("v1", encoding="utf-8")
        self._quiet(snap.snapshot, "y", "gate2")
        draft.write_text("v2", encoding="utf-8")
        self._quiet(snap.snapshot, "y", "gate2")
        self.assertEqual((snap.ARCHIVE / "y/gate2.prev.md").read_text(encoding="utf-8"), "v1")
        self.assertEqual((snap.ARCHIVE / "y/gate2.md").read_text(encoding="utf-8"), "v2")


if __name__ == "__main__":
    unittest.main()
