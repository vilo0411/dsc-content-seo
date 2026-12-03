---
title: "Thực trạng Backlink & Traffic SEO DSC + Kế hoạch Khắc phục (12/2026)"
created: "2026-12-03"
updated: "2026-12-03"
project: "dsc"
domain: "dsc.com.vn"
sources:
  - "DataForSEO Backlinks API (2026-12-03)"
  - "GSC Cache: audit/2026-11-10 (2026-08-10..2026-11-07 vs 2026-05-12..2026-08-09)"
  - "GSC Cache: dashboard/pages.json & pages.csv (2026-09-14..2026-10-13)"
  - "GSC Cache: page-queries-cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau.json (2026-07-16..2026-10-13)"
  - "SEO Dashboard MCP: query_search_analytics weekly/monthly 2025-12-01..2026-11-30 (kéo 2026-12-03)"
  - "SEO Dashboard MCP: get_google_updates (từ 2025-12-01)"
chart_report: "backlink-gsc-recovery-plan-2026-12.html"
---

# Thực trạng Backlink & Traffic SEO `dsc.com.vn` + Kế hoạch Khắc phục

> [!IMPORTANT]
> **Lưu ý về nguồn dữ liệu:**
> - **Backlinks:** Kéo trực tiếp từ **DataForSEO Backlinks API** ngày `2026-12-03` (domain `dsc.com.vn` + 2 URL trụ cột).
> - **GSC SEO:** Chuỗi theo tuần/tháng `2025-12-01 → 2026-11-30` kéo trực tiếp từ MCP `seo-dashboard` ngày `2026-12-03` (GSC trễ 3 ngày). Số cũ từ cache (kỳ 90 ngày) giữ lại ở §2.2 để đối chiếu.
> - **Biểu đồ:** [`backlink-gsc-recovery-plan-2026-12.html`](backlink-gsc-recovery-plan-2026-12.html) — clicks/vị trí theo tuần có đánh dấu các Google Update, backlink mất theo tháng, 2 bài trụ cột, query chính.

---

## 1. Tóm tắt điều hành (Executive Summary)

> [!IMPORTANT]
> **Kết luận đã sửa sau khi có dữ liệu GSC theo tuần (03/12/2026):** backlink **không phải nguyên nhân chính** làm traffic `/kien-thuc/` giảm. Bản nháp trước kết luận ngược lại vì chỉ so 2 khối 90 ngày.

**Nguyên nhân chính — 3 đợt Core Update + nhu cầu giảm:**

1. **Thời điểm mất backlink không khớp thời điểm mất traffic.** Trong 08–09/2026 (mất `3,432` backlinks và `730` referring domains), clicks `/kien-thuc/` đi ngang ở `~3.0–4.1k/tuần` và vị trí trung bình còn **tốt lên** (`8.15` tuần 03/08 → `6.85–6.94` tuần 14–28/09). Mức `-20.6%` trước đây là do kỳ so sánh (`05-12 → 08-09`) còn chứa các tuần 6–7k click của tháng 5, trước Core Update tháng 5.
2. **Ba nhịp giảm đều trùng Core Update:**
   - **March 2026 Core** (`27/03–08/04`): `cach-mua-co-phieu-online…` vị trí `3.58 → 10.42` (tuần 06/04 → 20/04); query `chơi chứng khoán` vị trí `2.99 → 5.08` (tháng 03 → 04).
   - **May 2026 Core** (`21/05–02/06`): `/kien-thuc/` `6,052 → 4,263` clicks/tuần; `chơi chứng khoán` vị trí `6.51 → 11.61` (tháng 05 → 06).
   - **November 2026 Core** (`10–24/11`): `/kien-thuc/` `5,386 → 3,180` clicks (`-41%`, 17–30/11 so với 03–16/11), vị trí `7.56 → 9.35`; `cach-dau-tu-chung-khoan…` vị trí `12.7 → 21.8`. Giảm lan ra nhiều bài không nhận link từ nhóm 16 báo (xem §2.3).
3. **Nhu cầu tìm kiếm giảm sau đỉnh thị trường tháng 3:** impressions `/kien-thuc/` `~1.0–1.1M/tuần` (03/2026) → `~0.3M/tuần` (06–10/2026); branded clicks `~650 → ~300/tuần`.

**Rủi ro phụ — hồ sơ backlink (vẫn cần làm sạch):**

4. **Mạng textlink exact-match vào thẳng 2 bài trụ cột:** hàng trăm đến gần 2.000 link `dofollow` từ **cùng ~16 domain báo/tạp chí tỉnh**, **100% anchor exact-match**, đặt trong bài tin không liên quan (BĐS, vụ án, giá vàng, bánh trung thu…). Google có thể đã bỏ qua (devalue) các link này qua các đợt Core/Spam — DataForSEO không thấy được việc này. Chỉ June 2026 Spam Update (`24–26/06`) trùng 1 tuần cả 2 bài rơi xuống vị trí `21–23` rồi hồi; August và September Spam Update không làm 2 bài tụt.
5. **Mất cân bằng anchor & spam/negative SEO:** anchor thương hiệu `dsc` chỉ `266` backlinks so với `mở tài khoản chứng khoán` `1,176`; có anchor bán link `TG @SEO_LINK*` và mạng domain rác `seo-anomaly-d-*.xyz` (`spam_score = 85–100`).

