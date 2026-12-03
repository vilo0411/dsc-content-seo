"""Images for cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau, built on dsc_design.py.
In-article infographics: 800x500 (CMS standard). Run from repo root:
    python projects/dsc/scripts/images/generate_buy_stock_online_images.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsc_design import (  # noqa: E402
    C, MARGIN, CANVAS, Canvas, inline_frame, tag,
)

OUT = "projects/dsc/knowledge/3-seo/content/images"
SLUG = "cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau"
W, H = CANVAS
R = W - MARGIN
BOTTOM = H - 58


def out(name):
    return os.path.join(OUT, f"{SLUG}-{name}.jpg")


def create_5step_pipeline_image():
    cv, top = inline_frame(
        "Quy trình 5 bước mua cổ phiếu online cho F0",
        "Thực hiện hoàn toàn trên điện thoại, cổ phiếu về lúc 13h00 ngày T+2",
        eyebrow="HƯỚNG DẪN",
        source="Áp dụng tại mọi công ty chứng khoán",
    )
    rows = [
        ("Mở TK eKYC", "CCCD gắn chip và tài khoản ngân hàng chính chủ", "3 phút"),
        ("Nạp tiền", "Chuyển khoản định danh hoặc Napas 24/7", "Tức thì"),
        ("Chọn mã CP", "Ưu tiên thanh khoản cao, lô chẵn 100 cp", "Từ 1,87 tr"),
        ("Đặt lệnh mua", "Dùng lệnh LO hoặc MP trong giờ giao dịch", "9h00–15h00"),
        ("Quản lý T+2", "Cổ phiếu về lúc 13h00 T+2, kỷ luật cắt lỗ", "T+2"),
    ]
    gap = 10
    cw = (R - MARGIN - gap * 4) / 5
    for i, (title, sub, tg) in enumerate(rows):
        x0 = MARGIN + i * (cw + gap)
        cv.card(x0, top, x0 + cw, BOTTOM)
        is_last = i == 4
        cv.rect(x0 + 12, top + 14, x0 + 44, top + 46, "navy" if is_last else "green", r=10)
        cv.text(x0 + 28, top + 30, str(i + 1), "num_m", "white" if is_last else "navy", anchor="mm")
        y = cv.wrap(x0 + 12, top + 58, title, "h2", "navy", cw - 24, lh=1.25)
        cv.wrap(x0 + 12, y + 6, sub, "body", "ink_2", cw - 24, lh=1.35)
        tag(cv, x0 + 12, BOTTOM - 34, tg)
    cv.save(out("quy-trinh-5-buoc"))


def create_capital_calculation_image():
    cv, top = inline_frame(
        "Vốn tối thiểu mua 1 lô 100 cổ phiếu (01/12/2026)",
        "Giá đóng cửa HOSE ngày 01/12/2026 · Chưa gồm phí sở giao dịch",
        eyebrow="CHI PHÍ THỰC TẾ",
        source="Nguồn: HOSE & Chứng khoán DSC (01/12/2026)",
    )
    # Left card: highlight stat + fee/tax breakdown
    lx0, lx1 = MARGIN, MARGIN + 230
    cv.card(lx0, top, lx1, BOTTOM)
    cv.text(lx0 + 18, top + 20, "VỐN KHỞI ĐIỂM TỪ", "eyebrow", "ink_3", tracking=1.0)
    cv.text(lx0 + 18, top + 44, "1,87 tr", "num_xl", "navy")
    cv.text(lx0 + 18, top + 100, "1 lô chẵn 100 cổ phiếu MBB", "body_m", "green_700")
    cv.line([(lx0 + 18, top + 132), (lx1 - 18, top + 132)], "line", 1)
    cv.text(lx0 + 18, top + 148, "Chi phí giao dịch 2 chiều", "h2", "navy")
    breakdown = [
        ("Phí mua (DSC)", "từ 0,1%"),
        ("Phí bán (DSC)", "từ 0,1%"),
        ("Thuế TNCN khi bán", "0,1%"),
    ]
    for idx, (lab, val) in enumerate(breakdown):
        yy = top + 184 + idx * 30
        cv.text(lx0 + 18, yy, lab, "body", "ink_2")
        cv.text(lx1 - 18, yy, val, "body_m", "navy", anchor="ra")
    cv.line([(lx0 + 18, BOTTOM - 44), (lx1 - 18, BOTTOM - 44)], "line", 1)
    cv.text(lx0 + 18, BOTTOM - 30, "Tổng 2 chiều", "body_m", "ink_2")
    cv.text(lx1 - 18, BOTTOM - 30, "~0,3%", "num_m", "green_700", anchor="ra")

    # Right card: horizontal bars for 5 tickers
    rx0, rx1 = lx1 + 16, R
    cv.card(rx0, top, rx1, BOTTOM)
    cv.text(rx0 + 20, top + 18, "Vốn 1 lô (100 cp) các mã đầu ngành", "h2", "navy")
    items = [
        ("MBB · 18.700 đ/cp", 1.87, "1,87 triệu", True),
        ("HPG · 20.200 đ/cp", 2.02, "2,02 triệu", False),
        ("TCB · 21.600 đ/cp", 2.16, "2,16 triệu", False),
        ("FPT · 45.600 đ/cp", 4.56, "4,56 triệu", False),
        ("VNM · 54.000 đ/cp", 5.40, "5,40 triệu", False),
    ]
    max_v = 5.40
    bx0, bx1 = rx0 + 20, rx1 - 20
    for idx, (lab, val, val_str, highlight) in enumerate(items):
        yy = top + 56 + idx * 50
        cv.text(bx0, yy, lab, "body_m", "navy" if highlight else "ink_2")
        cv.text(bx1, yy, val_str, "body_m", "green_700" if highlight else "navy", anchor="ra")
        cv.rect(bx0, yy + 22, bx1, yy + 34, "track", r=6)
        cv.rect(bx0, yy + 22, bx0 + (bx1 - bx0) * (val / max_v), yy + 34, "green" if highlight else "navy", r=6)
    cv.save(out("bang-tinh-von"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    create_5step_pipeline_image()
    create_capital_calculation_image()
