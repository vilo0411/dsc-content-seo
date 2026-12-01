---
# Khối máy đọc: qa_lint --outline / qa_gate đối chiếu bản Optimize với các trường này. Giữ đúng tên trường.
Target_Keyword: [từ khoá chính]
Thesis: "[1–2 câu: sau khi tối ưu, bài kết luận gì mà top 5 chưa nói]"
Entities: [...]                       # mục "Thuật ngữ BẮT BUỘC phủ" của block Topic Coverage (serp_research.py) + thực thể riêng của bài
Entities_Skipped: []                  # [cụm — lý do]
Information_Gain:                     # ≥ 2 mục; qa_lint tìm đúng `proof` trong bản Optimize
  - claim: "[điều cụ thể top 5 KHÔNG có mà bản mới sẽ có]"
    h2: "[tiêu đề H2 giao nó]"
    type: calc | dsc-data | regulation | screenshot | comparison
    proof: "[con số / cụm từ chắc chắn xuất hiện trong bài]"
Featured_Snippet: Paragraph | List | Table | None
PAA_Questions:
  - q: "[câu PAA nguyên văn]"
    placement: body | faq
---

# 📋 BÁO CÁO TỐI ƯU SEO (SEO Optimization Proposal)

## 0. Content Strategy Header ⚠️ ĐỌC TRƯỚC KHI XEM BẤT KỲ MỤC NÀO
> Block này là "hiến pháp" của toàn bộ Proposal. Mọi đề xuất sửa/thêm/xóa bên dưới phải nhất quán với các thông số này. Nếu bài gốc đang lệch — ghi rõ sự lệch và hướng chỉnh.

| Thông số | Giá trị |
| :--- | :--- |
| **Target Keyword** | `[từ khóa chính]` |
| **Secondary Keywords** | `[từ khóa phụ 1]`, `[từ khóa phụ 2]`, `[từ khóa phụ 3]` |
| **LSI / Entities** | `[thực thể 1]`, `[thực thể 2]`, `[khái niệm liên quan]` |
| **Search Intent** | [Informational / Transactional / Commercial / Navigational] — [mô tả cụ thể người dùng đang tìm gì] |
| **Persona** | [P1 / P2 / P3 / P4] — [Tên] — [1 câu lý do tại sao đúng persona này] |
| **Tone** | [VD: Chuyên gia đồng hành / Peer-to-peer / Trang trọng phân tích] |
| **DSC Product Bridge** | [Tên sản phẩm] — [Góc dẫn dắt tự nhiên phù hợp persona] |
| **Featured Snippet** | [Paragraph / List / Table / None] — [section nào có cơ hội nhất] |
| **Word Count hiện tại** | ~X từ |
| **Word Count mục tiêu** | ~X từ (căn cứ: trung bình Top 3 đối thủ ±10%) |

**Bài gốc đang phục vụ đúng intent/persona không?**
- [ ] ✅ Đúng — tiếp tục optimize trong cùng hướng
- [ ] ⚠️ Lệch — [Mô tả cụ thể: bài đang phục vụ ai, intent nào — cần chỉnh lại theo hướng nào]

---

## 1. Đánh giá Tổng quan (Overall Health)

- **Word Count Gap:** Bài hiện tại ~X từ — Đối thủ trung bình ~X từ → [Cần thêm ~X từ / Cần cắt ~X từ / Đang trong range].
- **Điểm On-page:** [Tốt / Cần cải thiện] (Nhận xét ngắn về cấu trúc H1, thẻ Meta, mật độ từ khóa chính/phụ).
- **Vi phạm Anti-AI:** [Có / Không] (Chỉ ra cụ thể các từ/câu sáo rỗng hoặc văn phong máy móc vi phạm rules).

### Đề xuất cập nhật SEO Elements
> Nếu bài gốc cần chỉnh Title hoặc Meta Description — ghi rõ tại đây TRƯỚC khi vào heading analysis. Nếu giữ nguyên — ghi "Giữ nguyên".

- **Title hiện tại:** [Tiêu đề hiện tại — X ký tự]
- **Title đề xuất:** [Tiêu đề mới — ≤ 680 px theo `serp_pixel.py` (~60–68 ký tự), chứa target keyword] _(hoặc: Giữ nguyên)_
- **Meta Description hiện tại:** [Nội dung hiện tại — X ký tự]
- **Meta Description đề xuất:** [Nội dung mới — ~155 ký tự, chứa target keyword, có benefit/CTA] _(hoặc: Giữ nguyên)_

---

## 2. Phân tích Đối thủ SERP (Competitor Analysis)
> Dữ liệu thực tế thu thập từ Top 3–5 kết quả Google Việt Nam (DataForSEO qua `serp_research.py`) cho từ khóa chính. Đây là căn cứ cho mọi đề xuất ở Section 4 và 5.

### 2.1 Bảng so sánh tổng quan

| # | URL | Search Intent | Word Count (ước tính) | Điểm nổi bật |
| :--- | :--- | :--- | :--- | :--- |
| 1 | [URL đối thủ 1] | [Informational / Transactional / Navigational / Commercial] | ~X từ | [VD: Có bảng lãi suất cập nhật tháng, calculator] |
| 2 | [URL đối thủ 2] | | ~X từ | |
| 3 | [URL đối thủ 3] | | ~X từ | |

### 2.2 Cấu trúc Outline từng đối thủ

**Đối thủ 1: [Tên domain] — [URL]**
- **Intent chính:** [Người dùng đang tìm gì? Ví dụ: so sánh lãi suất để quyết định gửi tiền]
- **Mục họ có mà bài mình chưa có:** [chỉ ghi H2/H3 khác biệt + angle — không chép cả cây heading, nó nằm trong cache SERP]
- **Yếu tố đặc biệt:** [Bảng so sánh / Calculator / FAQ schema / Expert quote / Video embed / ...]
- **Content Gap (so với bài của mình):** [Họ có gì mình không có]

