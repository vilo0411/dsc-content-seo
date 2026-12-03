# Tra cứu bằng script, không đọc file lớn

> Tách từ AGENTS.md §5. Mọi script có `--help`; chi tiết cờ: `scripts/README.md`. Claude Code có hook chặn đọc nguyên file lớn.

| Việc | KHÔNG làm | Làm |
|---|---|---|
| Project nào đang active / danh sách / tạo mới | đoán từ tên thư mục | `python scripts/project.py current` · `list` · `new <slug> …` · `check` |
| Tổng quan mọi project (chờ duyệt, hoạt động) | mở từng dashboard | `python scripts/build_portfolio.py` → `portfolio/index.html` |
| Trạng thái bài / tổng quan cluster | đọc registry `pages.csv` (400 KB) | `python scripts/topic_status.py <slug> [--set "…"]` · `--summary` · `--find "<từ>"` |
| Chiến lược cụm: core/outer, thực thể, `bridge_to`, thuộc tính còn thiếu | đọc `taxonomy.json` (116 KB) | `python scripts/registry.py cluster [<mã>]` · `suggest-core` (sửa: `taxonomy.json` → `topics`; định vị: `profile.md` §0) |
| Thêm bài mới vào index | mở file rồi Edit | `topic_status.py <slug> --add --keyword … --cluster …` · `find_links.py --add-anchor <slug> --anchor … --cluster …` |
| Tìm internal link | đọc registry `pages.csv` | `python scripts/find_links.py "<keyword>" --exclude <slug>` |
| Bài cũ nên link tới bài mới | đọc các file Final | `python scripts/find_links.py --backfill <slug>` |
| Persona | đọc `personas.md` (14 KB) | `python scripts/persona.py P2 [--part bridge\|tone]` · `--matrix` |
| QA draft (A+B+dữ liệu) | chạy 3 script, đọc 3 báo cáo | `python scripts/qa_gate.py <draft>` · vòng 2: `--changed` |
| Lint riêng / tự sửa lỗi cơ học | grep bằng mắt | `python scripts/qa_lint.py <file> [--outline …] [--fix]` · outline: `outline_lint.py` |
| Title có bị Google cắt không | đếm ký tự | `python3 scripts/serp_pixel.py "<title>"` (≤ 680 px) · cả project: `--scan` |
| Tốc độ trang / Core Web Vitals | mở PageSpeed bằng tay | `python3 scripts/pagespeed.py [--url …] [--local]` — chỉ project có khối `site` (sở hữu code); CMS như dsc tự bỏ qua |
| AI slop (nhịp câu, bằng chứng) | đọc lại rồi đoán | `python scripts/slop_check.py <file> [-v]` |
| Số liệu thị trường để viết / kiểm | tự nhớ giá, chỉ số | `python scripts/market_facts.py --brief [--tickers VCB,HPG]` · `--verify <file>` |
| Chỉ số tài chính 1 mã (P/E, ROE, KQKD quý) · P/E VN-Index | WebSearch / CafeF | DNSE MCP → `market_facts.py --ingest - --symbol <MÃ>\|VNINDEX` → `--brief --tickers <MÃ>` (bảng tool: `.agents/packs/finance-vn/README.md` §DNSE) |
| Ví dụ RSI thật cho bài chỉ báo | tự bịa ví dụ | `python scripts/market_facts.py --ticker <MÃ> --rsi --days 365` |
| Fact của brand lệch ở bài nào | grep tay | `python scripts/fact_consistency.py [--due] [--changed <id>]` |
| Tin tức quanh keyword | WebSearch | `python scripts/news_feed.py --topic "<kw>" --days 14` |
| SERP + đối thủ + thuật ngữ cần phủ | browser / WebSearch | `python .agents/skills/web-serp/scripts/serp_research.py "<kw>" --extract 5` (cache, block `Topic Coverage`) |
| Thuộc tính (EAV) đối thủ có, root / rare | đọc bài đối thủ | `serp_research.py "<kw>" --eav` (full text trong cache, 0 phí) → khối `EAV:` của outline |
| Lỗi cũ của bài | đọc `revision-log.md` (95 KB) | `grep -rn "<slug>" knowledge/3-seo/logs/revision-log*` |
| Ghi revision-log | mở rồi Edit | `python scripts/revision_log.py add …` · `/learn`: `brief` → cuối `mark-learn` |
| User đã sửa gì so với bản AI | đọc 2 bản | `python scripts/article_snapshot.py <slug> --diff` |
| Bài đã duyệt → site tự code · site sửa gì → workspace | sửa JSON tay / copy file | `python scripts/site_sync.py status` · `push <id>` · `pull <id>` · `diff <id>` · `registry` |
| Nội dung / link đang live | mở file Final / CSV cũ | `python scripts/sync_live.py --only <slug>` · `--show <slug>` |
| Số GSC/GA4/Ads | đoán / mở dashboard | SEO Dashboard MCP (property = `gsc_property` trong `project.json`) → lưu `dashboard_cache.py save …`; không có MCP: `dashboard_cache.py report <slug>` |
| Keyword đã có URL của brand rank chưa (trước khi viết) | tạo outline luôn | MCP `query_search_analytics` (`dimensions: ["page"]`, `query_value: "<kw>"`, `days: 90`) — Bước 0.5 `/outlining` |
| 1 bài: cluster, role, hub, anchor, slug live | mở `pages.csv` | `python scripts/registry.py show <slug>` |
| Registry lệch (slug live chưa khớp, trùng key, thiếu cluster) | tự dò | `python scripts/registry.py refresh` → `check` |
| Đối thủ tuần này / nhịp đăng | WebSearch, mở site đối thủ | `python scripts/competitor_watch.py run` → `report` |
| Ai rank top keyword của brand · keyword đối thủ thắng brand | đoán | `competitor_watch.py discover [--keyword …]` · `gap <domain>` (cache SERP, 0 phí) |
| Ai đã làm gì, kênh nào, khi nào | hỏi lại / dò file | `python scripts/activity_log.py tail [--domain …] [--days 7]` · `stats [--month]` · tab Hoạt động |
| Việc tuần này | tự nhớ | `python scripts/weekly_review.py` · bảng `knowledge/0-dashboard/index.html` |

---
| Đầu session: project, output, rule riêng, việc dở, handoff | chạy 4 lệnh / mở project.json | `python scripts/session_brief.py` |
| Lưu / đọc việc đang dở (trước khi hết context, sau gate) | nhớ trong chat | `python scripts/handoff.py save --task … --slug … --gate … --next …` · `show` · `save --auto` |
| Rule nào áp cho project (project > pack > engine) | mở đoán từng file | `python scripts/rules.py <topic>` · `--list` · `--check` |
| Bài mẫu chuẩn của project, so khung draft | đọc nguyên bài mẫu | `python scripts/golden_compare.py --brief` · `<draft>` · `--pick` · `--add <Final> --why …` |
| Token tiêu theo skill / agent / project | đoán | `python scripts/token_usage.py scan` → `stats [--by skill\|agent\|model] [--all]` |
| Cần chạm project khác (user yêu cầu rõ) | đọc thẳng `projects/<khác>/` | `python scripts/project.py allow <slug>` (60 phút) · hoặc `use <slug>` |
| Model theo việc (tier) | dùng 1 model cho mọi việc | `.agents/model-tiers.json` → `python scripts/link_agent_dirs.py` (Claude Code) · agent khác: `python scripts/model_hint.py <skill>` |
| Whiteboard lo-fi video/ảnh (bước 1 duyệt creative) | dựng luôn video rồi mới cho xem | `python3 scripts/video_whiteboard.py <storyboard.json>` |
