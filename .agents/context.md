# Marketing Context — hướng dẫn chung

Bối cảnh marketing **thật** nằm trong project đang active: `projects/<p>/context.md` (`<p>` = `python scripts/project.py current`).
File này chỉ nói agent đọc gì, theo thứ tự:

1. `projects/<p>/project.json` — tên, `brand`, `author`, host, `gsc_property`, `content_path`, `primary_cta_path`, `packs`.
2. `projects/<p>/context.md` — doanh nghiệp, sản phẩm, khách hàng mục tiêu, kênh, KPI, brand kit.
3. Pack ngành trong `packs` → `.agents/packs/<pack>/README.md`.
4. Persona: `python scripts/persona.py P1 [--part bridge|tone]` (đọc `knowledge/1-brand/personas.md` của project).

Không có `projects/<p>/context.md` → project mới tạo chưa `/setup`: hỏi user hoặc chạy `/setup`, không mượn context của project khác.
