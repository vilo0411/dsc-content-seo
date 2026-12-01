---
name: web-serp
description: "SERP Google VN qua DataForSEO + trích nội dung đối thủ + Topic Coverage, có cache (serp_research.py). Dùng cho mọi nghiên cứu SERP/đối thủ/PAA thay vì browser hay WebSearch."
model: haiku
---

# Skill: Web SERP (Fast Research Layer)

Skill này thay thế toàn bộ browser-based browsing trong các bước SERP research và competitor extraction.

- **SERP Discovery:** DataForSEO `serp/google/organic/live/advanced` — Google thật, `location_code=2704` (Vietnam), `language_code=vi`. Trả về organic + People Also Ask + Featured Snippet + Related Searches trong **1 call**.
- **Content Extraction:** 2 tầng ngay trong script, song song (ThreadPool 5):
  1. **Local** — `urllib` + Scrapling parser + markdownify (~1s/trang, không API, không rate-limit). Chọn container nhiều chữ nhất trong `article`/`main`/`.post-content`…, bỏ nav/header/footer/aside, xuất markdown ATX.
  2. **Jina AI Reader** (`r.jina.ai`, miễn phí, ~8s/trang) — chỉ khi local trả về < 300 từ (trang render bằng JS như vcbs.com.vn, hdbank.com.vn).
  Cần `pip install scrapling markdownify` (**parser only** — không cài `scrapling[fetchers]`, xem Lưu ý AV bên dưới). Thiếu package → script tự bỏ qua tầng local, dùng Jina như cũ. Cache ghi `source: local|jina` cho từng competitor.
- **Cache:** `knowledge/raw/serp/<slug>.json`, 30 ngày. Có cache → **0 API call**.

---

## 💰 Nguyên tắc chi phí (BẮT BUỘC)

DataForSEO **có phí** (~$0.002 / keyword). Để tiết kiệm:

1. **1 keyword = 1 call.** Script luôn kiểm tra cache trước; chỉ gọi API khi chưa có cache hoặc cache > 30 ngày.
2. **Không dùng `--no-cache`** trừ khi user yêu cầu refresh rõ ràng.
3. **Không gọi lại** cho biến thể keyword gần giống (ví dụ "ROA là gì" vs "chỉ số ROA là gì") — dùng cache của keyword chính.
4. Chỉ `--extract` đúng số URL cần (mặc định 5, tối đa 7). Local parser nhanh, Jina chậm; kết quả extract cũng được cache.

> **⚠️ Lưu ý AV (máy công ty):** chỉ cài `pip install scrapling markdownify`. **Không** cài `scrapling[fetchers]` / `scrapling install` — gói `curl-cffi` (giả TLS fingerprint) và `patchright` đã khiến Kaspersky Endpoint xóa `python.exe` (18/09/2026). Khôi phục bằng `py install --force 3.14` rồi cài lại `pillow scrapling markdownify`.
5. Script không retry khi lỗi — đọc message, sửa nguyên nhân rồi chạy lại.
6. Dòng `Cost: $...` cuối output là chi phí thực của lần chạy — báo lại user nếu > $0.01.

---

## ⚙️ Cách hoạt động

```
python serp_research.py "<keyword>" --top 10 --extract 5
   ├─ cache hit  → in kết quả ngay ([cache], $0)
   └─ cache miss → DataForSEO 1 call → lưu cache
        ↓ (fail) → DuckDuckGo HTML (WebFetch)
        ↓ (fail) → Manual Paste
   └─ --extract N → local parser × N song song (ThreadPool 5) → block Competitor
        ↓ (< 300 từ / lỗi HTTP / thiếu scrapling) → r.jina.ai cho URL đó
        ↓ (URL lỗi / rỗng) → ghi "Lỗi: Không extract được", không retry
        ↓ (nhiều URL fail) → scrape.py (Firecrawl) cho các URL đó
        ↓ (vẫn fail) → Manual Paste từng URL
```

---

## 🔍 Function 1 + 2: `serp_research.py` (lệnh mặc định — luôn dùng cái này)

```bash
python .agents/skills/web-serp/scripts/serp_research.py "{keyword}" --top 10 --extract 5
```

