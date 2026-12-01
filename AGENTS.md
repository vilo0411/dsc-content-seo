# Digital Marketing Agent Workspace (SEO là lõi, đa project)

Workspace marketing cho **nhiều project / brand / ngành**. Engine (skill, rule, script) dùng chung; dữ liệu, brand, memory nằm riêng trong `projects/<slug>/`. Chỉ dẫn chung cho **mọi coding agent** (Claude Code, Antigravity, Codex, Cursor, Gemini CLI…); `CLAUDE.md` / `GEMINI.md` chỉ import file này. Output cho user bằng tiếng Việt; code comment bằng tiếng Anh.

- Skill = `.agents/skills/<tên>/SKILL.md` (+ `references/`, `scripts/`). Lệnh `/x` = mở `.agents/skills/<x>/SKILL.md` và làm theo. Claude Code thấy skill qua link `.claude/skills` (`python scripts/link_agent_dirs.py` sau khi clone).
- Tài liệu đọc khi cần: `.agents/docs/lookup.md` (script thay cho đọc file lớn) · `quality.md` (thế nào là output tốt) · `structure.md` (cấu trúc thư mục) · `cadence.md` (nhịp tuần / tháng).
- Marketing Studio local: `python3 scripts/marketing_studio.py --port 4310` → `http://127.0.0.1:4310`. Hướng dẫn: `studio/README.md`. Chọn project trong UI chỉ đổi phạm vi worker bằng `MKT_PROJECT`, không thay project active của terminal; giữ nguyên gate và quy tắc không publish. Bản HTML chỉ xem xuất tại `projects/<p>/knowledge/0-dashboard/studio-html/index.html`; Studio giữ gate, CRUD dùng thùng rác. Báo cáo MCP cho kế hoạch nhập bằng `scripts/studio_reports.py`, không trộn property.

## 0. Đầu session
1. `python scripts/session_brief.py` — project active, cấu hình chính, output profile, rule riêng, việc đang dở, handoff (Claude Code tự chèn qua hook). Lỗi "Chưa chọn project" → hỏi user rồi `python scripts/project.py use <slug>`. User nhắc brand khác project active → hỏi lại trước khi làm.
2. Mọi giá trị riêng brand lấy từ `projects/<p>/project.json`, **không** lấy từ ví dụ trong skill. Placeholder: `{gsc_property}` · `{host}` · `{domain}` (= `own_domains[0]`) · `{content_path}` · `{cta_path}` (= `primary_cta_path`) · `{brand}` · `{author}`. Ví dụ DSC / chứng khoán trong skill là của project mẫu `dsc`.
3. `knowledge/...` trong skill / rule = `projects/<p>/knowledge/...`. Pack ngành bật trong `packs` → đọc `.agents/packs/<pack>/README.md` 1 lần.
4. **Rule theo project:** `python scripts/rules.py <topic>` (formatting · cta · compliance · anti-ai · naming · workflow · site) trả file cần đọc theo thứ tự **project > pack > engine**; file trên thắng khi mâu thuẫn, `mode: override` thì không đọc tầng dưới. Không mở đường dẫn rule cứng khi `rules.py` cho kết quả khác.
5. **Không trộn project:** không đọc / sửa / link dữ liệu `projects/<khác>/` hay repo site của project khác trừ khi user yêu cầu rõ → khi đó `python scripts/project.py allow <slug>` (Claude Code có hook chặn). 1 lệnh cho project khác: `MKT_PROJECT=<slug> python scripts/…`.
6. Project mới: `python scripts/project.py new <slug> --name … --domain … [--packs …] [--publish cms-html|json-content]` → `use` → `/setup`. Site tự code: khối `site` trong `project.json`, `site_sync.py` đồng bộ 2 chiều.
7. macOS / Linux dùng `python3` nếu máy không có `python`.

## 1. Chọn skill theo việc
User không gõ lệnh → chọn theo bảng, mở đúng 1 `SKILL.md`. Không mở skill khác "cho chắc".

