"""Tests for the multi-project resolver (_common) and scripts/project.py.  Run: python -m unittest discover tests"""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import _common  # noqa: E402
import project  # noqa: E402


def make_project(d: Path, slug: str, **cfg) -> Path:
    p = d / slug
    p.mkdir(parents=True)
    (p / "project.json").write_text(json.dumps({"slug": slug, **cfg}), encoding="utf-8")
    return p


class ResolverTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name) / "projects"
        self.active = Path(self.tmp.name) / ".active-project"

    def tearDown(self):
        self.tmp.cleanup()

    def resolve(self, env=None):
        with mock.patch.dict(os.environ, {"MKT_PROJECT": env} if env else {}, clear=False):
            if not env:
                os.environ.pop("MKT_PROJECT", None)
            return _common.active_project(self.d, self.active)

    def test_no_projects_is_legacy_layout(self):
        self.assertIsNone(self.resolve())

    def test_single_project_is_picked(self):
        make_project(self.d, "a")
        self.assertEqual(self.resolve(), "a")

    def test_env_beats_active_file(self):
        make_project(self.d, "a")
        make_project(self.d, "b")
        self.active.write_text("a\n", encoding="utf-8")
        self.assertEqual(self.resolve(), "a")
        self.assertEqual(self.resolve(env="b"), "b")

    def test_several_projects_without_choice_raise(self):
        make_project(self.d, "a")
        make_project(self.d, "b")
        with self.assertRaises(_common.ProjectError):
            self.resolve()

    def test_unknown_slug_raises(self):
        make_project(self.d, "a")
        with self.assertRaises(_common.ProjectError):
            self.resolve(env="zzz")

    def test_rel_maps_project_files_to_knowledge_prefix(self):
        p = _common.PROOT / "knowledge/3-seo/content/2-drafts/Draft-x.md"
        self.assertEqual(_common.rel(p), "knowledge/3-seo/content/2-drafts/Draft-x.md")
        self.assertEqual(_common.rel(ROOT / "scripts/_common.py"), "scripts/_common.py")


class ProjectCliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.patches = [mock.patch.object(project, "PROJECTS_DIR", base / "projects"),
                        mock.patch.object(project, "ACTIVE_FILE", base / ".active-project"),
                        mock.patch.object(project, "ROOT", base)]
        for p in self.patches:
            p.start()
        (base / "projects").mkdir()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def new(self, slug="shop", **kw):
        args = dict(slug=slug, name="Demo Shop", domain="https://www.demo.vn/", brand="Demo", author=None,
                    industry="retail", packs=None, content_path="/blog/", cta_path="/dang-ky", language="vi")
        args.update(kw)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return project.cmd_new(SimpleNamespace(**args))

    def test_new_scaffolds_a_valid_project_without_brand_leaks(self):
        self.assertEqual(self.new(), 0)
        root = project.PROJECTS_DIR / "shop"
        self.assertEqual(project.check_one("shop"), [])
        cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["host"], "https://www.demo.vn")
        self.assertEqual(cfg["own_domains"], ["demo.vn"])
        self.assertEqual(cfg["gsc_property"], "sc-domain:demo.vn")
        self.assertEqual(cfg["packs"], [])
        for d in project.KNOWLEDGE_DIRS:
            self.assertTrue((root / "knowledge" / d).is_dir(), d)
        for f in root.rglob("*"):
            if f.is_file():
                text = f.read_text(encoding="utf-8")
                self.assertNotIn("{{", text, f"unrendered placeholder in {f.name}")
                self.assertNotRegex(text, r"\bDSC\b|dsc\.com\.vn", f"brand leak in {f.name}")

    def test_industry_matching_a_pack_enables_it(self):
        self.assertEqual(self.new(industry="finance-vn"), 0)
        cfg = json.loads((project.PROJECTS_DIR / "shop/project.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["packs"], ["finance-vn"])

    def test_new_rejects_bad_slug_existing_project_and_unknown_pack(self):
        self.assertEqual(self.new(slug="Bad Slug"), 1)
        self.assertEqual(self.new(), 0)
        self.assertEqual(self.new(), 1)
        self.assertEqual(self.new(slug="other", packs="nope"), 1)

    def test_use_writes_active_file_and_link(self):
        self.new()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(project.cmd_use(SimpleNamespace(slug="shop")), 0)
        self.assertEqual(project.ACTIVE_FILE.read_text(encoding="utf-8").strip(), "shop")
        link = project.ROOT / "knowledge"
        self.assertEqual(link.resolve(), (project.PROJECTS_DIR / "shop/knowledge").resolve())


if __name__ == "__main__":
    unittest.main()