---

## 2. Hợp nhất xu hướng: GSC Traffic × DataForSEO Backlinks

### 2.1. Biến động Backlink toàn domain (12/2025 – 12/2026)

| Tháng | Rank | Tổng Backlinks | Backlinks Mới | Backlinks Mất | Referring Domains | Ref. Domains Mới | Ref. Domains Mất | Ghi chú xu hướng |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 2025-12 | 387 | 16,831 | 358 | 398 | 1,250 | 53 | 9 | Nền ổn định |
| 2026-01 | 385 | 14,943 | 194 | **2,092** | 1,298 | 54 | 4 | Rụng đợt 1 (mất >2.000 link) |
| 2026-02 | 385 | 14,994 | 390 | 318 | 1,305 | 15 | 5 | Đi ngang |
| 2026-03 | 384 | 14,931 | 247 | 347 | 1,313 | 23 | 9 | Đi ngang |
| 2026-04 | 384 | 14,814 | 226 | 368 | 1,333 | 20 | 3 | Đi ngang |
| 2026-05 | 384 | 14,741 | 180 | 976 | 1,373 | 64 | 13 | Bắt đầu xuất hiện `seo-anomaly-d-*.xyz` |
| 2026-06 | 383 | 14,393 | 657 | 782 | 1,363 | 17 | 28 | Thêm link từ `nghean24h.vn`, `danang24h.vn` |
| 2026-07 | 384 | 14,454 | 232 | 450 | 1,358 | 10 | 35 | Trước điểm gãy |
| **2026-08** | **382** | **12,793** | 214 | **2,082** | 1,355 | 48 | 35 | **Gãy đợt 2: mất 2,082 backlinks** |
| **2026-09** | **382** | **11,583** | 159 | **1,350** | **658** | 40 | **730** | **Sốc: mất 51.4% referring domains** |
| 2026-10 | 382 | 11,381 | 169 | 373 | 700 | 43 | 4 | Chạm đáy backlink |
| 2026-11 | — | — | 354 | 35 | — | 79 | 2 | Hồi nhẹ domain mới |
| 2026-12 (03/12) | 382 | 11,751 | 64 | 1 | 779 | 7 | 0 | Hiện tại (`spam_score = 10`) |

*(Số cột New/Lost lấy từ `timeseries_new_lost_summary/live`, tổng Backlinks & Referring Domains lấy từ `history/live` và `summary/live`)*

### 2.2. Đối chiếu với biến động GSC `/kien-thuc/` cùng giai đoạn

| Phạm vi GSC | Kỳ trước (`2026-05-12 → 2026-08-09`) | Kỳ sau (`2026-08-10 → 2026-11-07`) | Thay đổi | Khớp với mốc Backlink |
|---|---:|---:|---:|---|
| **Toàn `/kien-thuc/` (Clicks)** | 57,825 | 45,887 | **-11,938 (-20.6%)** | ⚠️ Không khớp: phần giảm nằm ở tháng 5 → 6 (Core 05/2026), không phải 08–09 — xem §2.3 |
| **Toàn `/kien-thuc/` (Impressions)** | 5,178,428 | 4,253,135 | **-925,293 (-17.9%)** | Suy giảm hiển thị diện rộng |
| **Toàn `/kien-thuc/` (CTR)** | 1.12% | 1.08% | -0.04 điểm % | CTR giảm nhẹ |
| **Nhóm `2a` (Nhập môn & TT)** | 625 clicks | 497 clicks | **-128 (-20.5%)** | Nhóm chứa bài *cách chơi chứng khoán* |
| **Nhóm `2b` (Thao tác mua/bán)** | 344 clicks | 240 clicks | **-104 (-30.2%)** | Nhóm chứa bài *cách mua cổ phiếu* |