| Flag | Mặc định | Ý nghĩa |
|---|---|---|
| `--top N` | 10 | Số organic hiển thị (tối đa 10 — script luôn fetch depth 10) |
| `--extract N` | 0 | Extract nội dung N URL đầu tiên **theo thứ tự rank** (local parser, Jina fallback). Env `LOCAL_FETCH=0` để ép dùng Jina |
| `--content` | — | In **toàn văn** markdown đã lọc của các competitor đã extract (đọc kỹ 1 bài, không dùng làm input Outline) |
| `--full` | — | Chi tiết từng đối thủ (câu chủ đề, entity, data point, link) — digest dài gấp ~3; chỉ dùng khi cần soi 1 đối thủ |
| `--json` | — | Output JSON (dùng khi cần parse tự động; có `format_summary`, `topic_coverage`) |
| `--rebuild-background` | — | Dựng lại `term-background.json` (từ vựng chung từ cache SERP + corpus live, dùng để lọc thuật ngữ). Chạy lại khi corpus live lớn thêm nhiều |
| `--no-cache` | — | Bỏ qua cache, gọi API lại (**tốn tiền** — chỉ khi user yêu cầu) |
| `--force` | — | Gọi API cho keyword **không có** trong registry `strategy/pages.csv` / `sprint-backlog.md` (mặc định script từ chối để tránh gõ nhầm tốn tiền; cache vẫn đọc bình thường) |
| `--paa-depth N` | 0 | Mở rộng cây People Also Ask N tầng (1–4, `people_also_ask_click_depth`) — **tốn thêm**, chỉ dùng cho bài pillar khi user đồng ý. Chỉ có tác dụng khi gọi API (kết hợp `--no-cache` nếu đã có cache) |
| `--raw` | — | Dump payload gốc DataForSEO (debug, cũng tốn 1 call) |

**Output (text):**
1. `### SERP Results` — *từ 11/2026 DataForSEO trả URL dạng `google.com/goto?url=…`; script tự giải ra URL thật (miễn phí, ~10s, Google bắt chờ vài giây sau vài lượt). Không giải được thì lấy domain từ breadcrumb, đánh dấu `[chỉ biết domain]` và bỏ qua extract.* — top URLs: rank / title / URL / description (đã lọc google, facebook, youtube, tiktok, mạng xã hội)
1b. `### SERP Format & Intent` — mỗi kết quả được gán khung bài (toplist / comparison / howto / definition / review / news / guide) theo tiêu đề + heading đánh số, kèm số mục và số từ. Tỷ trọng tính top 3 ×2 → **khung thống trị** + verdict `BẮT BUỘC` (≥50%) / `NGHIÊNG VỀ` (35–50%) / `HỖN HỢP`, intent gợi ý, và cảnh báo `⚠️ SERP_STATUS: degraded` khi < 5 organic hoặc nguồn fallback. Outline phải theo khung này (`outline_lint.py` tự tính lại từ cache). `--json` có key `format_summary`.
2. `### Featured Snippet` — nếu Google đang hiện (domain + đoạn text) → quyết định Featured Snippet target
3. `### People Also Ask (N)` — mỗi câu kèm: `Google answer (domain)` = đoạn Google đang hiển thị dưới câu hỏi (chuẩn độ dài/format cần vượt; `⚑ DSC đang giữ` nếu nguồn là {domain}) và `Heading khớp ở:` = đối thủ nào (trong số đã `--extract`) có heading trả lời câu đó theo heuristic bigram. "không đối thủ nào" = gap tiềm năng → ưu tiên đưa vào thân bài. *Cache cũ (trước 2026-09-18) chỉ có câu hỏi, không có Google answer.*
4. `### Related Searches` — tách `same_intent` (→ Secondary/LSI) và `spin_off` (khác intent → bài mới / internal link), không nhồi hết vào 1 bài
4b. `### AI Overview` — khi API trả về: đoạn Google AI đang trả lời + domain được trích → mẫu câu trả lời cần vượt và nguồn Google đang tin.
5. `### Topic Coverage` (khi `--extract`) — **gộp từ mọi đối thủ hợp lệ** (đã loại trang lỗi / trang chặn bot / trang < 300 từ / trang {domain}):
   - `Thuật ngữ BẮT BUỘC phủ`: cụm 2–4 từ mà ≥ 3 đối thủ cùng dùng, đã lọc từ vựng chung và cụm cụt → vào `Entities:` của outline. `outline_lint` (`ENT-outline`) và `qa_lint` (`ENT-missing`) tính lại đúng danh sách này từ cache.
   - `Chủ đề con nhiều đối thủ cùng có`: H2/H3 trùng ý ở ≥ 2 đối thủ → bài phải có chỗ cho từng chủ đề.
   - `Nguồn đối thủ trích`: domain họ link ra → gợi ý nguồn gốc cho bảng dữ liệu.
