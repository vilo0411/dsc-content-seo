---
name: gsc-sync
description: "Đồng bộ Google Search Console (ưu tiên SEO Dashboard MCP) → knowledge/3-seo/strategy/gsc-opportunities.md: keyword ngủ quên, CTR thấp, trang tụt. Dùng khi cần làm mới danh sách cơ hội SEO. Báo cáo KPI tháng thì dùng /analytics-report."
model: haiku
---

# Fetch GSC Data & Opportunity Report

## Nhiệm vụ
Sync data từ Google Search Console API, phân tích cơ hội, và xuất báo cáo ưu tiên nội dung.

## Options
- `--days=30`: Số ngày fetch data (mặc định: 30, tối đa nên dùng: 90)
- `--force`: Bỏ qua cache TTL (7 ngày), fetch ngay kể cả khi cache còn mới

## Điều kiện tiên quyết (1 trong 2 nguồn)
- **Nguồn A — SEO Dashboard MCP (ưu tiên, không cần credentials):** agent có MCP `SEO Dashboard`. Playbook: `.agents/skills/seo-dashboard/SKILL.md`.
- **Nguồn B — GSC API trực tiếp:** file credentials tại `.agents/config/gsc-credentials.json`. Nếu chưa có: làm theo `.agents/config/gsc-config.md`.
- Không có cả hai → kiểm tra `python scripts/dashboard_cache.py status`; cache còn thì nhảy thẳng Bước 2.

---

## Quy trình thực thi

### Bước 1: Fetch GSC Data

**Nguồn A (SEO Dashboard MCP):** gọi 2 lần `query_search_analytics` với `property_url: "{gsc_property}"`, `page_value: "{content_path}"`, `days: [days]`, `limit: 500`:
1. `dimensions: ["page"]` → ghi nguyên JSON vào `scratch/dashboard-pages.json` → `python scripts/dashboard_cache.py save pages --file scratch/dashboard-pages.json`
2. `dimensions: ["page", "query"]` → `scratch/dashboard-pq-all.json` → `python scripts/dashboard_cache.py save page-query --file scratch/dashboard-pq-all.json`
3. (Tùy chọn) `get_cannibalization` (`days: 90`, `limit: 100`) → `save cannibalization`

Script ghi `pages.csv` / `queries.csv` / `cache-meta.json` đúng schema của `sync_gsc.py` (CTR quy về tỉ lệ 0–1), nên Bước 2 chạy y hệt. Xóa file trong `scratch/` sau khi lưu.

**Nguồn B (GSC API):** chạy script sync:
```bash
python scripts/sync_gsc.py [--days=30] [--force]
```

Output nếu thành công:
- `knowledge/raw/gsc/queries.csv` — query-level data (page, query, clicks, impressions, ctr, position)
- `knowledge/raw/gsc/pages.csv` — page-level data
- `knowledge/raw/gsc/cache-meta.json` — metadata (timestamp, days range, site)

Nếu cache còn mới (< 7 ngày) và không có `--force`: báo `[SKIP]` và dùng cache hiện tại.

### Bước 2: Generate Opportunity Report
```bash
python scripts/process_gsc.py
```

Output: `knowledge/3-seo/strategy/gsc-opportunities.md`

### Bước 3: Đọc và tóm tắt report
Đọc `knowledge/3-seo/strategy/gsc-opportunities.md` và trình bày tóm tắt cho người dùng:

```
📊 GSC Opportunities Report — [ngày tạo]
Kỳ dữ liệu: [period]

🔴 CTR Gap (optimize title ngay):   [N] bài
   Top 1: [slug] — [impr] impr, [ctr] CTR, pos [pos]

🟡 Position Gap (cần internal links): [N] bài
   Top 1: [slug] — pos [pos], [clicks] clicks

💤 Keyword ngủ quên:                [N] queries
   Top 1: "[query]" ranking cho [slug] (pos [pos], [clicks] clicks)

🔗 Backfill candidates (traffic cao): [N] trang
   Top 1: [slug] — [clicks] clicks/kỳ
```

### Bước 4: Gợi ý hành động
Đề xuất top 3 action items cụ thể dựa trên report, ví dụ:
- `/optimize [slug-ctr-gap]` — rewrite title để tăng CTR
- `/optimize [slug-position-gap]` — strengthen E-E-A-T, thêm internal links
- `/link` sau khi draft mới → ưu tiên backfill candidates

---

## Lưu ý
- Data GSC có lag ~3 ngày — numbers trong report là của ~3 ngày trước
- Cache TTL 7 ngày: phù hợp với workflow optimize theo tuần
- File CSV trong `knowledge/raw/gsc/` là gitignored (chứa traffic data nhạy cảm)
- File `gsc-opportunities.md` có thể commit để team đọc chung

## Ghi activity log (bước cuối)
Sau khi lưu output (và sau mỗi lần user duyệt → `--action approve`): `python scripts/activity_log.py add --domain seo --skill gsc-sync --action sync --target gsc-opportunities --path knowledge/3-seo/strategy/gsc-opportunities.md`. Hiện ở tab **Hoạt động** của `knowledge/0-dashboard/index.html`.
