# Marketing Context — Chứng khoán DSC

> File nền chung. **Skill nào ngoài SEO cũng đọc file này trước** (giống `ak-init` / `product-marketing-context`).
> File này chỉ tóm tắt và trỏ link. Số liệu sản phẩm (phí, margin, mã nạp tiền…) **không chép vào đây**: lấy từ `knowledge/1-brand/brand-facts.json` (có trạng thái verified / needs_confirmation).
> Cập nhật: 2026-11-19.

## 1. Doanh nghiệp & sản phẩm
- **Thương hiệu:** Chứng khoán DSC — dsc.com.vn. Chi tiết: `knowledge/1-brand/profile.md` (§0 = định vị nội dung + thực thể trung tâm; cụm core/outer: `python scripts/registry.py cluster`).
- **Sản phẩm bán qua marketing số:**
  - Mở tài khoản online (eKYC) — offer chính, URL `https://www.dsc.com.vn/mo-tai-khoan`.
  - Môi giới 1:1 + Margin — khách giao dịch chủ động.
  - DSC Invest (ủy thác, vốn lớn) — tư vấn 1:1, không chốt online.
- **Nghiệp vụ / quy trình thật** (nạp tiền, tiểu khoản, eKYC): `knowledge/1-brand/service-operations.md`.
- **Nhận diện hình ảnh (mọi thiết kế):** `knowledge/1-brand/DESIGN.md` v1.0 + máy đọc `brand.json` — palette Gunmetal `#272D2B` · Pine Teal `#1D4130` · Lime `#2AD03D` · Emerald `#1BBE72` · Frosted Mint `#8CFFCC` · White, font duy nhất Plus Jakarta Sans, ảnh trừu tượng xanh. Không tự đặt hex/font.

## 2. Khách hàng & Voice of Customer (VoC)
- **ICP & Phân bổ nguồn lực:** `knowledge/1-brand/icp.md` (trọng tâm chuyển đổi số P2 F0 & P3 Active Trader).
- **4 persona:** P1 Tiết kiệm · P2 F0 · P3 Active Trader · P4 Vốn lớn — `knowledge/1-brand/personas.md`. Tra nhanh: `python scripts/persona.py --matrix`; chi tiết 1 persona: `python scripts/persona.py P2 [--part bridge|tone]`.
- **CTA theo persona:** P1 "Tìm hiểu thêm" · P2 "Mở tài khoản — 3 phút" · P3 "Trao đổi với chuyên gia" · P4 "Đặt lịch tư vấn".
- **Ngôn ngữ khách hàng thật (VoC) & 5 Rào cản chuyển đổi (Objections):** `knowledge/2-market/research/voc-objections.md` (trích xuất từ SERP PAA + GSC thật) — dùng cho mục Xử lý lo ngại / FAQ của Landing Page, Hook quảng cáo và Product Bridge.
- **So sánh sản phẩm/phí với đối thủ & Lịch mùa vụ chứng khoán:** `knowledge/2-market/account-opening-comparison.md` và `knowledge/2-market/market-landscape.md` (§4).

## 3. Kênh

**Tham khảo thiết kế poster / social / campaign:** `knowledge/1-brand/design-references/README.md` → gallery `index.html` + `playbook.md`. Chọn 1–2 ref, ghi kỹ thuật muốn học trong brief; luôn chuyển sang chuẩn DESIGN.md. Ảnh ref chỉ để nghiên cứu, không phải asset sản xuất đã duyệt.

**Nền tảng và feedback thiết kế:** `knowledge/1-brand/design-references/design-foundations-dsc.md` — tài liệu vận dụng từ hướng dẫn user cung cấp và phân tích poster thử nghiệm v1. Dùng để chốt thứ tự nhìn, trục và nhóm nội dung trước khi tạo hình; QA kỹ thuật không thay thế đánh giá ý tưởng/thị giác.