**Các trang giảm click mạnh nhất trong `/kien-thuc/` (kỳ `08-10 → 11-07` vs kỳ trước):**
- `lai-suat-ngan-hang-dong-a`: `2,517 → 1,084` (`-1,433` clicks)
- `top-5-co-phieu-dang-dau-tu`: `2,377 → 1,413` (`-964` clicks)
- `top-5-co-phieu-nganh-chung-khoan-dang-dau-tu-nhat`: `1,818 → 1,258` (`-560` clicks, vị trí `5.06 → 5.99`)
- `cac-co-phieu-niem-yet-thuoc-tap-doan-vingroup-danh-sach`: `1,109 → 736` (`-373` clicks)
- `danh-sach-cac-dien-dan-chung-khoan-uy-tin-tai-viet-nam`: `580 → 210` (`-370` clicks)
- `cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau`: `391 → 239` (`-152` clicks, **#15 toàn site**)

### 2.3. Timeline GSC theo tuần × Google Update × Backlink (MCP, 03/12/2026)

| Giai đoạn | Clicks `/kien-thuc/`/tuần | Vị trí TB | Sự kiện Google | Sự kiện backlink | Đánh giá |
|---|---:|---:|---|---|---|
| 23/02 – 16/03 | 9.9k – 13.7k | 5.8 – 6.2 | — | Đi ngang | Đỉnh (nhu cầu thị trường cao) |
| 30/03 – 27/04 | 8.9k → 5.7k | 5.95 → 7.32 | March Core (27/03–08/04) | Đi ngang | **Giảm do Core** |
| 04/05 – 18/05 | 7.2k → 6.1k | 7.2 – 7.7 | — | Mất 976 BL (05) | Ổn định |
| 25/05 – 29/06 | 4.0k – 4.5k | 7.6 – 8.8 | May Core (21/05–02/06), Spam (24–26/06) | Mất 782 BL (06) | **Giảm do Core** |
| 06/07 – 03/08 | 3.9k – 4.5k | 8.0 – 8.2 | — | — | Đáy, đi ngang |
| 10/08 – 28/09 | 3.0k – 4.1k | 8.06 → 6.85 | Spam (18–21/08), Spam (24/09–08/10) | **Mất 3,432 BL, 730 RD** | **Không giảm, vị trí tốt lên** |
| 05/10 – 09/11 | 3.8k → 2.5k | 7.1 – 7.7 | Nov Core bắt đầu 10/11 | Hồi nhẹ (+43 RD) | Giảm nhẹ |
| 16/11 – 23/11 | 1.7k – 1.5k | 8.64 – 9.34 | Nov Core (10–24/11); Dec Core đã báo trước | Ổn định | **Giảm do Core** |

**Top trang mất click đợt Core 11/2026** (17–30/11 so với 03–16/11): `top-5-co-phieu-dang-dau-tu` `131 → 69` · `tu-dien-30-mo-hinh-nen…` `133 → 77` · `chi-so-ppi-la-gi` `60 → 10` · `cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau` `58 → 10` (vị trí `12.7 → 21.8`) · `lai-suat-ngan-hang-dong-a` `91 → 47` · `top-5-co-phieu-nganh-chung-khoan…` `96 → 58` · `thi-truong-tai-chinh-la-gi` `48 → 10`. Phần lớn không nằm trong nhóm nhận link exact-match → Google đánh giá lại chất lượng nội dung của cả mục.

**Query chính theo tháng:**
- `chơi chứng khoán` (chứa cụm): vị trí `2.99` (03) → `5.08` (04) → `6.51` (05) → `11.61` (06) → `8.13` (09) → `7.36` (10) → `11.18` (11). Impressions `18,966 → 7,025` (03 → 06).
- `mua cổ phiếu` (chứa cụm): vị trí `2.50` (03) → `5.49` (05) → `~5–6` (06–09) → `4.44` (10) → `6.97` (11). Impressions 06–09 giữ `10–12.7k`, tức là mất click chủ yếu do thứ hạng.

---

## 3. Phân tích sâu 2 bài trọng điểm (*Cách chơi chứng khoán* & *Cách mua cổ phiếu*)

### 3.1. Bài 1: `/kien-thuc/cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau`
*(Ghi chú: slug `cach-choi-chung-khoan` đang ở trạng thái `Merged` vào bài này trong `pages.csv`)*

- **Hiệu suất GSC:**
  - Theo snapshot `2026-07-16 → 2026-10-13` (so với kỳ trước):
    - `cách chơi chứng khoán`: **248 → 88 clicks (-64.5%)**, vị trí **3.71 → 4.94**
    - `chơi chứng khoán`: **80 → 19 clicks (-76.3%)**, vị trí `3.60 → 3.80`
    - `cach choi chung khoan`: **26 → 12 clicks (-53.8%)**, vị trí `2.54 → 3.48`
  - Theo snapshot 90 ngày (`08-10 → 11-07` vs `05-12 → 08-09`): tổng trang `659 → 608 clicks (-7.7%)`; riêng query `cách chơi chứng khoán` giảm `96 → 62` và `27 → 20`.
  - Theo snapshot 30 ngày (`2026-09-14 → 2026-10-13`): `218 clicks`, `13,641 impressions`, CTR `1.60%`, vị trí trung bình `8.26`.
- **Hồ sơ Backlink (DataForSEO):**
  - **1,986 backlinks** nhưng chỉ đến từ **22 referring domains** (trung bình **~90 link/domain**).
  - Nguồn tập trung: `saigonnews.vn` (609), `kinhtedothi.vn` (269), `doisongvietnam.vn` (217), `antt.vn` (155), `baothainguyen.vn` (122), `giaoducthoidai.vn` (87), `nghean24h.vn` (84), `tapchixaydung.vn` (68), `phapluatvacuocsong.vn` (68), `giadinhvaphapluat.vn` (67), `baotayninh.vn` (62), `danang24h.vn` (55), `truyenhinhnghean.vn` (39), `vinh24h.vn` (34), `hatinh24h.com.vn` (28), `baodongthap.vn` (18).
  - **100% Top 15 Anchor là từ khóa SEO exact/phrase-match:** `cách chơi chứng khoán` (469), `chơi chứng khoán` (361), `cách đầu tư chứng khoán` (224), `cách chơi cổ phiếu` (159), `hướng dẫn đầu tư chứng khoán` (137), `hướng dẫn chơi chứng khoán` (93)... **Không có anchor thương hiệu hoặc URL trần** trong top 15.
  - **Bằng chứng ngữ cảnh bất tự nhiên:** Trên `phapluatxahoi.kinhtedothi.vn`, các anchor `cách chơi chứng khoán` / `chơi cổ phiếu` được chèn `dofollow` vào các bài tin tức không liên quan (ví dụ: dự án BĐS *The Beverly Solari*, tin án *VKSND*, *người phụ nữ mất gần 1 tỷ đồng*...).

### 3.2. Bài 2: `/kien-thuc/cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau`

- **Hiệu suất GSC:**
  - Kỳ 90 ngày (`08-10 → 11-07` vs `05-12 → 08-09`): **391 → 239 clicks (-152 clicks, -38.9%)**, impressions `31,120 → 27,780 (-10.7%)`, CTR tụt **1.26% → 0.86%**.
  - Query chính `cách mua cổ phiếu`: clicks giảm `64 → 41` (nhóm chính) và `15 → 9` (nhóm phụ); `mua cổ phiếu như thế nào` giảm `38 → 29`.
  - Snapshot 30 ngày (`2026-09-14 → 2026-10-13`): chỉ còn `68 clicks`, `11,651 impressions`, **CTR cực thấp 0.58%**, vị trí `8.25`.
- **Hồ sơ Backlink (DataForSEO):**
  - **622 backlinks** chỉ từ **20 referring domains** (trung bình **~31 link/domain**).
  - **Cùng bộ 16 domain** như Bài 1 (`saigonnews.vn` 241, `kinhtedothi.vn` 82, `doisongvietnam.vn` 47, `antt.vn` 35, `phapluatvacuocsong.vn` 35, `baothainguyen.vn` 35, `giadinhvaphapluat.vn` 26, `giaoducthoidai.vn` 24, `nghean24h.vn` 23...).
  - **100% Top 7 Anchor là exact/phrase-match:** `cách mua cổ phiếu` (186), `mua cổ phiếu` (115), `cách mua chứng khoán` (102), `mua cổ phiếu như thế nào` (58), `mua cổ phiếu ở đâu` (57), `mua chứng khoán` (53), `hướng dẫn mua cổ phiếu` (51).
  - **Ngữ cảnh bất tự nhiên:** Chèn link `mua cổ phiếu` trong các bài `thi-truong-banh-trung-thu-2023...`, `gia-vang-hom-nay...`, `ha-noi-phan-dau-giai-ngan...` trên `phapluatxahoi.kinhtedothi.vn`.

---

## 4. Vấn đề Anchor Text & Spam toàn domain `dsc.com.vn`

1. **Tỷ lệ anchor thương mại quá cao so với thương hiệu:**
   - `mở tài khoản chứng khoán`: `1,176` bl (`23` rd)
   - `mở tài khoản chứng khoán online`: `611` bl (`20` rd)
   - `cách chơi chứng khoán`: `469` bl (`19` rd)
   - `chơi chứng khoán`: `361` bl (`19` rd)
   - Trong khi thương hiệu `dsc`: chỉ `266` bl (`24` rd).
2. **Spam / Negative SEO Anchors:**
   - `TG @SEO_LINK – BACKLINKS, HOMEPAGE LINKS, CROSSLINKS`: `171` bl / `45` rd (`spam=20`)
   - `TG @SEO_LINKK_ORDER – SEO BACKLINKS, HOMEPAGE LINKS, CROSSLINKS`: `122` bl / `27` rd (`spam=24`)
3. **Domain rác tự động:** Loạt domain `seo-anomaly-d-1.xyz` đến `seo-anomaly-d-30.xyz` (`backlinks_spam_score = 85–100`) trỏ về từ `05/2026` đến `11/2026`.

---

## 4b. Đối chiếu 3 mảng cho bài `cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau` (03/12/2026)

### Backlink đối thủ (DataForSEO `backlinks/summary/live`, 03/12, chi phí $0.43)
SERP "cách chơi chứng khoán" (cache 18/11): DSC không có trong top 8.

| Site (top SERP) | Domain rank | Ref. domains (domain) | Backlinks vào **trang** đang rank | RD vào trang |
|---|---:|---:|---:|---:|
| **DSC** (vị trí ~12–25) | 382 | 779 | **1,986** | 22 |
| vpbanks #1 | 465 | 827 | 69 | 17 |
| vcbs #2 | 336 | 1,272 | 0 | 0 |
| hdbank #3 | 425 | 2,687 | 1 | 1 |
| acbs #5 | 359 | 988 | 1 | 1 |
| vfs #6 | 226 | 780 | 0 | 0 |

→ Đối thủ rank top gần như **không có link vào trang**. Domain rank của DSC ngang hoặc cao hơn VCBS/ACBS/VFS. **Thiếu backlink không phải lý do**; 1,986 link exact-match từ 22 domain có khả năng bị bỏ qua hoặc kìm hạng.

### Content
- **Sửa quá nhiều lần:** crawler ghi nhận ~20 lần đổi nội dung từ 14/10 → 02/12, gồm 4 lần viết lại lớn (+745/−804 dòng) đúng lúc November Core đang chạy (18–22/11). Title đổi 23/10. Thân bài live ~3,500 từ (số 4,648 của crawler tính cả khung trang), đối thủ top ~1,650–2,700 từ. Google chưa kịp đánh giá xong bản nào thì đã đổi bản khác.
- **Lệch ý định:** slug `cach-dau-tu…` nhưng title "Cách chơi chứng khoán", gộp từ bài `cach-choi-chung-khoan`. Query `đầu tư chứng khoán cho người mới bắt đầu` vị trí 21 → 40; `cách chơi chứng khoán` 7.2 → 14.3; còn `cách chơi cổ phiếu` vẫn 5.6.
- **Bài nội bộ chung ý định:** `cac-kinh-nghiem-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau` (1,526 impr, vị trí 32), `dau-tu-chung-khoan-tren-dien-thoai…`, `choi-chung-khoan-co-giau-khong`.
- **Internal link:** 28/10 mất 25 link nội bộ trỏ vào (anchor "đầu tư chứng khoán", "cách chơi chứng khoán…") → 342 còn 317.

### Technical (crawl dashboard 28/11, 200/848 URL, chỉ HTTP/HTML)
- 2 bài trụ cột: 200, canonical tự trỏ, 1 H1, không noindex. Toàn site 0 lỗi; 3 URL sitemap bị 301; `/kien-thuc` thiếu H1.
- **Chưa có dữ liệu:** Core Web Vitals (dashboard chưa lưu lần đo nào), render JS, URL Inspection (lần cuối 24/06/2026).

## 5. Kế hoạch hành động (cập nhật 03/12/2026)

> [!IMPORTANT]
> **Nguyên tắc**
> 1. **Đóng băng 2 bài trụ cột** (`cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau`, `cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau`): không sửa nội dung, title hay link vào bài cho đến khi December 2026 Core Update chạy xong + 2 tuần. Bài đã bị sửa ~20 lần trong 7 tuần, sửa tiếp chỉ làm nhiễu số đo.
> 2. **Bài lệch chủ đề mà có traffic thì giữ và tận dụng** (lãi suất tiết kiệm, vàng…): không gỡ, không noindex, chỉ làm cầu nối sang chứng khoán. Chỉ gộp hoặc noindex bài **không có traffic**.
> 3. Mỗi thay đổi lên site đều ghi `create_annotation` trên dashboard và có số đo trước/sau.

### Giai đoạn 1 — Đo & khoanh vùng (04–10/12)

| # | Việc | Ai làm | Đầu ra / tiêu chí xong |
|---|---|---|---|
| 1.1 | Ghi annotation: "Freeze 2 bài trụ cột từ 03/12" và 4 lần viết lại 18–22/11 | Agent (MCP) | 2 annotation trên dashboard |
| 1.2 | GSC thủ công: **Manual Actions**, **Security Issues** | SEO | Ảnh chụp, ghi "Không có" hoặc chi tiết |
| 1.3 | **URL Inspection** 2 bài trụ cột: Google đang index bản ngày nào, HTML render có đủ nội dung không, canonical Google chọn | SEO | Bảng 2 dòng: ngày crawl, canonical, render OK? |
| 1.4 | **Crawl stats** (Settings → Crawl stats, 90 ngày): thời gian phản hồi trung bình, tỷ lệ 5xx, số request/ngày có giảm trước các đợt Core không | SEO | 3 số + ảnh chụp |
| 1.5 | **Tốc độ**, xem chi tiết bên dưới | SEO + Agent | Bảng LCP/INP/CLS field + lab cho 5 URL |
| 1.6 | **Kiểm kê `/kien-thuc/`**: sitemap 848 URL × clicks/impr 12 tháng × chủ đề → chia 4 nhóm (bảng dưới) | Agent | `content/audits/kien-thuc-inventory-2026-12.csv` + tóm tắt |
| 1.7 | **E-E-A-T** so với 5 bài top "cách chơi chứng khoán" (VPBankS, VCBS, HDBank, Prudential, ACBS): tác giả/người duyệt, ngày cập nhật, nguồn trích, disclaimer, trang Giới thiệu/giấy phép | Agent | Bảng so sánh + danh sách thiếu |
| 1.8 | SERP "cách mua cổ phiếu" kiểm **bằng tay** (script trả kết quả sai): top 10, có AI Overview không, DSC đứng thứ mấy | SEO | Ảnh chụp SERP mobile |
| 1.9 | Đối chiếu hợp đồng textlink với 16 báo: gói nào hết hạn 08–09/2026, gói nào còn chạy | SEO/Marketing | Danh sách đối tác + trạng thái |

**Đo tốc độ (1.5).** Ngày 03/12 chưa đo được: PSI hết quota chung (HTTP 429) vì `.env` không có `PAGESPEED_API_KEY`; Lighthouse local cần `npx` tải gói về chạy Chrome tự động (rủi ro bị Kaspersky chặn). Cách làm, chọn 1:
- (a) Tạo API key PageSpeed (Google Cloud, miễn phí) → thêm `PAGESPEED_API_KEY=` vào `.env` → agent chạy `python scripts/pagespeed.py --force --runs 3 --url …` (có cả CrUX field data);
- (b) Chạy ở tab Performance của dashboard → agent đọc lại bằng `get_technical_analysis`;
- (c) Mở pagespeed.web.dev bằng tay cho 5 URL, gửi ảnh chụp.

URL cần đo: 2 bài trụ cột · `top-5-co-phieu-dang-dau-tu` (bài đối chứng có traffic) · `/kien-thuc` · `/`. Thêm báo cáo **Core Web Vitals** trong GSC (mobile: số URL Poor / Needs improvement và từ ngày nào). Ngưỡng: LCP ≤ 2.5s · INP ≤ 200ms · CLS ≤ 0.1. Có lỗi → gửi đội web (workspace không sửa code site).

**4 nhóm kiểm kê `/kien-thuc/` (1.6)** — số sơ bộ 90 ngày, chỉ tính trên 500 URL nhiều click nhất (phân loại lệch chủ đề theo slug, cần rà lại tay):

| Nhóm | Số bài | Clicks 90 ngày | Xử lý |
|---|---:|---:|---|
| A. Chủ đề chứng khoán, có traffic (≥ 30 click) | ~276 | ~31.6k | Bảo vệ; tối ưu theo thứ tự mất click |
| B. **Lệch chủ đề, có traffic** (lãi suất tiết kiệm, vàng, BĐS…) | ~28 | ~3.5k | **Giữ + làm cầu nối** (Giai đoạn 2.2) |
| C. Chủ đề chứng khoán, ít traffic (1–29 click) | ~189 | ~3.7k | Gộp vào bài mạnh cùng ý định (301) nếu trùng; còn lại giữ |
| D. 0 click (cả 2 chủ đề) | đếm ở bước 1.6 | 0 | Lệch chủ đề → noindex/gỡ sitemap; chứng khoán → gộp hoặc viết lại |

### Giai đoạn 2 — Nền tảng toàn mục (11/12 – 09/01), không đụng 2 bài trụ cột

**2.1 E-E-A-T toàn `/kien-thuc/`** (theo kết quả 1.7)
- Thêm box "Tác giả / Người kiểm duyệt" (chuyên viên phân tích hoặc môi giới có chứng chỉ hành nghề, link trang hồ sơ), ngày cập nhật thật, nguồn trích dẫn (HOSE/HNX/UBCKNN), disclaimer đầu tư.
- Trang Giới thiệu: giấy phép UBCKNN, đội ngũ. Thông tin nào cần lãnh đạo xác nhận → ghi vào `knowledge/1-brand/confirm-with-leadership.md`.
- Làm theo mẫu trước ở 10 bài nhóm A mất click nhiều nhất đợt Core 11/2026 (§2.3), rồi mở rộng.

**2.2 Tận dụng bài lệch chủ đề có traffic (nhóm B)**
- **Lãi suất tiết kiệm** (~11 bài: Đông Á 810, LPBank 663, Agribank 183, MB 89, Sacombank 72… click/90 ngày):
  - Cập nhật bảng lãi suất mới nhất. `lai-suat-ngan-hang-dong-a` mất 2,291 → 810 click, kiểm tra trước xem số liệu có cũ không.
  - Thêm khối "Lãi tiết kiệm so với lợi suất trái phiếu / chứng chỉ quỹ / cổ tức" và link sang bài chứng khoán tương ứng.
  - Thêm 1 CTA mềm theo `rules.py cta`.
- **Vàng** (`app-dau-tu-vang` 205, `nen-mua-vang-mieng-sjc-hay-pnj` 158, `san-giao-dich-vang`, `co-nen-ban-vang…`…): thêm "vàng vs cổ phiếu ngành vàng bạc đá quý (PNJ)", link sang bài cổ phiếu liên quan.
- Mục tiêu: các bài này thành bài vệ tinh dẫn link nội bộ vào cụm chứng khoán, không đứng riêng lẻ.
- Không đổi URL/slug. Mỗi lô 5 bài, ghi annotation.

**2.3 Dọn nhóm C/D**
- Gộp các bài trùng ý định vào bài mạnh nhất (301). Riêng `cac-kinh-nghiem-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau` (vị trí 32) **chưa gộp vào bài trụ cột** cho đến Giai đoạn 3.
- Noindex + gỡ sitemap bài lệch chủ đề 0 click.
- Sửa 3 URL sitemap đang 301 (`cach-mua-co-phieu-pow`, `cach-mua-co-phieu-vre`, `chien-luoc-giao-dich-ket-hop-bollinger-bands-va-duong-ma`), thêm H1 cho `/kien-thuc`.

**2.4 Backlink: giảm rủi ro**
- Với 16 báo tỉnh: link nằm trong bài lạc chủ đề (BĐS, vụ án, giá vàng, bánh trung thu) → đề nghị gỡ, hoặc đổi sang anchor thương hiệu/URL trần + `rel="sponsored"`. Không mua thêm textlink exact-match.
- Disavow chỉ nhóm rác: `seo-anomaly-d-*.xyz` + domain mang anchor `TG @SEO_LINK*`. Agent xuất file `disavow-2026-12.txt` để duyệt; SEO tự nộp trên GSC.
- **Không đặt mục tiêu tăng backlink cho 2 bài trụ cột.** Đối thủ top có 0–69 link vào trang (§4b).

**2.5 Tốc độ:** sửa theo kết quả 1.5, gửi đội web kèm danh sách lỗi.

### Giai đoạn 3 — Làm lại 2 bài trụ cột 1 lần duy nhất (sau Dec Core + 2 tuần, dự kiến giữa 01/2027)

1. **Đo Dec Core** trước: so 14 ngày trước/sau theo 4 nhóm kiểm kê. Nếu cả mục hồi (nhờ Giai đoạn 2) thì giảm mức sửa bài trụ cột.
2. **Chốt 1 ý định cho mỗi bài:**
   - `cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau`: chọn giữa "cách chơi chứng khoán" (title hiện tại) và "đầu tư chứng khoán cho người mới" (slug). Đề xuất: giữ "cách chơi chứng khoán cho người mới", vì query này có nhiều impressions nhất.
   - Gọn lại còn ~2,500 từ (thân bài hiện ~3,500, đối thủ ~1,650–2,700), trả lời ngay đoạn đầu.
   - Gộp `cac-kinh-nghiem-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau` vào (301).
   - Khôi phục link nội bộ đã mất ngày 28/10, anchor đa dạng.
3. `cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau`: làm tương tự theo SERP kiểm ở 1.8.
4. Publish **1 lần**, ghi annotation → **đóng băng 6 tuần**, chỉ đo.

### Theo dõi hằng tuần (thứ Hai, qua `/weekly`)

| Chỉ số | Nguồn | Mốc hiện tại (03/12) | Mục tiêu sau Giai đoạn 3 |
|---|---|---|---|
| Clicks `/kien-thuc/`/tuần | GSC | 1,542 (tuần 23/11) | Về ≥ 3,000 (mức 09–10/2026) |
| Vị trí TB `/kien-thuc/` | GSC | 9.34 | ≤ 7.5 |
| Clicks nhóm B (lệch chủ đề) | GSC | ~3.5k / 90 ngày | Giữ ≥ mức hiện tại |
| Vị trí `cách chơi chứng khoán` | GSC | 14.3 (17–30/11) | ≤ 8 |
| Vị trí `cách mua cổ phiếu` (chứa cụm) | GSC | 6.97 (tháng 11) | ≤ 5 |
| CWV mobile (URL Poor) | GSC / PSI | chưa đo | 0 URL Poor |
| Referring domains | DataForSEO | 779 | Không mất đột biến > 100/tháng |

---

## 6. Kết quả triển khai 03/12/2026

### 6.1 Đã xong
| Việc | Kết quả | File |
|---|---|---|
| 1.6 Kiểm kê `/kien-thuc/` (sitemap 848 URL × GSC 12 tháng × cụm registry) | A: 659 bài chứng khoán ≥ 30 click (283k click) · **B: 25 bài lệch chủ đề ≥ 30 click (10.4k click)** · B-low: 16 · C: 137 bài 1–29 click · D: 9 bài chứng khoán 0 click · D-off: 2 bài lệch 0 click. 844/848 URL đều có impressions → **dọn bài không traffic không phải đòn bẩy chính**. | `content/audits/kien-thuc-inventory-2026-12.csv` |
| 1.7 E-E-A-T trong bài (DSC vs 6 bài top, đếm tín hiệu trong thân bài) | DSC **nhiều tín hiệu hơn** đối thủ: 9 ví dụ có số, 8 lần dẫn nguồn, có giấy phép + miễn trừ; đối thủ gần như 0. Đối thủ thắng nhờ **uy tín thương hiệu** (ngân hàng/bảo hiểm lớn), không nhờ nội dung bài → viết lại bài không giải quyết được. Chưa đo tín hiệu ngoài thân bài (khung trang, schema). | — |
| 2.4 Danh sách xin gỡ / đổi anchor | 1,621 link từ 21 domain vào 2 bài trụ cột: 1,020 link nằm trong bài **không liên quan** (đề nghị gỡ), 601 link trong bài về chứng khoán (giữ, đổi anchor thương hiệu + `rel=sponsored`). Nhiều nhất: doisongvietnam.vn 217, giaoducthoidai.vn 103, baothainguyen.vn 82. Bài 1 bị giới hạn 1,000/1,986 link. | `content/audits/backlink-outreach-2026-12.csv` |
| 2.4 File disavow nháp | 473 domain: 237 có spam_score ≥ 60 (gồm 122 `seo-anomaly-d-*`), còn lại mang anchor `TG @SEO_LINK*`. **Cần SEO duyệt trước khi nộp** (có 5 domain `.vn` lạ: nghienorder, tanaplastic, tanhoaphupccc, thelandmark35, viettas). | `content/audits/disavow-2026-12.txt` |
| Chẩn đoán bài lệch chủ đề lớn nhất | `lai-suat-ngan-hang-dong-a`: traffic chủ yếu từ query **"lãi suất ngân hàng Vikki…"** (Đông Á đã đổi tên Vikki Bank). 90 ngày: 1,343 → 365 click; query chính vị trí 3.7 → 6.0, CTR 8.5% → 2.0%. Bài vẫn lấy "Đông Á" làm trọng tâm. | — |

Chi phí DataForSEO ngày 03/12: $0.43 + $0.17.

### 6.2 Hàng đợi sửa trên CMS (làm được ngay, 1 bài/session, qua `/optimize`)
Không đụng 2 bài trụ cột (đang đóng băng).
1. `lai-suat-ngan-hang-dong-a` → đổi trọng tâm sang **"Lãi suất ngân hàng Vikki (Đông Á cũ)"**: title, H1, meta, bảng lãi suất tháng 12/2026, đoạn giải thích đổi tên; thêm khối so sánh với lợi suất trái phiếu/CCQ + link sang bài chứng khoán. Không đổi URL.
2. `lai-suat-gui-tiet-kiem-ngan-hang-lpbank` (663 vs 1,045 click/90 ngày) → kiểm query tương tự, cập nhật bảng lãi suất.
3. Lô lãi suất còn lại (Agribank, MB, VietinBank, ACB, Sacombank, VPBank, SHB, Vietcombank, HDBank, VIB, BIDV, "ngân hàng nào cao nhất") → chỉ cập nhật số liệu + 1 khối cầu nối + link; làm theo lô 5 bài.
4. Lô vàng (`app-dau-tu-vang` đang tăng 24 → 205, `nen-mua-vang-mieng-sjc-hay-pnj`, `san-giao-dich-vang`, `co-nen-ban-vang-thoi-diem-nay`, `co-nen-dau-tu-vang-thoi-diem-nay`, `nen-mua-vang-o-ngan-hang-hay-tiem-vang`, `co-100-trieu-nen-mua-vang-hay-gui-tiet-kiem`) → thêm so sánh vàng và cổ phiếu (PNJ), link sang cụm cổ phiếu.
5. Nhóm D-off (2 bài: `cach-dau-tu-tien-ao`, `100-trieu-gui-ngan-hang-lai-bao-nhieu-1-thang`) → noindex nếu CMS có ô noindex; không có thì đưa vào backlog dev.

### 6.3 Việc chờ dev / quyền truy cập (làm sau)
| # | Vấn đề | Bằng chứng | Đề xuất |
|---|---|---|---|
| D1 | **URL không tồn tại trả 307 về `/kien-thuc`** thay vì 404 (soft 404) | `/kien-thuc/xyz-khong-ton-tai-123` → 307 → `/kien-thuc`. GSC ghi impressions cho hàng trăm URL gõ sai (vd. `cach-dau-tu-chung-khoan-cho-nguoi-mas-bat-dau`) | Trả 404/410 cho slug không tồn tại |
| D2 | **URL cũ `cach-choi-chung-khoan` (đã gộp) trả 307 về `/kien-thuc`**, không 301 về bài gộp | curl 03/12 | 301 → `/kien-thuc/cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau` (nếu CMS có trình quản lý redirect thì SEO tự làm) |
| D3 | 3 URL trong sitemap đang 301 | crawl dashboard 28/11 | Thay bằng URL đích trong sitemap |
| D4 | `/kien-thuc` không có H1 | crawl dashboard 28/11 | Thêm H1 |
| D5 | Tốc độ / Core Web Vitals chưa đo | PSI 429, không có API key | Thêm `PAGESPEED_API_KEY` vào `.env` hoặc đo ở tab Performance của dashboard |
| D6 | Token MCP thiếu quyền `annotations:write` | lỗi khi tạo annotation 03/12 | Kết nối lại MCP với quyền annotation, rồi ghi 2 annotation ở mục 1.1 |
| D7 | Kiểm tra `https://dsc.com.vn` (không www) từ mạng ngoài | Từ mạng nội bộ DNS trỏ IP 192.168.50.x, chứng chỉ không tin cậy | Đảm bảo 301 → `https://www.dsc.com.vn` |