| User muốn | Skill (không nhầm với) |
|---|---|
| Bài SEO mới | `/write` cả pipeline · `/outlining` · `/drafting` · duyệt: `/approve` · QA độc lập: `/qa-qc` (sau `qa_gate` PASS) |
| Sửa bài | 1 đoạn theo ý user: `/revise` · cả bài cũ theo dữ liệu: `/optimize` · CTA/banner trong bài: `/cro` · internal link: `/link` |
| Kế hoạch / dữ liệu SEO | bài nên viết: `/keyword-plan` (cluster map: `/cluster`) · cơ hội GSC: `/gsc-sync` · việc sau publish: `/weekly` · số lẻ GSC/GA4: gọi MCP thẳng (`/seo-dashboard`) · SERP 1 keyword: `web-serp` (không browser / WebSearch) |
| Báo cáo | KPI tháng/tuần, Lead, CPL: `/analytics-report` · chiến dịch: `/campaign-report` · trạng thái mọi việc: `/mkt-status` |
| Ads | Google: `/ads-audit` · `/ads-copy` (RSA) · Meta: `/ads-brief` → `/meta-ads-copy` · `/ads-review` · `/ads-learn` |
| Social / kênh khác | post: `/social-post` · lịch tháng: `/social-plan` · phân phối bài SEO: `/syndicate` · email: `/email-sequence` · video: `/video` |
| Chiến dịch / landing / hình | brief đa kênh: `/campaign-brief` · landing 1 trang (copy + HTML): `/landing` · chỉ copy trang có sẵn: `/copy-landing` · ảnh ads/post: `/creative` · ảnh bài SEO: `/image` |
| Thị trường / đối thủ | tuần này: `/competitor-watch` · sâu 1 đối thủ: `/competitor-profile` · xu hướng: `/market-research` |
| Học từ feedback | `/learn` · project mới: `/setup` |

## 2. Quy tắc bắt buộc
1. **Pipeline SEO:** Research → Outline → `/approve` → Draft → QA → `/approve` → Finalize. Không draft khi outline chưa `Outline-Approved` (`topic_status.py <slug>`); sau mỗi gate `topic_status.py <slug> --set …`.
2. **Không bịa số.** Số liệu từ SERP cache, knowledge base hoặc script của pack; fact brand từ `knowledge/1-brand/brand-facts.json`. Nguồn lỗi (exit 3) → fact cấu trúc của pack; vẫn thiếu → dừng, hỏi user.
3. **QA mọi file `knowledge/3-seo/content/`** trước khi trình: `python scripts/qa_gate.py <file>` (A lint + coverage/trust → B slop < 80 = FAIL → dữ liệu → G golden, advisory). `/qa-qc` chỉ khi A+B PASS. Draft FAIL không trình duyệt. **Tối đa 2 vòng** sửa → QA; vẫn FAIL → dừng, trình kèm `⚠️ Remaining issues`.
4. **User yêu cầu sửa trong chat** → `python scripts/revision_log.py add <slug> --fix … --pattern … --rule … --scope …` trước khi sửa.
5. **Trình ở gate:** ≤ 25 dòng + đường dẫn file, không dán cả file. Trước khi trình: `python scripts/build_content_index.py --html` (mục **Chờ duyệt** của `knowledge/0-dashboard/index.html` + xuất lại HTML Reader `studio-html/` để duyệt ở máy không có Studio; nhận xét từ bản HTML nhập bằng `python scripts/studio_annotations.py import <file>`).
6. **Phạm vi:** đang làm 1 bài thì chỉ sửa bài đó. File slug thường không dấu; file tạm ở `scratch/`. Outline / Proposal / Draft / Optimize có YAML `Created` + `Updated`.
7. **Dấu vết:** skill tạo output bằng tay → bước cuối `python scripts/activity_log.py add --domain … --skill … --action … --target … --path …`.
8. **Không publish / gửi / chạy thật** (CMS, email, Ads, social) — chỉ nháp + đề xuất. Repo site: chỉ bài 3-finalized qua `site_sync.py push`; không commit / push / deploy repo site, không sửa code hay `site.readonly`. Meta: chỉ khi user yêu cầu rõ, luôn `PAUSED`, không đổi ngân sách.
9. Bài đứng tên `author`; link ngoài chỉ tới `knowledge/1-brand/source-whitelist.md`. Thiết kế chỉ dùng màu / font của `knowledge/1-brand/DESIGN.md` (`brand.json`); project chưa có brand kit → hỏi user, không mượn project khác.
10. Bài tốt = rank được + được AI trích (`.agents/docs/quality.md`). Điểm `coverage` / `trust` thấp mà hình thức cao → báo user, không trình như bài đạt.

