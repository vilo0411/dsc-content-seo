#!/usr/bin/env python3
"""serp_pixel: đo độ rộng title / meta description theo pixel như SERP Google desktop.

Google cắt title theo độ rộng chữ (Arial 20px), không theo số ký tự: chữ có dấu tiếng Việt,
chữ hoa, "W" rộng hơn "i". qa_lint (CL1-title) và outline_lint (META-title) gọi title_px().

Lệnh:
  python3 scripts/serp_pixel.py "<title>" ["<title 2>" ...]          # đo nhanh, in px + phần còn hiện
  python3 scripts/serp_pixel.py --desc "<meta>"                      # đo meta (ngưỡng ước lượng)
  python3 scripts/serp_pixel.py --in pages.tsv --out pixel.tsv       # TSV cột url, title, description
  python3 scripts/serp_pixel.py --scan [--out pixel.tsv]             # mọi bài 3-finalized của project active

Ngưỡng title: 680 px an toàn (Google cắt quanh 688 px, đo trên 273 title SERP 10/2026 — nguồn:
skill seo-onpage-checklist, GTV SEO). Meta 920 px là ước lượng chưa kiểm chứng → chỉ để tham khảo.
Đo bằng Pillow + Arial khi có, không thì bằng bảng scripts/arial_widths.json (kết quả gần như nhau).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "arial_widths.json"
FONT_PATHS = [
    os.environ.get("SERP_FONT", ""),
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
]
TITLE_SIZE, DESC_SIZE = 20, 14
TITLE_LIMIT_PX = 680   # safe zone; Google truncates around 688 px
DESC_LIMIT_PX = 920    # unverified estimate — advisory only
ELLIPSIS = " ..."
BIG = 2048             # load font large then scale down: avoids hinting rounding


def nfc(s: str | None) -> str:
    return unicodedata.normalize("NFC", (s or "").strip())


class Meter:
    """Text width in px. mode = 'font' (Pillow + Arial file) or 'table' (glyph width table)."""

    def __init__(self, size: int):
        self.size, self.font = size, None
        try:
            from PIL import ImageFont
            for p in FONT_PATHS:
                if p and Path(p).is_file():
                    self.font = ImageFont.truetype(p, BIG)
                    break
        except ImportError:
            pass
        if self.font is None:
            t = json.loads(TABLE.read_text(encoding="utf-8"))
            self.upm, self.w, self.default = t["upm"], t["widths"], t["default"]
        self.mode = "font" if self.font is not None else "table"

    def width(self, text: str) -> float:
        text = nfc(text)
        if self.font is not None:
            return float(self.font.getlength(text)) * self.size / BIG
        total = 0
        for ch in text:
            u = self.w.get(ch)
            if u is None:  # accented char outside the table: use its base letter
                u = self.w.get(unicodedata.normalize("NFD", ch)[0], self.default)
            total += u
        return total * self.size / self.upm

    def cut(self, text: str, limit: float) -> str:
        """Visible part when Google truncates at a word boundary (+ ' ...'); original text if it fits."""
        text = nfc(text)
        if self.width(text) <= limit:
            return text
        keep = ""
        for w in text.split(" "):
            cand = (keep + " " + w).strip()
            if self.width(cand + ELLIPSIS) > limit:
                break
            keep = cand
        return (keep + ELLIPSIS).strip()


@lru_cache(maxsize=2)
def meter(size: int = TITLE_SIZE) -> Meter:
    return Meter(size)


def title_px(title: str) -> float:
    return round(meter(TITLE_SIZE).width(title), 1)


def title_visible(title: str, limit: float = TITLE_LIMIT_PX) -> str:
    return meter(TITLE_SIZE).cut(title, limit)


def measure(url: str, title: str, desc: str) -> list[dict]:
    out = []
    for field, size, lim in (("title", TITLE_SIZE, TITLE_LIMIT_PX), ("description", DESC_SIZE, DESC_LIMIT_PX)):
        text = nfc(title if field == "title" else desc)
        if not text:
            continue
        m = meter(size)
        px = m.width(text)
        out.append({"url": url, "field": field, "chars": len(text), "px": round(px, 1), "limit_px": lim,
                    "verdict": "vừa" if px <= lim else "bị cắt", "hien_thi": m.cut(text, lim), "do_bang": m.mode})
    return out


def scan_finalized() -> list[dict]:
    sys.path.insert(0, str(HERE))
    from _common import PROOT, split_frontmatter
    rows = []
    for f in sorted((PROOT / "knowledge/3-seo/content/3-finalized").rglob("*.md")):
        fm, _, _ = split_frontmatter(f.read_text(encoding="utf-8"))
        title = (fm.get("Title") or "").strip('"')
        if title:
            rows.append({"url": f.name, "title": title, "description": (fm.get("Meta_Description") or "").strip('"')})
    return rows


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("titles", nargs="*")
    ap.add_argument("--desc", action="append", default=[])
    ap.add_argument("--in", dest="inp", help="TSV: url, title, description")
    ap.add_argument("--scan", action="store_true", help="mọi bài 3-finalized của project active")
    ap.add_argument("--out", help="ghi TSV đầy đủ")
    a = ap.parse_args()

    if a.inp:
        rows = list(csv.DictReader(open(a.inp, encoding="utf-8"), delimiter="\t"))
    elif a.scan:
        rows = scan_finalized()
    else:
        rows = [{"url": "", "title": t, "description": ""} for t in a.titles]
        rows += [{"url": "", "title": "", "description": d} for d in a.desc]
    if not rows:
        ap.error("cần title, --desc, --in hoặc --scan")
    out = [r for row in rows for r in measure(row.get("url", ""), row.get("title", ""), row.get("description", ""))]

    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0]), delimiter="\t")
            w.writeheader()
            w.writerows(out)
    shown = out if not (a.inp or a.scan) else [o for o in out if o["field"] == "title" and o["verdict"] == "bị cắt"]
    for o in shown:
        print(f"{o['field']:<11} {o['px']:>6.1f}/{o['limit_px']} px · {o['chars']} ký tự · {o['verdict']}"
              + (f"\n            hiện: {o['hien_thi']}" if o["verdict"] == "bị cắt" else "")
              + (f"  ({o['url']})" if o["url"] else ""))
    if a.inp or a.scan:
        titles = [o for o in out if o["field"] == "title"]
        print(json.dumps({"title": len(titles), "title_bi_cat": sum(o["verdict"] == "bị cắt" for o in titles),
                          "max_px": max((o["px"] for o in titles), default=0), "do_bang": meter().mode,
                          "out": a.out}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
