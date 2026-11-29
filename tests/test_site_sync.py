"""Tests for scripts/site_sync.py (json-content adapter + sync state machine).  Run: python -m unittest discover tests"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import site_sync as ss  # noqa: E402

WIKI = {
    "id": "benh-x", "slug": "benh-x-la-gi", "title": "Bệnh X: nguyên nhân và cách xử lý", "seoTitle": "Bệnh X: cách trị",
    "category": "Phòng trừ sâu bệnh", "author": "Tác giả", "readTime": "5 phút đọc", "date": "08/08/2026",
    "excerpt": "Mô tả ngắn có dấu \"ngoặc\" và # thăng.", "image": "/images/x.webp",
    "contentSections": [
        {"heading": "1. Bệnh X là gì?", "paragraphs": ["Đoạn 1 có [link](/kien-thuc/y).", "Đoạn 2."], "highlight": "Ý chính."},
        {"heading": "2. Cách phòng", "paragraphs": ["Một đoạn."]},
    ],
    "standardsTable": [{"factor": "Cây A", "standard": "Có | dấu gạch", "notes": "Ghi chú"}],
    "standardsTableTitle": "Bảng so sánh", "standardsTableHeaders": ["Cây", "Biểu hiện", "Phòng"],
    "pitfall": {"title": "Tưới đẫm", "body": "Nội dung sai lầm."},
    "sources": [{"title": "Dược điển", "url": "https://example.org/a", "publisher": "Bộ Y tế"}],
    "faq": [{"question": "Có thuốc trị không?", "answer": "Chưa có."}],
}
HUB = {
    "id": "ky-thuat-trong-a", "slug": "ky-thuat-trong-a", "herbSlug": "a", "herbName": "Cây A",
    "title": "Kỹ thuật trồng cây A", "intro": "Giới thiệu cây A.",
    "standards": [{"stage": "Làm đất", "criteria": "pH 5,5–6,5", "controlMethod": "Bón vôi"}],
    "pests": [], "faq": [],
}


class AdapterTest(unittest.TestCase):
    def roundtrip(self, d, col):
        return ss.md_to_json(ss.json_to_md(d, col, {"Target_Keyword": "bệnh x"}), col, like=d)

    def test_wiki_and_hub_roundtrip_lossless(self):
        self.assertEqual(self.roundtrip(WIKI, "wiki"), WIKI)
        self.assertEqual(self.roundtrip(HUB, "wiki-hub"), HUB)
        hub = dict(HUB, pests=[{"pestName": "Rệp", "symptoms": "Lá xoăn", "remedy": "Phun nước xà phòng"}])
        self.assertEqual(self.roundtrip(hub, "wiki-hub"), hub)

    def test_workspace_only_keys_and_revision_log_are_not_published(self):
        md = ss.json_to_md(WIKI, "wiki", {"Target_Keyword": "bệnh x", "Status": "Finalized"})
        md += "\n## Revision Log\n\n- sửa sapo\n"
        d = ss.md_to_json(md, "wiki", like=WIKI)
        self.assertNotIn("Target_Keyword", d)
        self.assertEqual(d, WIKI)

    def test_unknown_heading_in_hub_is_an_error(self):
        md = ss.json_to_md(HUB, "wiki-hub") + "\n## Mục lạ\n\nabc\n"
        with self.assertRaises(ss.FormatError):
            ss.md_to_json(md, "wiki-hub")

    def test_bad_faq_is_an_error(self):
        md = ss.json_to_md(WIKI, "wiki").replace("A: Chưa có.", "Chưa có.")
        with self.assertRaises(ss.FormatError):
            ss.md_to_json(md, "wiki")

    def test_absolute_own_links_become_relative_when_site_uses_relative_links(self):
        md = ss.json_to_md(WIKI, "wiki").replace("](/kien-thuc/y)", "](https://site.vn/kien-thuc/y)")
        with mock.patch.object(ss, "CFG", {"lint": {"link_style": "relative"}}), mock.patch.object(ss, "HOST", "https://site.vn"):
            d = ss.md_to_json(md, "wiki", like=WIKI)
        self.assertIn("[link](/kien-thuc/y)", d["contentSections"][0]["paragraphs"][0])

    def test_dump_json_inlines_short_scalar_arrays(self):
        out = ss.dump_json({"h": ["a", "b"], "p": ["x" * 90]})
        self.assertIn('"h": ["a", "b"]', out)
        self.assertIn('"p": [\n', out)


class SyncStateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.repo, self.final = base / "site", base / "ws/3-finalized"
        (self.repo / "content/wiki").mkdir(parents=True)
        self.final.mkdir(parents=True)
        (self.repo / "content/wiki/benh-x.json").write_text(ss.dump_json(WIKI), encoding="utf-8")
        sc = {"repo": self.repo, "collections": {"wiki": "content/wiki"}, "validate": ""}
        self.patches = [mock.patch.object(ss, "site_cfg", lambda: sc), mock.patch.object(ss, "FINAL_DIR", self.final),
                        mock.patch.object(ss, "LEDGER", base / "ws/site-sync.json"), mock.patch.object(ss, "log", lambda *a, **k: None),
                        mock.patch.object(ss, "snapshot_before_pull", lambda i: None)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def run_cmd(self, fn, **kw):
        args = dict(ids=["benh-x"], all=False, force=False, dry_run=False, no_validate=True) | kw
        with redirect_stdout(io.StringIO()):
            return fn(SimpleNamespace(**args))

    def state(self):
        sc = ss.site_cfg()
        return ss.state("benh-x", ss.workspace_files(), ss.site_files(sc), sc, ss.load_ledger())[0]

    def edit_site(self, answer):
        f = self.repo / "content/wiki/benh-x.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        d["faq"][0]["answer"] = answer
        f.write_text(ss.dump_json(d), encoding="utf-8")

    def edit_ws(self, old, new):
        f = self.final / "Final-benh-x.md"
        f.write_text(f.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")

    def test_full_cycle(self):
        self.assertEqual(self.state(), "site-only")
        self.run_cmd(ss.cmd_pull)
        self.assertEqual(self.state(), "same")
        self.edit_ws("Đoạn 2.", "Đoạn 2 đã duyệt.")
        self.assertEqual(self.state(), "ahead")
        self.assertEqual(self.run_cmd(ss.cmd_push), 0)
        self.assertIn("Đoạn 2 đã duyệt.", (self.repo / "content/wiki/benh-x.json").read_text(encoding="utf-8"))
        self.assertEqual(self.state(), "same")
        self.edit_site("Sửa ở site.")
        self.assertEqual(self.state(), "behind")
        self.assertEqual(self.run_cmd(ss.cmd_push), 1)  # refused: site changed since last sync
        self.edit_ws("Đoạn 1", "Đoạn một")
        self.assertEqual(self.state(), "conflict")
        self.assertEqual(self.run_cmd(ss.cmd_pull), 1)  # refused without --force
        self.assertEqual(self.run_cmd(ss.cmd_pull, force=True), 0)
        self.assertEqual(self.state(), "same")
        self.assertIn("Sửa ở site.", (self.final / "Final-benh-x.md").read_text(encoding="utf-8"))

    def test_only_finalized_files_are_pushed(self):
        self.assertEqual(self.run_cmd(ss.cmd_push, ids=["chua-duyet"]), 1)
        self.assertFalse((self.repo / "content/wiki/chua-duyet.json").exists())


if __name__ == "__main__":
    unittest.main()