6. `### Competitor N: {domain}` × N — **bản gọn (mặc định)**: URL, số từ, yếu tố đặc biệt, cây H2/H3 kèm số từ từng mục. `--full` thêm câu chủ đề, entity, data point, internal/external link từng đối thủ và khung trống Gap Synthesis. Gap Synthesis điền ở mục 2 của brief-template.
7. `Cost: $x.xxxx`

**Cấu hình:** đặt `DATAFORSEO_LOGIN`, `DATAFORSEO_PASSWORD` trong môi trường chạy agent/script.
Có thể lưu cục bộ trong `.env` ở root (đã gitignore), theo mẫu `.env.example`, rồi nạp vào shell trước khi chạy:
```sh
set -a
source .env
set +a
```
Lấy tại https://app.dataforseo.com/api-access. Script chỉ đọc biến môi trường, không tự đọc `.env` hoặc file Markdown. Khi chạy qua ứng dụng agent, cấu hình env cho tiến trình agent hoặc khởi động agent từ shell đã nạp env.

**Lỗi thường gặp:**

| Message | Xử lý |
|---|---|
| `Missing config: DATAFORSEO_...` | Chưa export biến môi trường vào tiến trình chạy script |
| `DataForSEO HTTP 401` | Sai login/password API (password API ≠ password web) |
| `DataForSEO task error 40201/40202` | Hết tiền / quá rate limit → báo user nạp tiền, không chạy lại |
| Script lỗi mạng | Fallback DuckDuckGo: `WebFetch https://html.duckduckgo.com/html/?q={keyword_url_encoded}`, parse `<a class="result__a">` |
| Cả hai fail | Xuất **Manual Paste Template** (cuối file) |

---

**Đọc toàn văn 1 bài đối thủ** (khi cần hiểu cách họ triển khai, không chỉ heading):
```bash
python .agents/skills/web-serp/scripts/serp_research.py "{keyword}" --extract 3 --content
```
Nội dung đã cache cùng SERP → $0, in ngay. Chỉ dùng khi thật cần vì tốn context (~1.500–2.000 từ/bài).

---

## 📄 Extraction thủ công (chỉ khi `--extract` không lấy được URL nào đó)

```
WebFetch: https://r.jina.ai/{competitor_url}
```

Jina trả về toàn bộ trang dạng markdown kể cả header/footer/nav. Quy tắc lọc (script đã tự làm; làm tay khi fallback):

| Vùng cần loại bỏ | Dấu hiệu |
|---|---|
| Header / Nav | Cụm links ngắn liên tiếp ở đầu file (`[Trang chủ]`, `[Danh mục]`, `[Đăng nhập]`...) |
| Footer | Cụm links ngắn liên tiếp ở cuối file (`[Chính sách]`, `[Liên hệ]`, `[Facebook]`...) |
| Sidebar / Related | Block `## Bài viết liên quan`, `## Xem thêm`, `## Tags:` |
| Breadcrumb | Dòng dạng `Home > Danh mục > Bài viết` |
| Author / Meta block | Dòng ngắn chứa ngày đăng, tên tác giả đứng độc lập |

- Bắt đầu từ **H1 đầu tiên**, kết thúc ở section cuối có nội dung thật (đoạn > 2 câu) trước footer. Giữ tối đa 2.000 từ đầu.
- Extract: Headings (`#`–`####`), Data points (số, %, bảng `|`, ngày cụ thể), Intent từng section, Special elements (`calculator`, `FAQ`, `bảng so sánh`).

