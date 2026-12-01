"""Outline validation must use its own gate while draft checks stay blocking."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import qa_gate


class StageGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.content = Path(self.tmp.name)

    def test_outline_linter_failure_still_blocks_and_draft_tiers_do_not_run(self):
        path = self.content / "1-outlines/bai.md"
        path.parent.mkdir(); path.write_text("# Outline")
        for code in (0, 1):
            with self.subTest(code=code), patch.object(qa_gate, "CONTENT", self.content), patch.object(sys, "argv", ["qa_gate.py", str(path)]), patch.object(qa_gate.subprocess, "run", return_value=subprocess.CompletedProcess([], code)) as lint, patch.object(qa_gate, "tier_lint") as draft_lint, patch.object(qa_gate, "tier_slop") as slop, patch.object(qa_gate, "emit"):
                self.assertEqual(qa_gate.main(), code)
                self.assertIn("outline_lint.py", lint.call_args.args[0][1])
                draft_lint.assert_not_called(); slop.assert_not_called()

    def test_draft_failure_is_not_routed_to_outline_linter(self):
        path = self.content / "2-drafts/Draft-bai.md"
        path.parent.mkdir(); path.write_text("# Draft")
        with patch.object(qa_gate, "CONTENT", self.content), patch.object(sys, "argv", ["qa_gate.py", str(path)]), patch.object(qa_gate, "find_outline", return_value=None), patch.object(qa_gate, "tier_lint", return_value=False) as lint, patch.object(qa_gate, "tier_golden"), patch.object(qa_gate, "emit"), patch.object(qa_gate.subprocess, "run") as outline_lint:
            self.assertEqual(qa_gate.main(), 1)
            lint.assert_called_once(); outline_lint.assert_not_called()


if __name__ == "__main__":
    unittest.main()
