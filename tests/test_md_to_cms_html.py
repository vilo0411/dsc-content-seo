"""md_to_cms_html: the HTML the user pastes into the CMS must match the live markup conventions."""
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import md_to_cms_html as m  # noqa: E402


def body(md: str) -> str:
    return m.convert(md.split("\n"))[1]


class FrontmatterTest(unittest.TestCase):
    def test_reads_yaml_and_returns_rest(self):
        fm, rest = m.split_frontmatter("---\nTitle: A: b\nSlug: x\n---\n# H1\n")
        self.assertEqual(fm, {"Title": "A: b", "Slug": "x"})
        self.assertEqual(rest, ["# H1", ""])

    def test_no_frontmatter(self):
        fm, rest = m.split_frontmatter("# H1\ntext")
        self.assertEqual(fm, {})
        self.assertEqual(rest, ["# H1", "text"])


class InlineTest(unittest.TestCase):
    def test_link_opens_new_tab(self):
        self.assertEqual(m.inline("[RSI](/kien-thuc/rsi)"),
                         '<a target="_blank" href="/kien-thuc/rsi">RSI</a>')

    def test_bold_italic_code(self):
        self.assertEqual(m.inline("**a** *b* `c`"), "<strong>a</strong> <em>b</em> <code>c</code>")

    def test_underscores_inside_url_are_not_emphasis(self):
        out = m.inline("[x](https://a.vn/foo_bar_baz)")
        self.assertNotIn("<em>", out)
        self.assertIn('href="https://a.vn/foo_bar_baz"', out)

    def test_text_is_escaped(self):
        self.assertEqual(m.inline("P/E < 10 & ROE > 15%"), "P/E &lt; 10 &amp; ROE &gt; 15%")

    def test_multiplication_star_is_not_emphasis(self):
        self.assertNotIn("<em>", m.inline("giá * khối lượng * 2"))


class ConvertTest(unittest.TestCase):
    def test_h1_is_returned_not_rendered(self):
        h1, out = m.convert(["# Tiêu đề", "", "Đoạn văn."])
        self.assertEqual(h1, "Tiêu đề")
        self.assertNotIn("<h1", out)
        self.assertIn("<p>Đoạn văn.</p>", out)

    def test_h2_wrapped_in_strong_without_double_bold(self):
        self.assertIn("<h2><strong>RSI là gì</strong></h2>", body("## **RSI là gì**"))

    def test_paragraph_lines_are_joined(self):
        self.assertIn("<p>dòng một dòng hai</p>", body("dòng một\ndòng hai"))

    def test_lists(self):
        out = body("- a\n- b\n\n1. x\n2) y")
        self.assertIn("<ul>\n<li>a</li>\n<li>b</li>\n</ul>", out)
        self.assertIn("<ol>\n<li>x</li>\n<li>y</li>\n</ol>", out)

    def test_table_figure_left_aligned_and_separator_dropped(self):
        out = body("| Chỉ số | Ngưỡng |\n|---|:---:|\n| RSI | **70** |")
        self.assertTrue(out.startswith('<figure class="table">'))
        self.assertIn('<th style="text-align:left;">Chỉ số</th>', out)
        self.assertIn('<td style="text-align:left;"><strong>70</strong></td>', out)
        self.assertNotIn("---", out)
        self.assertEqual(out.count("<tr>"), 2)

    def test_markdown_image_centered_plain(self):
        out = body("![Biểu đồ RSI](https://x.vn/a.png)")
        self.assertEqual(out.strip(),
                         '<p style="text-align:center;">\n<img src="https://x.vn/a.png" alt="Biểu đồ RSI"></p>')

    def test_img_tag_loses_size_and_style(self):
        out = body('<img src="/uploads/a.jpg" alt="a" width="800" height="500" style="height:auto">')
        self.assertIn('<img src="/uploads/a.jpg" alt="a">', out)
        self.assertNotRegex(out, r"width=|height=|style=\"height")

    def test_raw_html_block_passes_through_until_closed(self):
        md = '<div class="cta">\n<div><a href="/mo-tai-khoan">Mở</a></div>\n</div>\nSau banner.'
        out = body(md)
        self.assertIn('<div class="cta">\n<div><a href="/mo-tai-khoan">Mở</a></div>\n</div>', out)
        self.assertIn("<p>Sau banner.</p>", out)

    def test_comment_and_hr(self):
        out = body("<!-- TOOL: calc -->\n\n---\n\ntext")
        self.assertIn("<!-- TOOL: calc -->", out)
        self.assertNotIn("<hr", out)
        self.assertNotIn("---", out)

    def test_absolute_upload_urls_become_relative(self):
        pat = re.compile(r"https?://extgw\.dsc\.com\.vn/eback/uploads/", re.I)
        with mock.patch.object(m, "UPLOADS_ABS", pat):
            out = body("![a](https://extgw.dsc.com.vn/eback/uploads/rsi.png)")
        self.assertIn('src="/uploads/rsi.png"', out)


class RawBlockImageTest(unittest.TestCase):
    def test_img_in_figure_block_loses_width_height(self):
        out = body('<figure class="image">\n<img src="/uploads/a.jpg" alt="a" width="800" height="500">\n</figure>')
        self.assertIn('<img src="/uploads/a.jpg" alt="a">', out)


class EmbedToolsTest(unittest.TestCase):
    def test_snippet_inserted_and_missing_reported(self):
        with tempfile.TemporaryDirectory() as d:
            out_dir = Path(d)
            (out_dir / "tools").mkdir()
            (out_dir / "tools" / "rsi-calc.html").write_text("<div>tool</div>\n", encoding="utf-8")
            with mock.patch.object(m, "OUT_DIR", out_dir):
                lines, missing = m.embed_tools(["<!-- TOOL: calc -->", "<!-- TOOL: other x -->"], "rsi")
        self.assertIn("<div>tool</div>", lines)
        self.assertEqual(missing, ["other"])


# Content (not converter) defects to skip until the article is cleaned.
KNOWN_CONTENT_ISSUES: set[str] = set()


class RealArticlesSmokeTest(unittest.TestCase):
    """Every finalized article of the active project converts without leaking markdown."""

    def test_finalized_articles(self):
        files = sorted(m.FINAL_DIR.glob("Final-*.md"))
        if not files:
            self.skipTest("no finalized articles in active project")
        for f in files:
            if f.name in KNOWN_CONTENT_ISSUES:
                continue
            with self.subTest(article=f.name):
                fm, lines = m.split_frontmatter(f.read_text(encoding="utf-8").replace("\r\n", "\n"))
                h1, out = m.convert(lines)
                self.assertTrue(h1 or fm.get("Title") or fm.get("title"), "no H1 and no title")
                self.assertNotIn("<h1", out)
                self.assertNotRegex(out, r"(?m)^#{2,6} ", "heading left as markdown")
                self.assertNotRegex(out, r"(?m)^\|.*\|$", "table row left as markdown")
                self.assertNotRegex(out, r"\]\((?:https?:|/)", "markdown link left unconverted")
                self.assertNotRegex(out, r"<img[^>]*\s(?:width|height)=", "img keeps size attrs")


if __name__ == "__main__":
    unittest.main()
