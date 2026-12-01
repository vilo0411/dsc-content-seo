"""Images for co-nen-dau-tu-chung-chi-quy, built on the DSC image design system (dsc_design.py).
Featured 1000x600, in-article images 800x500 (CMS standard). Run from repo root:
    python scripts/images/generate_co_nen_dau_tu_ccq_images.py
All numbers come from Final-co-nen-dau-tu-chung-chi-quy.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsc_design import (MARGIN, CANVAS, FEATURED, FEATURED_OUT, Canvas, inline_frame, tag)  # noqa: E402

OUT = "knowledge/3-seo/content/images"
SLUG = "co-nen-dau-tu-chung-chi-quy"
W, H = CANVAS
R = W - MARGIN
BOTTOM = H - 58


def out(name):
    return os.path.join(OUT, f"{SLUG}-{name}.jpg")


def featured():
    cv = Canvas(FEATURED, "navy", out=FEATURED_OUT)
    cv.glow(660, 410, 260, "green", 75)
    cv.glow(790, 30, 150, "teal", 35)
    cv.paste_logo(MARGIN, 32, dark=True, height=22)

    s = "QUỸ & ETF · 2026"
    w = cv.tlen(s, "eyebrow") + 1.2 * len(s) + 26
    cv.rect(MARGIN, 96, MARGIN + w, 122, "navy_800", r=13, outline="green_900", width=1)
    cv.text(MARGIN + 13, 109, s, "eyebrow", "bright", anchor="lm", tracking=1.2)

    cv.text(MARGIN, 136, "Có nên đầu tư", "display", "white")
    cv.text(MARGIN, 190, "chứng chỉ quỹ?", "display", "white")
    cv.gradient_text(MARGIN, 244, "Điều kiện, chi phí", "display")

    stats = [("64,31%", "MAGEF: 3 năm"), ("67,1%", "VN-Index: 3 năm"), ("1–2%/năm", "Phí quản lý")]
    for i, (big, small) in enumerate(stats):
        x = MARGIN + i * 150
        if i:
            cv.line([(x - 14, 350), (x - 14, 392)], "navy_700", 1)
        cv.text(x, 346, big, "num_m", "white")
        cv.text(x, 378, small, "caption", "ink_3")

    # Phone mockup: light screen so it separates from the dark Gunmetal background
    px0, py0, px1, py1 = 556, 36, 744, 452
    cv.shadow(px0, py0, px1, py1, r=30, blur=24, alpha=140, dy=16)
    cv.rect(px0, py0, px1, py1, "white", r=30)
    sx0, sy0, sx1, sy1 = px0 + 7, py0 + 7, px1 - 7, py1 - 7
    cv.rect(sx0, sy0, sx1, sy1, "mint_50", r=24)
    cv.rect((px0 + px1) / 2 - 26, py0 + 16, (px0 + px1) / 2 + 26, py0 + 21, "line", r=3)

    cv.text(sx0 + 14, sy0 + 40, "3 điều kiện", "h2", "navy")
    cv.text(sx0 + 14, sy0 + 64, "trước khi mua quỹ", "caption", "ink_3")
    rows = [("Thời gian", "Từ 3 năm"), ("Dự phòng", "3–6 tháng chi tiêu"), ("Tâm lý", "Chịu được NAV giảm")]
    for i, (lab, val) in enumerate(rows):
        y = 144 + i * 58
        cv.card(sx0 + 12, y, sx1 - 12, y + 48, r=10, shadow=False)
        cv.rect(sx0 + 12, y + 10, sx0 + 16, y + 38, "green", r=2)
        cv.text(sx0 + 24, y + 8, lab, "caption", "ink_3")
        cv.text(sx0 + 24, y + 25, val, "body_m", "green_700")

    # Floating verdict card: dark with lime outline, sits half on the phone, half on the background
    fx0, fy0, fx1, fy1 = 468, 336, 712, 392
    cv.shadow(fx0, fy0, fx1, fy1, r=12, blur=14, alpha=120, dy=8)
    cv.rect(fx0, fy0, fx1, fy1, "navy_800", r=12, outline="green", width=1)
    cv.ellipse(fx0 + 12, fy0 + 14, fx0 + 40, fy0 + 42, "green")
    cv.line([(fx0 + 19, fy0 + 28), (fx0 + 24, fy0 + 33), (fx0 + 33, fy0 + 22)], "navy", 3)
    cv.text(fx0 + 50, fy0 + 12, "Đủ 3 điều kiện: nên đầu tư", "body_m", "white")
    cv.text(fx0 + 50, fy0 + 32, "Thiếu 1: gửi tiết kiệm trước", "caption", "frosted_mint")

    cv.save(out("featured"))


def allocation_500():
    cv, top = inline_frame(
        "Chia 500 triệu tiết kiệm trước khi mua quỹ",
        "Bảo hiểm tiền gửi tối đa 350 triệu VNĐ/người/ngân hàng từ 13/7/2026",
        eyebrow="VÍ DỤ PHÂN BỔ",
        source="Thông tư 05/2026/TT-NHNN · ví dụ minh họa của DSC",
    )
    cv.card(MARGIN, top, R, BOTTOM)
    x0, x1 = MARGIN + 24, R - 24
    cv.text(x0, top + 22, "Tổng tiền tiết kiệm", "caption", "ink_3")
    cv.text(x0, top + 40, "500 triệu VNĐ", "num_l", "navy")

    parts = [
        ("Gửi ngân hàng A", 190, "navy", "Trong hạn mức bảo hiểm"),
        ("Gửi ngân hàng B", 190, "neutral", "Trong hạn mức bảo hiểm"),
        ("Chứng chỉ quỹ", 120, "green", "Tiền chưa cần dùng trong 5 năm"),
    ]
    by = top + 98
    gap = 4
    span = x1 - x0 - gap * (len(parts) - 1)
    x = x0
    for _, v, col, _ in parts:
        w = span * v / 500
        cv.rect(x, by, x + w, by + 12, col, r=6)
        x += w + gap

    y = by + 34
    for lab, v, col, note in parts:
        cv.ellipse(x0, y + 4, x0 + 10, y + 14, col)
        cv.text(x0 + 20, y, lab, "body_m", "navy")
        cv.text(x0 + 200, y, note, "body", "ink_2")
        cv.text(x1, y, f"{v} triệu", "body_m", "navy", anchor="ra")
        y += 34
    cv.line([(x0, y + 4), (x1, y + 4)], "line", 1)
    cv.text(x0, y + 18, "Được bảo hiểm toàn bộ phần gửi ngân hàng", "body", "ink_2")
    cv.text(x1, y + 14, "380 triệu", "num_m", "green_700", anchor="ra")

    cv.save(out("phan-bo-500-trieu"))


def fund_vs_index():
    cv, top = inline_frame(
        "Vì sao quỹ cổ phiếu chưa vượt VN-Index",
        "Lợi nhuận 3 năm đến 30/10/2026 và P/E thị trường khi loại nhóm Vingroup",
        eyebrow="SỐ LIỆU 3 NĂM",
        source="Fmarket 06/11/2026 · CafeF 10/09/2026",
    )
    gap = 14
    cw = (R - MARGIN - gap) / 2
    # Left: 3-year returns
    lx0, lx1 = MARGIN, MARGIN + cw
    cv.card(lx0, top, lx1, BOTTOM)
    cv.text(lx0 + 18, top + 18, "Lợi nhuận 3 năm", "h2", "navy")
    rows = [("VN-Index", 67.1, "67,1%", "navy"), ("MAGEF", 64.31, "64,31%", "green"),
            ("DCDS", 61.27, "61,27%", "neutral"), ("MBVF", 58.93, "58,93%", "neutral")]
    y = top + 56
    for lab, v, s, col in rows:
        cv.text(lx0 + 18, y, lab, "body_m", "navy")
        cv.text(lx1 - 18, y, s, "body_m", "navy", anchor="ra")
        cv.rect(lx0 + 18, y + 24, lx1 - 18, y + 36, "track", r=6)
        cv.rect(lx0 + 18, y + 24, lx0 + 18 + (lx1 - lx0 - 36) * v / 70, y + 36, col, r=6)
        y += 58

    # Right: P/E with and without the Vingroup group
    rx0, rx1 = lx1 + gap, R
    cv.card(rx0, top, rx1, BOTTOM)
    cv.text(rx0 + 18, top + 18, "P/E VN-Index", "h2", "navy")
    cv.text(rx0 + 18, top + 56, "Toàn thị trường", "caption", "ink_3")
    cv.text(rx0 + 18, top + 72, "12,5 lần", "num_xl", "navy")
    cv.text(rx0 + 18, top + 140, "Loại nhóm Vingroup", "caption", "ink_3")
    cv.text(rx0 + 18, top + 156, "10,6 lần", "num_l", "green_700")
    cv.wrap(rx0 + 18, top + 200, "Quỹ bị giới hạn tỷ trọng mỗi mã, không dồn vốn vào vài cổ phiếu kéo chỉ số.",
            "body", "ink_2", cw - 36, lh=1.45)

    cv.save(out("quy-va-vn-index"))


def monthly_plan():
    cv, top = inline_frame(
        "Mua định kỳ 2 triệu/tháng trong 3 năm",
        "Vốn góp cộng dồn sau 36 lần mua đều nhau, không lần nào quyết định kết quả",
        eyebrow="MUA ĐỊNH KỲ",
        source="Ví dụ minh họa của DSC, chưa tính biến động NAV",
    )
    cv.card(MARGIN, top, R, BOTTOM)
    x0, x1 = MARGIN + 24, R - 24
    # 36 monthly purchases: bar height = cumulative contribution (2 → 72 million)
    n, gap = 36, 4
    bw = (x1 - x0 - gap * (n - 1) - 24) / n
    base = top + 150
    for i in range(n):
        yr = i // 12
        x = x0 + i * (bw + gap) + yr * 12
        h = 6 + 96 * (i + 1) / n
        col = "green" if i == n - 1 else "neutral"
        cv.rect(x, base - h, x + bw, base, col, r=2)
        if i % 12 == 11:
            cv.text(x + bw, base - h - 20, f"{(i + 1) * 2} triệu", "caption", "green_700" if i == n - 1 else "ink_3", anchor="ra")
    for yr, lab in enumerate(["Năm 1", "Năm 2", "Năm 3"]):
        xs = x0 + yr * (12 * (bw + gap) + 12)
        cv.text(xs, base + 10, lab, "caption", "ink_3")

    cv.line([(x0, base + 40), (x1, base + 40)], "line", 1)
    stats = [("Mỗi tháng", "2 triệu"), ("Số lần mua", "36 lần"), ("Tổng vốn góp", "72 triệu")]
    sw = (x1 - x0) / 3
    for i, (lab, val) in enumerate(stats):
        sx = x0 + i * sw
        cv.text(sx, base + 56, lab, "caption", "ink_3")
        cv.text(sx, base + 74, val, "num_m", "green_700" if i == 2 else "navy")
    tag(cv, x1, BOTTOM - 38, "Tháng NAV thấp mua được nhiều CCQ hơn", anchor_right=True)

    cv.save(out("mua-dinh-ky"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    featured()
    allocation_500()
    fund_vs_index()
    monthly_plan()
    print("Generated 4 images in", OUT)
