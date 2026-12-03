---
ID: CMP-261203-video-mo-tai-khoan-f0
Title: Video quảng cáo mở tài khoản cho người mới (A06 Học–Tập–Hỏi, A04 Bắt đầu dễ hơn)
Created: 2026-12-03
Updated: 2026-12-03
Channels: video
Owner: Chứng khoán DSC
---
Status: Chờ duyệt

# Video quảng cáo mở tài khoản cho người mới (A06 Học–Tập–Hỏi, A04 Bắt đầu dễ hơn)

> Nguồn: chuyển từ thư mục `demo/` (bộ demo creative cho quản lý, 01–02/12/2026). Brief creative gốc: [video/DSC_Creative_Demo_Brief.md](video/DSC_Creative_Demo_Brief.md). Toolchain và lịch sử: [video/demo-a06-a04/README.md](video/demo-a06-a04/README.md).
> **Kế hoạch trình quản lý (03/12/2026):** [DSC_Facebook_Ads_Plan_Summary_v1.3.html](DSC_Facebook_Ads_Plan_Summary_v1.3.html) — 5 concept (bỏ A01), media V05 trong `video/demo-a06-a04/ads/`, test 100.000đ/ngày; mục lục cố định + tổng quan 1 màn hình; thị trường từ crawl Ad Library 22/11 (`knowledge/raw/competitors/meta-ads-2026-11-22.json`, mẫu đối thủ ở `creative_refs/`). Dựng lại: `python build_plan_summary.py`.

## 1. Mục tiêu
- Mục tiêu kinh doanh: tăng số tài khoản chứng khoán mở mới từ người trẻ chưa có tài khoản DSC. Hiện là **bản demo ý tưởng cho quản lý**, chưa duyệt chạy.
- KPI chính + mục tiêu số: _(user điền khi chuyển sang chạy test; đo bằng đăng ký, không coi lượt xem là chuyển đổi)_
- Thời gian chạy: _(chưa chốt)_
- Ngân sách (nếu có ads): _(user điền — agent không tự đặt)_

## 2. Đối tượng
- Persona chính: người trẻ khoảng 22–35 tuổi (đề xuất creative, không phải toàn bộ F0), mới tìm hiểu đầu tư, chưa có tài khoản DSC.
- Nỗi sợ / kỳ vọng: không biết học ở đâu; chưa biết đặt lệnh, sợ mất tiền; không biết hỏi ai; ngại thủ tục.
- Insight: ba nhu cầu Học → Tập (tiền mô phỏng) → Hỏi (DSC Forum/Zalo) bổ trợ nhau, không phải ba bước bắt buộc.

## 3. Thông điệp
- Thông điệp chính: **Bắt đầu đầu tư chứng khoán cùng DSC — có đủ học, tập, hỏi.**
- Bằng chứng: khoá tân thủ qua livestream công khai; tài khoản đầu tư mô phỏng; DSC Forum + nhóm Zalo (theo DSC xác nhận). Không thêm số liệu, mức phí, ưu đãi chưa chốt.
- Offer: không.
- CTA: **Mở tài khoản chứng khoán DSC** (`/mo-tai-khoan`).
- Claim cần pháp chế / sản phẩm duyệt trước khi chạy thật:
  - A04: “Miễn phí mở tài khoản”, “An toàn, nhanh chóng”, “Đăng ký online ngay trên điện thoại”.
  - Câu điều kiện dưới CTA (A06, A04) do agent đề xuất.
  - Tên gọi chính thức khoá tân thủ; link DSC Forum / Zalo (chưa có, không gắn QR/link).
  - Quyền dùng nhạc Mixkit (Happy Times · mk_158), SFX Mixkit và 7 clip B-roll Mixkit (`assets/broll/credits.json`) cho quảng cáo trả phí.
    - ⚠️ **03/12/2026 (ghi theo yêu cầu user):** trang từng clip Mixkit ghi bản free 720p là *“personal use only — Mixkit Restricted License”*; dùng thương mại phải mua bản 4K (Envato). Chưa đọc toàn văn license video/nhạc. **Trước khi chạy thật: kiểm license hoặc thay footage sang Pexels (free, cho thương mại) và thay nhạc.** Demo nội bộ dùng tạm được.
  - Logo DSC độ phân giải cao (file hiện có nhỏ).

## 4. Kênh & việc con
| Kênh | Việc | Lệnh | File | Trạng thái |
|---|---|---|---|---|
| Video | A06 · nhạc + giọng (Leda, Happy Times) | `finish_v04.py a06 158` | `video/demo-a06-a04/DSC_DEMO_G1_A06_VID_9x16_SOUND_V04.mp4` | Chờ duyệt |
| Video | A06 · chỉ nhạc, không phụ đề karaoke | `finish_v04.py a06 158 novo` | `video/demo-a06-a04/DSC_DEMO_G1_A06_VID_9x16_MUSIC_V04.mp4` | Chờ duyệt |
| Video | A06 · B-roll | `finish_v04.py broll 158` | `video/demo-a06-a04/DSC_DEMO_G1_A06_VO-BROLL_9x16_V04.mp4` | Chờ duyệt |
| Video | A04 · bản V04 | `render_v04.py a04 158` → `finish_v04.py a04 158` | — | Chưa xuất (chờ user yêu cầu) |
| Ảnh | Key visual A06 / A04 | — | `video/demo-a06-a04/DSC_DEMO_G1_A06_IMG_V05.png`, `…G2_A04_IMG_V07.png` | Demo |
| Ảnh / video | A11, A05, A01, A02 | `/creative`, `/video` | — | Chưa làm (chờ duyệt style A06/A04) |

Đã chốt với user: giọng **Leda**; nhạc **Happy Times**, một bài chạy liền; visual số 3 là chủ thể (A06); A04 “Bắt đầu đầu tư chứng khoán dễ hơn cùng DSC!”, không dùng “Gỡ cả 3”. Chưa có lời duyệt MP4 V04 cuối.

## 5. Đo lường
- Nguồn số: Meta Ads MCP (khi chạy test), GA4 sự kiện mở tài khoản.
- Ngày đo: +7 / +14 / +28 ngày sau Live.
- Không publish, không tạo quảng cáo trên nền tảng khi chưa có lệnh rõ của user.
