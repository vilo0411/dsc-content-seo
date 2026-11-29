---
name: setup
description: "Tạo project mới (brand / khách hàng) và dựng Knowledge Base lần đầu (profile, ICP, persona, glossary, rules, brand kit, đối thủ) qua Research Agent. Dùng khi khởi tạo project hoặc user yêu cầu xây lại knowledge/1-brand."
---

# Setup project + Knowledge Base

`/setup [new | company | audience | rules | brand-kit | competitors | all]` — chạy khi khởi tạo project, hoặc khi user yêu cầu dựng lại. Vai trò thực hiện: `.agents/skills/setup/references/research-agent.md`.

## Bước 0: project
- Chưa có project cho brand này → hỏi user: slug, tên đầy đủ, tên ngắn (brand), domain, ngành, thư mục URL bài SEO (`/blog/`, `/kien-thuc/`…), URL chuyển đổi chính. Rồi:
  `python scripts/project.py new <slug> --name "…" --brand "…" --domain … --industry … [--packs finance-vn] --content-path /…/ --cta-path /…`
  → `python scripts/project.py use <slug>` → `python scripts/project.py check <slug>`.
- Ngành có pack trong `.agents/packs/` (`.agents/packs/README.md`) → bật pack đó. Không có → không bật; rule chung của engine vẫn áp.
- Đã có project → `python scripts/project.py current` phải đúng slug trước khi ghi bất cứ file nào.

## Bước 1: dựng nội dung (ghi vào project active)
| Tham số | Việc | Ghi vào |
|---|---|---|
| `company` | Hồ sơ công ty, sản phẩm, USP, tone | `knowledge/1-brand/profile.md` · fact có số → `knowledge/1-brand/brand-facts.json` · `projects/<p>/context.md` |
| `audience` | ICP + persona P1–P4 | `knowledge/1-brand/icp.md` · `knowledge/1-brand/personas.md` |
| `rules` | Rule văn + glossary: sửa ví dụ trong file template cho đúng ngành, thêm từ cấm của ngành | `knowledge/1-brand/anti-ai-rules.md` · `knowledge/1-brand/anti-ai-rules-blacklist.md` · `knowledge/1-brand/glossary.md` · `projects/<p>/rules/cta-conversion.md` |
| `brand-kit` | Màu, font, logo (từ guideline user gửi; không tự chọn) | `knowledge/1-brand/brand.json` · `knowledge/1-brand/DESIGN.md` · `knowledge/1-brand/image-style/` |
| `competitors` | 3–5 đối thủ SEO (`competitor_watch.py discover --add N` khi đã có SERP cache) | `knowledge/2-market/competitors/competitors.json` |
| `all` | Tất cả, theo thứ tự trên | |

Mẫu cấu trúc tham khảo: project `dsc` (`projects/dsc/knowledge/1-brand/`) — chỉ lấy **khung**, không chép fact / sản phẩm / màu của brand khác.

Ghi `Status: Assumed ⚠️` cho thông tin chưa được user xác nhận; câu hỏi cần lãnh đạo chốt → `knowledge/1-brand/confirm-with-leadership.md`. Không ghi đè file đã có `Status: Verified` khi chưa hỏi user.
Bước cuối: `python scripts/activity_log.py add --domain system --skill setup --action create --target <slug> --path projects/<slug>/project.json`.
