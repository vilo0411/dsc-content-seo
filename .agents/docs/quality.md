# Thế nào là output tốt

> Tách từ AGENTS.md §3. Đọc khi viết / QA / trình bày bài ở gate.

Bài tốt = bài **rank được và được AI trích**. Sạch từ cấm / đúng format chỉ là điều kiện cần. Mỗi bài phải đạt 5 điều, đều có check máy:

| Tiêu chí | Outline (`outline_lint`) | Draft (`qa_lint`) |
|---|---|---|
| Đúng intent, đúng khung SERP | `FMT-*`, `SERP-paa-fake` | `PAA-missing`, `FAQ-*` |
| Phủ entity / chủ đề con đối thủ đều có | `ENT-outline` | `ENT-missing`, `ENT-acronym` |
| Có giá trị mới so với top 5 | `IG-shape`, `IG-not-new` | `IG-missing`, `DUP-h2`, `DUP-faq` |
| Tin được (E-E-A-T, YMYL) | `DATA-source` | `SRC-*`, `YMYL-disclaimer`, `EEAT-firsthand`, `CL5-fact` |
| AI đọc và trích được | Sapo trả lời thẳng | `GEO-h2-answer`, `GEO-*`, `FAQ-long-answer` |

Điểm `coverage` / `trust` thấp mà điểm hình thức cao = bài chưa có lý do để rank → báo user, không trình bày như bài đạt. Copy ngắn (ads, email, landing): đúng persona, số khớp brand-facts `verified`, không hứa lợi nhuận.

---