**Đối thủ 2: [Tên domain] — [URL]**
- **H1:** [Tiêu đề chính]
- **Intent chính:** [...]
- **Cấu trúc nội dung:**
  - H2: [Tên] → [...]
- **Yếu tố đặc biệt:** [...]
- **Content Gap:** [...]

**Đối thủ 3: [Tên domain] — [URL]**
- **H1:** [Tiêu đề chính]
- **Intent chính:** [...]
- **Cấu trúc nội dung:**
  - H2: [Tên] → [...]
- **Yếu tố đặc biệt:** [...]
- **Content Gap:** [...]

### 2.3 Intent Gap — Bài hiện tại đang bỏ sót gì?
> So sánh intent của SERP vs. bài hiện tại.

- **Intent SERP:** [Mô tả intent chủ đạo mà Top 3 đang phục vụ]
- **Intent bài hiện tại:** [Bài đang phục vụ intent nào — có lệch không?]
- **Gap cần xử lý:** [Cụ thể section/angle nào cần thêm/đổi để khớp intent]

---

## 3. Kết quả 8 Sweeps Audit
Đánh giá chất lượng copy hiện tại dựa trên Framework 8 Bước Quét:

| Bước Quét | Đánh giá (1-10) | Vấn đề chính | Ghi chú cải thiện |
| :--- | :--- | :--- | :--- |
| **Clarity** | /10 | [VD: Câu quá dài] | [VD: Tách nhỏ câu] |
| **Voice** | /10 | | |
| **So What** | /10 | | |
| **Prove It** | /10 | | |
| **Specificity** | /10 | | |
| **Emotion** | /10 | | |
| **Zero Risk** | /10 | | |
| **GEO/AEO** | /10 | [VD: 3/6 H2 không có Load-Bearing Claim; 4 data point thiếu temporal marker; 2 câu bị động che khuất DSC] | [Thêm claim cứng vào H2 yếu + chuẩn hóa "Tháng M/Y:" + đổi chủ từ sang DSC] |

---

## 4. Phân tích Chi tiết (Heading-by-Heading Analysis)

### GIỮ NGUYÊN

| Heading | Lý do giữ |
| :--- | :--- |
| H2: [Tên heading] | Nội dung chuẩn xác, intent đúng, không có vi phạm. |

### XÓA BỎ

| Heading | Lý do xóa |
| :--- | :--- |
| H3: [Tên heading] | [Lạc đề / Cannibalization / Thông tin lỗi thời không cứu được]. |

### CẬP NHẬT
> Mỗi heading cần sửa — khai báo đầy đủ để người viết không cần đoán.

🔄 **H2: [Tên heading hiện tại]**
- **Vấn đề:** [Mô tả cụ thể: lỗi AI, thông tin lỗi thời, thiếu specificity, sai persona...]
- **Hướng xử lý:** [Cách viết lại — angle mới, bằng chứng cần thêm, tone cần điều chỉnh]
- **Entities cần có:** `[thực thể 1]`, `[thực thể 2]`
- **Word count target:** ~X từ

---

## 5. Đề xuất Thêm mới (Content Gaps)
Dựa trên phân tích đối thủ (SERP), đây là các phần nội dung bài cũ đang thiếu cần đắp thêm:

✨ **[THÊM MỚI] H2: [Tên Heading Mới]**
- **Học từ đối thủ:** Competitor [1/2/3] — [tên domain].
- **Vị trí chèn:** Dưới H2/H3 [Tên].
- **Nội dung chính:** [Nhiệm vụ của section này, luận điểm chính, angle phù hợp persona]
- **Entities cần có:** `[thực thể 1]`, `[thực thể 2]`
- **Bằng chứng / Số liệu cần có:** [BẮT BUỘC: số liệu %, sự kiện thực tế — nếu chưa có thì ghi [CẦN XÁC NHẬN]]
- **Định dạng:** [Đoạn văn / Bảng so sánh / Checklist / FAQ schema]
- **Word count ước tính:** ~X từ

---

## 6. Chiến lược Internal Links
> Đề xuất anchor text và bài liên kết. Thực thi sau khi rewrite xong.

| Anchor Text đề xuất | Bài đích (slug) | Vị trí chèn |
| :--- | :--- | :--- |
| [Cụm từ tự nhiên trong bài] | [slug-bài-đích] | H2: [Tên section] |

---

## 7. Chiến lược Hình ảnh (Image Strategy & Preservation)
> Đảm bảo không làm mất hình ảnh gốc và gợi ý vị trí tối ưu hình ảnh mới cho SEO.

### 7.1 Danh sách hình ảnh GỐC cần bảo toàn (BẮT BUỘC)
| Cú pháp Markdown ảnh gốc | Vị trí hiện tại | Hướng xử lý |
| :--- | :--- | :--- |
| `![alt](url)` | Dưới H2: [Tên section] | [Giữ nguyên / Cập nhật alt text tối ưu SEO] |

### 7.2 Gợi ý vị trí đặt ảnh mới (Tối ưu SEO & UX)
> Gợi ý các vị trí chèn ảnh mới (minh họa, biểu đồ, infographic) giúp ngắt mạch văn dài hoặc giải thích trực quan các khái niệm phức tạp.

| Vị trí đề xuất | Concept ảnh gợi ý | Alt text tối ưu SEO chứa keyword |
| :--- | :--- | :--- |
| Dưới H2: [Tên section] | [Mô tả hình ảnh: ví dụ Biểu đồ thể hiện...] | `[alt text chứa từ khóa chính/phụ]` |
