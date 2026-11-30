---
name: drafting
description: "Phase 3: biến outline ĐÃ DUYỆT (Outline-Approved) thành Draft + internal link + ảnh + qa_gate. Dùng khi user gõ /drafting <slug> hoặc 'viết bài từ outline'. Chưa có outline → /outlining; cả pipeline → /write."
model: opus
---

# Drafting

Dùng sau khi Outline đã được `/approve`. Chỉ thực hiện Phase 3 (Drafting + QA).
`[slug]` là tên file outline, ví dụ: `lai-suat-tiet-kiem-acb`.

## Quy trình thực thi

### 🔄 Bước 0: Context Load (BẮT BUỘC)
Chỉ đọc file **chưa có trong session** (chạy tiếp ngay sau `/outlining` thì bộ context và outline đã có — không đọc lại):
1. Bộ context bắt buộc ở `AGENTS.md` §3 + rule định dạng của project: `python scripts/rules.py formatting` (đọc các file nó trả về, file trên thắng).
2. `knowledge/3-seo/content/1-outlines/[slug].md` — Outline đã approve.
3. `knowledge/1-brand/service-operations.md` + `knowledge/1-brand/writers/[Writer_Profile].md` (theo field `Writer_Profile` của outline; không có → `educational`).

> **Kiểm tra trạng thái:** `python scripts/topic_status.py [slug]` — nếu Outline không tồn tại hoặc trạng thái chưa phải `Outline-Approved`: DỪNG LẠI và yêu cầu người dùng chạy `/outlining [keyword]` trước.

### Bước 1: Drafting
- Theo `.agents/skills/drafting/references/playbook.md` Step 1: giao đủ 5 lời hứa của outline (Thesis, Information_Gain, Entities, PAA, bảng dữ liệu có link nguồn) + câu đầu mỗi H2 trả lời ngay.
- Sapo dùng nguyên văn bản đã duyệt trong outline; bước how-to viết chung cho mọi CTCK (chi tiết riêng DSC ở H2 DSC/CTA).
- Ảnh vẽ ngay ở bước này theo `.agents/skills/image/references/image-design-system.md` (bìa 1000×600, trong bài 800×500), ảnh chụp app lấy từ site rồi ghép khung — xem `drafting/references/playbook.md` Step 1 mục 5. **Outline có `Visual_Plan` đã duyệt → vẽ đúng danh sách đó** (id, H2, component, chữ, số, alt, nguồn, tên file); muốn thêm/bớt/đổi ảnh thì ghi lý do trong phần trình Gate 2, không tự đổi.
- `Tool_Plan` đã duyệt: `python scripts/tool_embed.py <slug>` dựng đoạn HTML tự chạy cho từng tool (`4-cms/tools/<slug>-<id>.html`: style inline + 1 script nhỏ, kết quả ví dụ đã tính sẵn nên CMS bỏ `<script>` vẫn hiện đúng ví dụ). Trong draft, tại H2 của tool: 1 dòng `<!-- TOOL: <id> — <name> -->` (md_to_cms_html tự thay bằng đoạn HTML) + phương án `fallback` (bảng / ví dụ tính dùng số `default`) dạng chữ để Google/AI đọc được. Không viết tay HTML/JS của tool.
- Lưu bản nháp tại: `knowledge/3-seo/content/2-drafts/Draft-[slug].md`. YAML đầu file giữ `Created:` (ngày tạo draft) + `Updated:` (YYYY-MM-DD).

### Bước 2: Internal Linking
- Quy tắc đặt link: `.agents/skills/link/references/link-rules.md` (2 KB — không cần mở cả SKILL 13 KB).
- Lấy ứng viên: `python scripts/find_links.py "[keyword]" --top 8 --exclude [slug]` — chỉ dùng URL có Sitemap ✓.
- Link bọc cụm từ có sẵn trong câu mang nội dung; cấm câu “… có trong bài [x]” (`LINK-pointer`, MAJOR).
- Chèn 3–5 internal link + ít nhất 1 link mở tài khoản `{host}{cta_path}` (Product Bridge hoặc CTA cuối bài). `qa_lint.py` bắt lỗi đặt link (`LINK-*`).
- Banner CTA: lúc này mới mở `.agents/skills/cro/references/playbook.md` (không nạp trước), làm xong rồi mới lint.

### Bước 3: QA 3 tầng (Lint → Slop → Fact → Quality Guardian — BẮT BUỘC)
- **Tầng A + B + dữ liệu — 1 lệnh** (in 1 dòng/tầng + chỉ lỗi CRITICAL/MAJOR, dừng ở tầng FAIL đầu tiên):
  ```bash
  python scripts/qa_gate.py knowledge/3-seo/content/2-drafts/Draft-[slug].md --cta --fix
  ```
  Outline tự tìm theo slug. FAIL → sửa đúng dòng được báo rồi chạy lại đúng lệnh này (tầng trước chạy lại miễn phí, không đọc lại báo cáo dài). `SLOP-*`: cách sửa ở `anti-ai-rules.md` §8.7 — sửa đúng chỗ, không viết lại cả bài. `FACT-index-wrong` / `FACT-ticker` sửa bắt buộc; nguồn dữ liệu chết thì gate tự bỏ qua. Cần xem đủ chi tiết 1 tầng → chạy script riêng (`qa_lint.py` / `slop_check.py -v`).
- **Tầng C** — gate PASS → agent `.agents/skills/qa-qc/references/quality-guardian.md`, **chạy bằng subagent mới (không phải agent đã viết bài); agent không có subagent thì làm ở lượt riêng, chỉ đọc bài + Content Strategy Header. Agent viết tự rà ngữ nghĩa không thay được tầng C** (đợt optimize 19/11/2026: 4/4 bài qua gate A+B vẫn FAIL QG — ví dụ tính sai, hứa mức lỗ tối đa, banner nêu tên mã). (checklist ngữ nghĩa + truy từng mục Information_Gain), dùng luôn output gate ở trên, không chạy lại lint. Vòng 1 QG đọc cả bài; QG PASS hoặc trả lỗi → `python scripts/qa_gate.py <draft> --mark-qg`. **Vòng 2 QG chỉ đọc `python scripts/qa_gate.py <draft> --changed`** (các đoạn đã sửa + heading chứa nó), không đọc lại cả bài.
- Kết quả PASS → tiếp tục. FAIL → sửa và QA lại **tối đa 2 vòng**; sau vòng 2 vẫn FAIL → dừng, trình bày kèm `⚠️ Remaining issues`.

### 🚧 APPROVAL GATE:
> `python scripts/article_snapshot.py [slug] --stage gate2` rồi trình bày **tóm tắt ≤ 25 dòng + đường dẫn file** (dòng gate: score · coverage · trust · slop; từng mục Information_Gain kèm câu trích; ảnh thực tế còn thiếu; Remaining issues). Không dán bài vào chat.
> **DỪNG LẠI. Chờ người dùng đọc và gõ `/approve`.**
> Khi approve: trình tự finalize ở `.agents/skills/approve/SKILL.md`.
