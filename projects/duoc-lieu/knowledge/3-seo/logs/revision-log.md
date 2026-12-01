# Revision Log - Lịch sử Chỉnh sửa Bài viết

File này ghi lại các chỉnh sửa thực tế mà người dùng thực hiện sau khi AI xuất ra draft.
Được dùng bởi **Content Feedback Loop** để học patterns và tránh lặp lại cũ.

> **Cách dùng:** Sau mỗi lần sửa bài, ghi note ngắn vào đây. AI sẽ tổng hợp qua /learn.

## Format ghi log

`
### [YYYY-MM-DD] - [slug bài viết]
- **Lỗi đã sửa:** [Mô tả lỗi AI mắc phải]
- **Pattern:** [Câu/cụm từ bị xóa hoặc thay thế]
- **Rule học được:** [Quy tắc cụ thể để tránh lặp lại]
- **Scope:** [Global / Chỉ cho topic này]
`

---

> Mục quý trước nằm ở `knowledge/3-seo/logs/revision-log/YYYY-Qn.md` (`python scripts/rotate_revision_log.py`). Tìm theo bài: `grep -rn "<slug>" knowledge/3-seo/logs/revision-log*`. Điểm QA: `qa-score-log.csv`.