## 3. Context — load 1 lần / session
**Nội dung SEO** (`/write`, `/outlining`, `/drafting`, `/revise`, `/optimize`, `/cro`, sửa `knowledge/3-seo/content/`): `knowledge/1-brand/profile.md` · `anti-ai-rules.md` (sửa `SLOP-*`: §8.7) · `glossary.md` · `.agents/memory/instincts-core.md` + `projects/<p>/memory/instincts.md` (+ `instincts-by-scope/<topic>.md` khi bài thuộc topic đó; rule cũ: `optimize_instincts.py --show <ID>`) · `rules.py formatting` khi drafting · `golden_compare.py --brief` khi outline (nếu project có golden) · file riêng theo block Context của skill.
**Skill ngoài SEO:** `projects/<p>/context.md` + skill tự liệt kê. Social / Meta Ads / Campaign / Landing / Creative: thêm `.agents/core/README.md` + `rules.py compliance` + README domain (`.agents/domains/<social|ads|campaign>/`).
Đã đọc trong session thì **không đọc lại** (kể cả ở QA, rewrite, approve). Không chắc → đọc lại 1 lần, đừng đoán rule.

## 4. Tiết kiệm token
- Script / MCP trước, đọc 1 đoạn (`grep -n`, offset/limit) sau, cả file sau cùng; file > 20 KB không đọc nguyên. Bảng script: `.agents/docs/lookup.md`.
- Gọi song song lệnh độc lập. Đã Edit thì không Read lại — dùng lint / qa_gate. Sửa máy được (`qa_lint --fix`) để script sửa. Lệnh lỗi: sửa nguyên nhân, không chạy lại y nguyên. Không WebSearch / browser cho việc đã có script / MCP; MCP dùng `meta.totals`.
- **1 bài / 1 session.** Sau mỗi gate hoặc khi context dài: `python scripts/handoff.py save --task … --slug … --gate … --next …` rồi gợi ý user `/clear`. Sau tóm tắt / compaction / session mới: `python scripts/handoff.py show` trước khi làm tiếp.
- **Model theo tier** (`.agents/model-tiers.json`): light = chạy script / tra số · standard = copy ngắn, sửa đoạn, review · heavy = viết / làm lại cả bài, chiến lược. Claude Code tự đổi: `model:` trong SKILL.md + `.claude/agents/<vai>.md` (sinh bởi `link_agent_dirs.py`). Agent khác (Gemini CLI, Codex, Antigravity…) không tự đổi được → khi mở skill chạy `python scripts/model_hint.py <skill>`, model hiện tại lệch tier thì nhắc user đổi tay (1 dòng) trước khi làm; nhận sai agent → `MKT_AGENT=<tên>`. Gói Max: để session mặc định `sonnet`, skill heavy tự lên `opus`.
- Đo: `python scripts/token_usage.py scan && python scripts/token_usage.py stats --by skill`.

## 5. Vai trò (subagent)
Agent có subagent → giao vai cho subagent (brief đủ đường dẫn + tiêu chí); không có → tự làm theo file. Chỉ agent chính viết nội dung cuối. Claude Code: `subagent_type` = tên vai.
SEO Collector `outlining/references/seo-collector.md` · Brand Guardian + Quality Guardian `qa-qc/references/` · Research Agent `setup/references/research-agent.md` · Visual Architect `image/references/visual-architect.md` (đều dưới `.agents/skills/`).
