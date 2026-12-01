"""cta_audit (conversion layer), fact_consistency (brand fact register), build_content_index (CMS catalog)."""
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_content_index as bci  # noqa: E402
import cta_audit as ca  # noqa: E402
import fact_consistency as fc  # noqa: E402

PROSE = ("Nhà đầu tư mới nên bắt đầu với tài khoản cơ sở để làm quen với cách đặt lệnh "
         "và quản lý danh mục trước khi dùng margin. ")
FILLER = "\n\n".join(PROSE * 3 for _ in range(12))  # ~ 900 words of body


def banner(href=None, color="#1D4130", button="Mở tài khoản miễn phí"):
    href = href or ca.OPEN_ACCOUNT_URL or ca.CTA_PATH
    return (f'<div style="background:{color};padding:16px">\n'
            f'<a href="{href}">{button}</a>\n</div>')


def article(*parts):
    return "---\nPersona: F0\n---\n# Tiêu đề\n\n" + "\n\n".join(parts) + "\n"


def codes(art):
    return [c for c, *_ in art.issues]


@unittest.skipUnless(ca.OPEN_ACCOUNT_URL or ca.CTA_PATH, "active project has no CTA path")
class CtaAuditTest(unittest.TestCase):
    def audit(self, text):
        return ca.audit_text(text, Path("x.md"), "x")

    def test_good_banner_passes(self):
        art = self.audit(article(FILLER, PROSE, banner(), FILLER))
        self.assertEqual(art.persona, "F0")
        self.assertEqual(len(art.banners), 1)
        self.assertTrue(art.passed(), art.issues)

    def test_missing_banner_and_link_is_critical(self):
        art = self.audit(article(FILLER))
        self.assertIn("CTA-missing-banner", codes(art))
        self.assertIn("CTA-no-link", codes(art))
        self.assertFalse(art.passed())

    def test_banner_too_early(self):
        art = self.audit(article(PROSE, banner(), FILLER, FILLER))
        self.assertIn("CTA-position", codes(art))

    def test_orphan_banner_under_heading(self):
        art = self.audit(article(FILLER, "## Mở tài khoản", banner(), FILLER))
        self.assertIn("CTA-orphan", codes(art))

    def test_generic_button_and_placeholder(self):
        art = self.audit(article(FILLER, PROSE, banner(button="Xem thêm"), PROSE,
                                 banner(href=(ca.OPEN_ACCOUNT_URL or ca.CTA_PATH) + "?utm={{x}}"), FILLER))
        self.assertIn("CTA-copy", codes(art))
        self.assertIn("CTA-placeholder", codes(art))
        self.assertIn("CTA-gap", codes(art))

    def test_off_palette_color(self):
        art = self.audit(article(FILLER, PROSE, banner(color="#ff0000"), FILLER))
        self.assertIn("CTA-palette", codes(art))

    def test_unstyled_wrapper_div_is_not_a_banner(self):
        href = ca.OPEN_ACCOUNT_URL or ca.CTA_PATH
        art = self.audit(article(FILLER, f'<div>\n<a href="{href}">mở tài khoản</a>\n</div>', FILLER))
        self.assertEqual(art.banners, [])

    def test_article_url_is_not_conversion_link(self):
        art = self.audit(article(FILLER, PROSE, banner(href="/kien-thuc/cach-mo-tai-khoan"), FILLER))
        self.assertEqual(art.banners, [])

    def test_score_floor(self):
        art = ca.Article(path=Path("x"), slug="x", issues=[("a", "CRITICAL", 1, "")] * 5)
        self.assertEqual(art.score(), 0)


FACTS = [
    {"id": "margin_rate", "trigger_all": ["margin"], "trigger_any": ["lãi"],
     "check": {"type": "pct_allowed_range", "min": 10, "max": 13.5}, "message": "margin {found}%",
     "status": "verified", "verified_at": "2026-11-01", "review_every_days": 30},
    {"id": "ekyc_time", "trigger_all": ["ekyc"],
     "check": {"type": "unit_value", "unit": "phút", "allowed": [3]}, "message": "ekyc {found}",
     "status": "needs_confirmation"},
    {"id": "deposit_code", "trigger_all": ["nộp tiền"],
     "check": {"type": "code", "pattern": r"\b\d{6}\b", "expected": "963369"}, "message": "mã {found}"},
    {"id": "fees", "trigger_all": ["phí quản lý"],
     "check": {"type": "pct_allowed_range", "min": 1.5, "max": 1.5, "also_allowed": [20]}, "message": "phí {found}%"},
]


class FactConsistencyTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(fc, "BRAND_LOW", "dsc")
        patcher.start()
        self.addCleanup(patcher.stop)

    def found(self, sent):
        return {f["id"]: v for f, v in fc.check_sentence(sent, FACTS)}

    def test_consistent_value(self):
        self.assertEqual(self.found("Lãi margin tại DSC là 12,5%/năm."), {"margin_rate": None})

    def test_conflicting_value(self):
        self.assertEqual(self.found("Lãi margin tại DSC chỉ 9%/năm."), {"margin_rate": "9"})

    def test_needs_brand_and_triggers(self):
        self.assertEqual(self.found("Lãi margin thị trường 9%/năm."), {})
        self.assertEqual(self.found("Margin DSC tỷ lệ 50%."), {})  # trigger_any "lãi" missing

    def test_unit_value(self):
        self.assertEqual(self.found("Mở tài khoản eKYC tại DSC mất 3 phút."), {"ekyc_time": None})
        self.assertEqual(self.found("Mở tài khoản eKYC tại DSC mất 5 phút."), {"ekyc_time": "5"})

    def test_code(self):
        self.assertEqual(self.found("Nộp tiền vào DSC qua mã 963369."), {"deposit_code": None})
        self.assertEqual(self.found("Nộp tiền vào DSC qua mã 123456."), {"deposit_code": "123456"})

    def test_also_allowed(self):
        self.assertEqual(self.found("Phí quản lý DSC Invest 1,5% và thưởng 20%."), {"fees": None})

    def test_unverified_message_flagged(self):
        self.assertIn("[CẦN XÁC NHẬN]", fc.message(FACTS[1], "5"))
        self.assertNotIn("[CẦN XÁC NHẬN]", fc.message(FACTS[0], "9"))

    def test_due(self):
        self.assertIsNone(fc.due(FACTS[0], date(2026, 11, 20)))
        self.assertIn("quá hạn", fc.due(FACTS[0], date(2026, 12, 5)))
        self.assertEqual(fc.due(FACTS[1]), "chưa xác nhận")

    def test_sentences_keep_decimal_numbers(self):
        self.assertEqual(fc._sentences("Lãi 12,5%. Phí 0.1% mỗi lệnh."), ["Lãi 12,5%.", "Phí 0,1% mỗi lệnh."])

    def test_md_text_strips_frontmatter_and_links(self):
        lines = fc._md_text("---\nTitle: DSC 9%\n---\nXem [lãi margin](/x) **DSC**")
        self.assertNotIn("9%", " ".join(lines))
        self.assertIn("lãi margin", lines[-1])

    def test_register_is_valid(self):
        facts = fc.load_facts()
        if not facts:
            self.skipTest("active project has no brand-facts.json")
        ids = [f["id"] for f in facts]
        self.assertEqual(len(ids), len(set(ids)), "duplicate fact id")
        for f in facts:
            with self.subTest(fact=f["id"]):
                self.assertIn(f["check"]["type"], {"pct_allowed_range", "unit_value", "code"})
                self.assertIn("{found}", f["message"])


class BuildContentIndexTest(unittest.TestCase):
    def test_catalog_lists_cms_and_audits_and_escapes(self):
        with tempfile.TemporaryDirectory() as d:
            base, out = Path(d) / "content", Path(d) / "dash" / "cms.html"
            (base / "4-cms" / "tools").mkdir(parents=True)
            (base / "audits" / "2026-11").mkdir(parents=True)
            (base / "4-cms" / "rsi.html").write_text("x")
            (base / "4-cms" / "README.md").write_text("x")
            (base / "4-cms" / "tools" / "rsi-calc.html").write_text("x")
            (base / "audits" / "2026-11" / "<img onerror=x>.json").write_text("x")
            with mock.patch.object(bci, "BASE", base), mock.patch.object(bci, "OUT", out), \
                 mock.patch("build_work_dashboard.build"), mock.patch("builtins.print"):
                rows = bci.build()
            page = out.read_text(encoding="utf-8")
        self.assertEqual(sorted(r["path"] for r in rows),
                         ["4-cms/rsi.html", "4-cms/tools/rsi-calc.html", "audits/2026-11/<img onerror=x>.json"])
        self.assertEqual({r["kind"] for r in rows}, {"CMS", "Audit"})
        self.assertNotIn("README.md", page)
        self.assertNotIn("<img onerror", page, "file names must be escaped inside the inline script")
        data = json.loads(page.split("const data=", 1)[1].split(";\n", 1)[0])
        self.assertEqual(len(data), 3)


if __name__ == "__main__":
    unittest.main()