Fallback tiếp theo khi Jina 429 / rỗng nhiều URL: `python .agents/skills/web-serp/scripts/scrape.py <url1> <url2> ...` (Firecrawl, cần `FIRECRAWL_API_KEY`, `pip install firecrawl-py`). Output cùng format.

---

## 📋 Output Format (Chuẩn cho mọi caller)

Đây chính là format script in ra; khi làm tay phải theo đúng format này:

```
### SERP Results: {keyword}
Organic hợp lệ: {N}

---

### Competitor 1: {domain}
- URL: {full url}
- Tổng: ~1342 từ | 6 sections | 7 internal links | 0 external links
- Outline (số từ / section — câu chủ đề):
  - [Intro] (67 từ) — ...
  - H2: 1. ROA là gì? (143 từ) — ROA là viết tắt của...
  - H2: 3. Công thức ROA (277 từ) — ...
    - H3: ... (120 từ) — ...
- Entities: ROA×26, ROE×8, Việt Nam×2, WACC
- Data points:
  - Theo Forbes, ROA trên 5% được coi là tốt...
- Internal links (anchor → URL):
  - "Chỉ số ROE" → https://.../chi-so-roe
- External links: forbes.com
- Special elements: So sánh, List
- Gap so với bài mình: [họ có gì, mình chưa có]

### Competitor 2: ...
```

Agent chỉ cần điền `Gap so với bài mình` và (tuỳ chọn) ghi `→ [intent]` cạnh H2 nếu câu chủ đề chưa đủ rõ.

---

## 📊 Competitor Gap Synthesis (BẮT BUỘC sau khi extract xong tất cả competitors)

Điền khung script đã in:

```
## Competitor Gap Synthesis: {keyword}

### Gaps — tất cả/hầu hết competitors đều bỏ qua:
1. [gap cụ thể] — ví dụ: "Không ai giải thích cách đọc tín hiệu false breakout"
2. [gap cụ thể]
3. [gap cụ thể nếu có]

### Unique angles DSC có thể khai thác:
- [angle 1 — liên kết với DSC product/service]
- [angle 2]

### Content format gaps:
- [ví dụ: "Không ai có bảng so sánh", "Không ai có FAQ schema", "Không ai có ví dụ với mã VN cụ thể"]

### Recommended Featured Snippet target:
- Dạng: [Paragraph | List | Table | None]
- Lý do: [dựa vào block Featured Snippet hiện tại + dạng query]

### PAA plan:
- Thân bài (H2/H3): [câu PAA intent chính — giữ dạng câu hỏi]
- FAQ: [≥3 câu PAA còn lại]
- Spin-off từ Related Searches: [keyword → đã có bài (link) | chưa có (ghi intel/dump.md)]
```

Block này là input trực tiếp cho Outline generation — giúp tránh lặp lại những gì competitors đã làm. `PAA plan` map thẳng sang YAML `PAA_Questions` / `Related_Searches` của outline; `qa_lint.py --outline` sẽ đối chiếu từng câu PAA với Draft.

---

## 📋 Manual Paste Template (Fallback cuối cùng)

Khi DuckDuckGo thất bại, xuất template này và yêu cầu user paste:

```
─────────────────────────────────────────
[YÊU CẦU] Không lấy được SERP tự động.

Vui lòng:
1. Search Google: "{keyword}"
2. Copy 5 URLs top kết quả (bỏ qua ads)
3. Paste vào đây theo format:

URL1: https://...
URL2: https://...
URL3: https://...
URL4: https://...
URL5: https://...
─────────────────────────────────────────
```

Sau khi user paste URLs → extract thủ công qua Jina như trên.

---

## 🔗 Used By

- `.agents/skills/outlining/references/seo-collector.md` — Step 1 SERP research
- `.agents/skills/outlining/references/playbook.md` — Step 1 Plan
- `.agents/skills/optimize/SKILL.md` — Bước 2.1 SERP Lookup