| Kênh | Vai trò | Skill | Output |
|---|---|---|---|
| SEO (dsc.com.vn/kien-thuc) | Kênh chính, tạo traffic + lead | `/write`, `/optimize`, `/weekly`… | `knowledge/3-seo/content/` |
| Google Ads | Lead trả phí cho keyword mua ngay | `/ads-audit`, `/ads-copy` | `knowledge/4-channels/ads/` |
| Social / syndication (Facebook, LinkedIn, Zalo, Pinterest…) | Phân phối lại bài SEO | `/syndicate` | `knowledge/4-channels/social/` |
| Email | Nuôi dưỡng sau khi mở tài khoản | `/email-sequence` | `knowledge/4-channels/email/` |
| Landing page | Chuyển đổi | `/copy-landing`, `/cro` | `knowledge/4-channels/landing/` |
| Video quảng cáo dọc | Ads Meta/TikTok, demo cho quản lý | `/video` (+ toolchain tham chiếu trong CMP-261203) | `knowledge/6-campaigns/<CMP>/video/` |
| Đo lường | KPI, báo cáo | `/analytics-report` | `knowledge/5-analytics/` |
| Thị trường & đối thủ | Ai rank keyword của DSC, đối thủ đăng gì, xu hướng | `/competitor-watch`, `/competitor-profile`, `/market-research` | `knowledge/2-market/` |

## 4. KPI
Định nghĩa đầy đủ: `knowledge/5-analytics/kpi-definitions.md`. Tóm tắt: **Lead = GA4 key event chính** (mở tài khoản). Chỉ số chính: Sessions, Lead, CVR, CPL SEO (chi phí SEO / lead SEO), CPA Ads.

## 5. Ràng buộc (áp dụng cho mọi kênh)
- **Giọng thương hiệu:** chuyên nghiệp, gần gũi, không hàn lâm. Rule văn: `knowledge/1-brand/anti-ai-rules.md` + blacklist `anti-ai-rules-blacklist.md`; tên sản phẩm / từ cấm: `knowledge/1-brand/glossary.md`.
- **Tài chính (YMYL):** không hứa lợi nhuận, không cam kết mức sinh lời, không nói "chắc chắn / không rủi ro". Nhận định mua/bán mã cụ thể phải có câu miễn trừ (instinct I113). Copy quảng cáo có số liệu sản phẩm phải khớp `brand-facts.json`; fact nào `needs_confirmation` thì không dùng trong ads/email.
- **Pháp lý quảng cáo chứng khoán và chính sách Google Ads về dịch vụ tài chính:** câu nào nghi vấn → đánh dấu `[CẦN PHÁP CHẾ DUYỆT]`, không tự quyết. Việc đang chờ lãnh đạo xác nhận: `knowledge/1-brand/confirm-with-leadership.md`.
- **Video / giọng đọc** (rule chung: `.agents/domains/video/learnings.md`): text gửi TTS viết **DSC → “Đi-ét-si”** (đọc nhanh như một từ; DSC One → “Đi-ét-si One”), chữ trên hình giữ “DSC”. Không dùng cụm “gỡ cả 3” hoặc chữ “gỡ” gắn với tiền/tài khoản (liên tưởng gỡ nợ). Giọng đã chọn cho chiến dịch mở tài khoản: Gemini TTS **Leda**; nhạc: Mixkit Happy Times (license cần pháp chế đối chiếu trước khi chạy trả phí).
- **Link ngoài:** chỉ tới nguồn trong `knowledge/1-brand/source-whitelist.md`.
- **Không UTM** trừ khi user yêu cầu (đã chọn tắt UTM cho syndication).
- **Không đăng / chạy / gửi thật.** Skill chỉ soạn bản nháp + đề xuất; user tự publish, tự bật campaign, tự gửi email.

## 6. Dữ liệu
- **SEO Dashboard MCP** (read-only): GSC, GA4, Google Ads, cost/CPL. Property: `sc-domain:dsc.com.vn`. Cách dùng + cache cho agent không có MCP: `.agents/skills/seo-dashboard/SKILL.md`.
- **Dashboard Excel tháng** (ngoài repo): `E:\project\dashboard\dashboard_SEO_Ads_v1.xlsx` — cùng định nghĩa KPI.
