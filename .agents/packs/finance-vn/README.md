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

## Dữ liệu
- `term-background.json` — từ vựng chung của ngách tài chính (lọc thuật ngữ "ai cũng có" khỏi Topic Coverage). Project có SERP + live corpus riêng thì build lại vào `projects/<p>/cache/term-background.json` (`serp_research.py --rebuild-background`).
