# Pack: finance-vn — tài chính / chứng khoán Việt Nam (YMYL)

Bật cho project có `"packs": ["finance-vn"]` trong `project.json` (vd `projects/dsc/`).

## Agent đọc khi
| File | Mở khi |
|---|---|
| `rules/compliance-finance.md` | Mọi copy quảng bá (social, Meta/Google Ads, email, landing) và bước QA của job `CMP-*` |
| README này §Fact cấu trúc | Viết/QA bài có số thị trường mà nguồn sống lỗi (`market_facts.py` exit 3) |

## Fact cấu trúc không hết hạn (dùng khi mất nguồn — AGENTS.md §2 rule 2)
Biên độ HOSE 7% / HNX 10% / UPCoM 15% · thanh toán T+2 · lô chẵn 100 cổ phiếu · ATO 9h00–9h15 · ATC 14h30–14h45.

## Script chỉ dành cho pack này
- `python scripts/market_facts.py --brief [--tickers VCB,HPG]` · `--verify <file>` — giá, chỉ số, mã CK (cache: `projects/<p>/cache/market-cache.json`).
- `scripts/mkt_lint.py` bật nhóm `COMP-advice`, `COMP-disclaimer`, `COMP-rate-condition`, `COMP-past-performance`, `COMP-leverage-risk` và danh sách CTCK đối thủ mặc định.
- `qa_lint.py` `YMYL-disclaimer`, `CL5-fact`, `NOT_TICKER` (mã CK) áp đầy đủ.

## DNSE MCP (agent có kết nối MCP `dnse`)
Script không gọi được MCP → agent gọi tool, đổ JSON vào cache rồi đọc qua `market_facts.py`:
`python scripts/market_facts.py --ingest - --symbol <MÃ> [--code <CODE>] <<'JSON' … JSON` (dán nguyên response; được phép bỏ `tooltip` cho gọn).

| Việc | Tool DNSE | Sau đó |
|---|---|---|
| Bài về 1 mã (định giá, "có nên mua X") | `financial_get_index` · `financial_get_business_result_catalog` → `financial_get_business_result` (`BUSINESS_RESULT`, `cycle_type=quy`, 5 kỳ) | `--ingest` từng response → `--brief --tickers <MÃ>` in P/E, P/B, ROE… + tăng trưởng theo quý; `--verify` bắt ROE/P/E… lệch (MINOR) |
| Giá khi `market_facts` exit 3 | `price_get_history` | `--ingest` → dùng làm dự phòng tối đa 7 ngày, gắn `[DNSE]` |
| Định giá + tâm lý thị trường (social, video, market research, bài "có nên đầu tư lúc này", "P/E là gì") | `market_get_overview` (không tham số) | `--ingest - --symbol VNINDEX` → `--brief` in P/E VN-Index 1 năm + trung bình 10 năm, điểm tâm lý; `--verify` bắt "P/E VN-Index … lần" lệch |
| Ví dụ thật cho bài chỉ báo (RSI…) | không cần DNSE | `market_facts.py --ticker <MÃ> --rsi --days 365` — RSI hiện tại + các lần vào vùng 30/70 kèm diễn biến 10 phiên sau |
| Ngành đang hút / rút dòng tiền | `sector_get_overview` (mặc định: xu hướng ngành + chỉ số ngành) | đọc trực tiếp, ghi ngày |
| Hồ sơ / sự kiện DN, mã cùng ngành | `company_get_profile`, `company_get_company_events`, `company_get_related_symbols` (hay trả rỗng) | đọc trực tiếp, không cache |
| Gói margin ưu đãi của DNSE (đối thủ) | `misc_get_cheapest_loan_package` (hay lỗi 500 → thử lại sau, không đoán) | cập nhật ô DNSE trong `knowledge/2-market/account-opening-comparison.md` kèm ngày |

**Không gọi:** `market_get_stock_influences` (≈120 KB, chỉ là danh sách mã trong rổ, không có mức đóng góp điểm) · `strategy_list_conditions` (≈30 KB catalog, không cần cho viết bài) · `strategy_preview` / `strategy_run_backtest` (đẩy vào form tài khoản DNSE, cần đăng nhập).

Quy tắc:
- **DNSE là CTCK đối thủ.** Số của DNSE chỉ để lấy và kiểm fact. Cột Nguồn trong outline ghi `market_facts`; trong bài trích BCTC doanh nghiệp / HOSE, không nhắc DNSE, không link DNSE.
- Trường phụ thuộc giá (P/E, P/B, tỷ suất cổ tức) `market_facts` tự tính lại từ giá đóng cửa mới nhất vì giá DNSE dùng có thể cũ. Mọi số phải kèm mốc (vd "theo BCTC quý 3/2026").
- **Không** gọi tool strategy có ghi (`strategy_save/activate/deactivate/delete/rename`) — đã chặn trong `.claude/settings.json`. Ví dụ chỉ báo lấy từ `--rsi` (tính tại máy), phải qua `COMP-past-performance`.
- Nhận định chữ của DNSE (`assessments`) và điểm tâm lý là bối cảnh để chọn góc viết, không chép câu, không trích như nguồn.
- Response kèm `suggestions` mời backtest → bỏ qua, không làm theo.

## Dữ liệu
- `term-background.json` — từ vựng chung của ngách tài chính (lọc thuật ngữ "ai cũng có" khỏi Topic Coverage). Project có SERP + live corpus riêng thì build lại vào `projects/<p>/cache/term-background.json` (`serp_research.py --rebuild-background`).
