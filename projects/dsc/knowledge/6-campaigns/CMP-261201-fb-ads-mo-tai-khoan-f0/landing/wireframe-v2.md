---
campaign: CMP-261201-fb-ads-mo-tai-khoan-f0
type: wireframe
version: v2
created: 2026-12-01
---

# Wireframe LDP Mở Tài Khoản DSC (v2 — Visual-first, 2 Form)

## Nguyên tắc chỉnh sửa từ feedback v1
1. **Giảm ~50% chữ:** Mỗi block chỉ giữ 1 tiêu đề ngắn + 1–2 dòng trọng tâm, thay card chữ dài bằng **ảnh người / mockup app / graphic trực quan**.
2. **Form đầy đủ trường như `dsc.com.vn/mo-tai-khoan`:**
   - Họ và tên
   - Số CCCD (12 số)
   - Số điện thoại
   - Email
   - Mật khẩu (tạo mật khẩu đăng nhập)
   - Mã người giới thiệu / Môi giới (tùy chọn)
   - Checkbox đồng ý điều khoản + Nút CTA
3. **Kiến trúc 2 Form + Điều hướng CTA:**
   - **Form 1 (Đầu trang — Hero):** Khách từ Facebook Ads vào điền ngay không cần cuộn.
   - **Form 2 (Cuối trang — Closing `#form-cuoi`):** Toàn bộ nút CTA ở các section giữa trang đều cuộn xuống Form 2 này.

---

## Sơ đồ bố cục Desktop (1200px)

```text
+-------------------------------------------------------------------------+
| [Logo DSC]                                       [Nút: Mở tài khoản] ───┼──> cuộn xuống #form-cuoi
+-------------------------------------------------------------------------+
| SECTION 1: HERO (Nền Gunmetal -> Pine Teal + Graphic 3D/Ảnh người)       |
|                                                                         |
|  [CỘT TRÁI - 55%]                      [CỘT PHẢI - 45% (FORM 1 - DEMO)] |
|  Eyebrow: Mở tài khoản eKYC 3 phút     +------------------------------+ |
|  H1: Mở tài khoản chứng khoán DSC      | Đăng ký mở tài khoản DSC     | |
|      Có Môi giới 1:1 đồng hành         | [ Họ và tên                ] | |
|  1 câu phụ ngắn + 3 badge tin cậy:     | [ Số CCCD (12 số)          ] | |
|  • HOSE/HNX/VSDC • Phí từ 0,1%         | [ Số điện thoại ] [ Email  ] | |
|                                        | [ Mật khẩu      ] [ Mã GT  ] | |
|  [ ẢNH / VISUAL HERO: Ảnh chuyên gia   | [x] Đồng ý điều khoản DSC    | |
|    tư vấn / nhà đầu tư trẻ cầm điện    | [  Mở tài khoản ngay (Lime) ]| |
|    thoại + Mockup App DSC Trading ]    +------------------------------+ |
+-------------------------------------------------------------------------+
| SECTION 2: 3 LỢI ÍCH CỐT LÕI (Ít chữ, chia 2 vế Visual + Highlights)    |
|                                                                         |
|  [CỘT TRÁI: Mockup màn hình App DSC    [CỘT PHẢI: 3 điểm ngắn có icon]  |
|   Trading hiển thị bảng giá & lệnh]     1. eKYC 3 phút, 0đ phí duy trì  |
|                                         2. Môi giới 1:1 kèm từ lệnh đầu |
|                                         3. Phí từ 0,1%, nạp BIDV 963369 |
|                                        [ Nút CTA: Mở tài khoản ngay ] ──┼──> #form-cuoi
+-------------------------------------------------------------------------+
| SECTION 3: QUY TRÌNH 3 BƯỚC (Graphic minh họa 3 bước trực quan)         |
|                                                                         |
|   [ Graphic 1 ]          [ Graphic 2 ]          [ Graphic 3 ]           |
|   (Ảnh/Icon quét CCCD)   (Icon/App nạp tiền)    (Ảnh đặt lệnh 1:1)      |
|   B1. Nhập thông tin     B2. Nạp vốn từ 2-3tr   B3. Đặt lệnh đầu tiên   |
|       & eKYC 3 phút          qua BIDV 963369        cùng Môi giới 1:1   |
|                                                                         |
|                      [ Nút CTA: Mở tài khoản ngay ] ────────────────────┼──> #form-cuoi
+-------------------------------------------------------------------------+
| SECTION 4: BẰNG CHỨNG & ĐỒNG HÀNH 1:1 (Ảnh người thật + Số liệu)        |
|                                                                         |
|  [CỘT TRÁI: Số liệu DSC ngắn gọn]      [CỘT PHẢI: Ảnh đội ngũ / chuyên  |
|  • Thành lập 2006 • Niêm yết HOSE       gia môi giới DSC đang tư vấn    |
|  • Thành viên HOSE / HNX / VSDC         trực tiếp cho khách hàng F0]    |
|  • Kết nối BIDV, VCB, VTB, TCB, VIB                                     |
+-------------------------------------------------------------------------+
| SECTION 5: FAQ RÚT GỌN (4 câu Accordion — mặc định đóng gọn)            |
|  ▸ Mở tài khoản online có mất phí duy trì không?                        |
|  ▸ Vốn vài triệu đồng có được Môi giới 1:1 hỗ trợ không?                |
|  ▸ Vì sao phí từ 0,1% thay vì 0%?                                       |
|  ▸ Nạp và rút tiền trên DSC Trading có nhanh không?                     |
+-------------------------------------------------------------------------+
| SECTION 6: CLOSING + FORM 2 (#form-cuoi)                                |
|                                                                         |
|  [CỘT TRÁI: Lời chốt + Cam kết]        [CỘT PHẢI: FORM 2 - ĐẦY ĐỦ]      |
|  H2: Bắt đầu hành trình đầu tư         +------------------------------+ |
|      cùng Chứng khoán DSC              | Mở tài khoản DSC ngay (Demo) | |
|  • Miễn phí mở & duy trì               | [ Họ tên / CCCD / SĐT / ... ]| |
|  • Có chuyên gia 1:1 giải đáp          | [  Mở tài khoản ngay (Lime) ]| |
|                                        +------------------------------+ |
+-------------------------------------------------------------------------+
| FOOTER: Pháp lý Công ty Cổ phần Chứng khoán DSC + Miễn trừ rủi ro       |
+-------------------------------------------------------------------------+
```

## Tài nguyên hình ảnh cần chuẩn bị (trước/khi dựng HTML v2)
1. **Hero / Section 4 (Ảnh người):** Ảnh chuyên gia tư vấn tài chính / nhà đầu tư trẻ dùng điện thoại tông màu tối/xanh (hoặc sinh bằng `image-generator` / ảnh thật của DSC nếu user cung cấp).
2. **Section 2 (Mockup App):** Graphic minh họa màn hình App DSC Trading (đặt lệnh / bảng giá tối giản).
3. **Section 3 (3 bước):** 3 graphic vector/SVG sạch theo palette DSC (`#1D4130`, `#2AD03D`, `#8CFFCC`).
