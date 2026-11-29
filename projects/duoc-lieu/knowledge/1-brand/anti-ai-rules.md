# Anti-AI Writing Rules — Thư Viện Dược Liệu (từ khung engine v3.0)

> **Phần phán đoán máy không bắt được.** Đọc 1 lần/session trước khi viết.
> Máy đã bắt (không cần nhớ, sửa theo báo lỗi): cụm từ cấm, hedge, từ cường điệu → `anti-ai-rules-blacklist.md` (qa_lint `CL2-*`) · định dạng, độ dài câu/đoạn, link → qa_lint `CL6-*` / `FMT-*` / `LINK-*` · nhịp câu, mật độ bằng chứng → `slop_check.py` · số liệu chỉ số/mã → `market_facts.py --verify`. Chạy cả 3 bằng `python scripts/qa_gate.py <draft>`.
> Rule học từ phản hồi user nằm ở `instincts.md`. File này không lặp lại chúng.
> Ví dụ trong file là khung chung — thay bằng ví dụ của ngành duoc-lieu-vn khi /setup. Rule riêng ngành: `.agents/packs/<pack>/` (pack đang bật: duoc-lieu-vn).

## 0. AI viết khác người ở đâu

1. **Tổng quát** khi có thể cụ thể → mọi tính từ cần con số hoặc ví dụ (§2 S1).
2. **Trung lập** khi phải có lập trường → nói rõ ai nên, ai không nên (§3.1).
3. **Liệt kê** khi cần lập luận → nối nguyên nhân – hệ quả bằng văn xuôi.
4. **Rào đón** ("có thể", "tương đối") → thay bằng số (lint `CL2-hedge`).
5. **Đối xứng giả** → ưu/nhược theo thực tế, không ép đều (§1.3).
6. **Mùi dịch tiếng Anh (Translationese / Calque)** → tiếng Anh trọng danh từ và ẩn dụ vật lý (*dividing lines, financial landscape, cushion, the price of, unlock...*), còn tiếng Việt báo chí **trọng động từ trực tiếp + danh từ chỉ vật thật**. Khi viết phải bỏ danh từ đệm (`Việc [V]`, `Sự [Adj]`) và tuyệt đối không dịch sát nghĩa ẩn dụ tiếng Anh (*vạch chia, bức tranh, lớp đệm, cái giá của, bàn cân*); hãy dùng động từ trần (*tách, chia, chọn, gửi, rút, chênh, mất, lời, lỗ*) và thuật ngữ thuần Việt của ngành.

## 1. Cấm

### 1.1 Cụm từ cấm
Danh sách ở `anti-ai-rules-blacklist.md`; qa_lint báo `CL2-blacklist` / `CL2-softban` / `CL2-hedge`. Gặp cụm sáo mới mà lint chưa bắt → thêm vào blacklist (qua `/learn`), không ghi vào đây.

### 1.2 Ngoặc kép nhấn mạnh
Không bọc từ thường, tiếng lóng, ẩn dụ trong ngoặc kép (lint `CL2-quotes`).
❌ Nhiều nhà đầu tư bị "ôm hàng". ✅ Nhiều nhà đầu tư ôm hàng mà không có kế hoạch thoát.

### 1.3 Ưu điểm & nhược điểm cân bằng giả tạo
AI liệt kê 3 ưu – 3 nhược cho có vẻ khách quan. Người viết thật có lập trường.
❌ Gửi tiết kiệm có ưu điểm: ổn định, an toàn, dễ tất toán. Tuy nhiên có nhược điểm: lãi thấp, bị phạt khi rút sớm, không sinh lời vượt trội.
✅ Gửi tiết kiệm hợp với người cần chắc chắn: lãi 5,8%/năm kỳ hạn 12 tháng, rủi ro gần như bằng 0. Kỳ vọng 15%/năm trở lên thì đây không phải kênh phù hợp.
*Ngoại lệ — bài Toplist:* mỗi mục có Ưu / Nhược là khung của thể loại, không tính là đối xứng giả, miễn mỗi ý là 1 dữ kiện đã xác minh và số ưu – nhược không ép bằng nhau.

## 2. Quy tắc 3S

### S1 — Specific: tính từ nào cũng phải có số hoặc ví dụ
| ❌ Mơ hồ | ✅ Cụ thể |
|---|---|
| Giá rẻ | Giá từ 199.000 đồng, thấp hơn mức 250.000–300.000 đồng phổ biến trên thị trường |
| Giao hàng nhanh | Giao trong 2 giờ nội thành, đơn đặt trước 15h |
| Người mới hay gặp khó | Người mới thường mất 2–3 tuần để quen quy trình trước khi tự làm được |

### S2 — Story: đặt người đọc vào tình huống, không mô tả tính năng
❌ Tính năng nhắc lịch cho phép thiết lập thông báo tự động.
✅ 7h30 sáng thứ Hai, bạn đang trên đường đi làm. App nhắc: còn 2 ngày đến hạn thanh toán 1,2 triệu đồng. Bạn thanh toán trên điện thoại trong 1 phút.
Tình huống dùng con số và thời điểm, **không dùng nhân vật có tên/tuổi/nghề**: viết "Ví dụ, với ngân sách 5 triệu …".

### S3 — Statistics: số liệu có nguồn và thời điểm
- Số liệu lấy từ nguồn trong `knowledge/1-brand/source-whitelist.md`, SERP cache hoặc script của pack; sự kiện có ngày từ `news_feed.py` — **không viết số theo trí nhớ**, không dùng bộ số "tham chiếu" cố định chèn vào mọi bài (lint `DATA-boilerplate`).
- Số lấy qua WebSearch/AI Overview: mở bài gốc kiểm năm, mốc, nguồn.
- Không có số xác thực cho một claim → bỏ claim, hoặc ghi `[CẦN XÁC NHẬN: …]` và báo user. Không tự điền.

## 3. Giọng văn

### 3.1 Có lập trường
Bài Thư Viện Dược Liệu là ý kiến chuyên gia dựa trên dữ liệu.
❌ Mỗi lựa chọn đều có ưu và nhược điểm riêng, bạn cần cân nhắc kỹ.
✅ Ngân sách dưới 10 triệu và mới bắt đầu: chọn gói cơ bản trước. Gói nâng cao chỉ đáng tiền khi bạn dùng hết hạn mức gói cơ bản.

### 3.2 Xưng hô
Thư Viện Dược Liệu nói với người đọc: "chúng tôi" (Thư Viện Dược Liệu) + "bạn". Không gọi Thư Viện Dược Liệu là "họ". Cách gọi người đọc trong văn xuôi: điền khi /setup (vd "bạn", "khách hàng").

### 3.3 Mở bài
Câu đầu trả lời thẳng câu hỏi của người đọc hoặc đặt họ vào bối cảnh cụ thể; không dạo đầu vĩ mô.
| Kiểu | Ví dụ |
|---|---|
| Số liệu ngay | [Sản phẩm/dịch vụ] giá [X] đồng, thấp hơn [Y]% so với mức trung bình tháng [MM/YYYY]. |
| Câu hỏi thực tế | Với [ngân sách cụ thể], chọn [A] hay [B] thì tiết kiệm hơn? |

### 3.4 Kết bài
H2 "Kết luận": 1 nhận định + checklist hành động 3 mục + CTA có link chuyển đổi chính (`primary_cta_path` trong `project.json`). Kết luận tóm **insight**, không kể lại bài ("Qua bài viết này, bạn đã nắm được…" là cụm cấm).
✅ [Hành động nhỏ, đo được] + [sản phẩm/dịch vụ Thư Viện Dược Liệu giải quyết đúng vấn đề của bài].

## 4. Định dạng
Giới hạn cứng (câu ≤ 30 từ, đoạn 2–3 câu, ≤ 3 đoạn văn liền nhau không có bảng/list, nhãn đậm đầu bullet dùng ":", không `---`) do qa_lint kiểm. Phần phán đoán:
- **Bảng:** so sánh 2+ lựa chọn cùng tiêu chí (giá, tính năng). **Bullet:** danh sách không thứ tự, ≤ 5 ý (trừ danh sách các bước / list nhắm Featured Snippet: 6–8 mục). **Văn xuôi:** lập luận nguyên nhân – kết quả, nhận định, tình huống.
- Ngắt đoạn theo ý: các câu cùng một ý ở chung đoạn, không tách mỗi câu một đoạn.

## 5. Thư Viện Dược Liệu Product Bridge

### 5.1 Sản phẩm theo persona
| Persona | Ưu tiên | Tránh |
|---|---|---|
| [Persona 1] | [sản phẩm phù hợp] | [sản phẩm không hợp] |
| [Persona 2] | | |

### 5.2 Dẫn dắt bằng giá trị, không quảng cáo
❌ Mua ngay hôm nay để nhận ưu đãi đặc biệt!
✅ [Nối từ vấn đề bài vừa phân tích] → [sản phẩm Thư Viện Dược Liệu giải quyết điều đó, kèm 1 thông số thật từ `brand-facts.json`].

### 5.3 So sánh với đối thủ
Chỉ so sánh khi có số liệu nguồn công khai. Không viết "Thư Viện Dược Liệu tốt hơn X" nếu không có bằng chứng.

## 6. Self-audit ngữ nghĩa (sau khi `qa_gate.py` PASS)
- [ ] Mỗi H2 có ≥ 1 Load-Bearing Claim (§8.2) và mỏ neo đúng ý định H2 (§8.7a), không nhồi số cho đủ (§8.7b)
- [ ] Có lập trường (§3.1), không ưu/nhược đối xứng giả (§1.3)
- [ ] Câu đầu trả lời thẳng (§3.3); Kết luận là insight + hành động (§3.4)
- [ ] Sản phẩm Thư Viện Dược Liệu đúng persona (§5.1); Bridge nối từ vấn đề bài vừa phân tích
- [ ] Chủ thể câu là brand/entity, không bị động che chủ thể (§8.4)
- [ ] Mốc thời gian chỉ gắn với số liệu (§8.3); có ≥ 1 mốc trong 18 tháng (§8.7d)

## 8. GEO/AEO — câu AI search trích được

### 8.1 Mật độ thông tin
Đoạn văn không có ít nhất 1 claim có entity, con số hoặc danh từ riêng là đoạn đệm → viết lại hoặc xoá.
❌ Lựa chọn nhà cung cấp phù hợp là rất quan trọng để tối ưu chi phí.
✅ Phí 0,1% so với 0,25% chênh 750.000 đồng mỗi tháng với 500 triệu giao dịch mỗi tuần một lần.

### 8.2 Load-Bearing Claim
Mỗi H2 có ≥ 1 câu đồng thời: **(a)** đứng một mình vẫn đủ nghĩa · **(b)** kiểm chứng được (có tên nguồn/tổ chức) · **(c)** có entity, con số hoặc danh từ riêng.
❌ Đăng ký tại Thư Viện Dược Liệu rất đơn giản và nhanh chóng.
✅ Thư Viện Dược Liệu cho phép đăng ký online trong [N] phút với [giấy tờ cần có] (số từ `brand-facts.json`).

### 8.3 Mốc thời gian
- Gắn mốc ("tháng 11/2026", "năm 2026", "ngày 18/5/2026") **chỉ** vào câu có số liệu biến động hoặc quy định có ngày hiệu lực. Viết thành câu tự nhiên, không bắt buộc mẫu "Tính đến tháng …".
- Không gắn mốc vào định nghĩa, lý thuyết, quy định chung; không lặp mốc đầu mỗi câu/H2 (lint `GEO-overuse`).
- Thay mốc mơ hồ ("gần đây", "hiện nay", "trong những năm qua") bằng mốc thật (lint `GEO-vague-time`).

### 8.4 Chủ thể rõ ràng
Brand, sản phẩm, tổ chức là chủ ngữ trực tiếp. Tránh "được [động từ] tại/bởi/qua" khi brand là tác nhân.
❌ Mức phí được áp dụng tại Thư Viện Dược Liệu là X. ✅ Thư Viện Dược Liệu thu phí từ X.

### 8.5 Mỗi mục tự đứng được (AI trích từng đoạn, không trích cả bài)
- **Gọi tên ở câu đầu mỗi H2** — không mở bằng "Nó / Điều này / Chỉ số này / Sản phẩm này / Mô hình này…" (lint `GEO-entity-anchor`).
  ❌ Chỉ số này đóng vai trò như chiếc gương… ✅ [Tên chỉ số] phản ánh…
- **Ưu đãi đi kèm điều kiện** trong cùng câu hoặc câu kề: áp dụng cho ai, đến khi nào, theo biểu phí nào (lint `GEO-claim-condition`).
  ❌ …tận hưởng mức phí ưu đãi chỉ từ 0,1%. ✅ …phí từ X, áp dụng theo biểu phí Thư Viện Dược Liệu tháng MM/YYYY.
- **Thông tin chính viết bằng chữ**, ảnh chỉ minh hoạ; ảnh nội dung phải có alt mô tả (lint `IMG-alt-empty`, `IMG-text-only`).
- **Số của Thư Viện Dược Liệu lấy từ register** `knowledge/1-brand/brand-facts.json` (lint `CL5-fact`); fact chưa xác nhận → `FACT-unverified`, báo user trước khi publish.

### 8.7 Mỏ neo dữ liệu, nhịp câu, độ tươi (cách sửa lỗi `SLOP-*` / `FACT-*`)
**(a) Mỏ neo theo ý định H2** — mỗi H2 nội dung ≥ 1 mỏ neo thuộc về chính claim của câu:
| Ý định H2 | Mỏ neo |
|---|---|
| Định nghĩa | Pháp lý/cấu trúc: luật, tiêu chuẩn, thông số cố định của ngành |
| Phân loại | Ngưỡng hoặc kỳ hạn phân biệt các nhóm |
| So sánh, "có nên" | **Bắt buộc** số so sánh có nguồn |
| Hướng dẫn | Mốc quy trình: giờ phiên, số bước, thời hạn |
| Rủi ro | Biên độ thiệt hại, ngưỡng, ví dụ lịch sử có ngày |
| Bối cảnh thị trường | Dữ liệu sống kèm ngày (nguồn whitelist / script của pack) |
| Product Bridge | Thông số sản phẩm từ `brand-facts.json` |

**(b)** Không nhồi số không liên quan claim để qua lint. H2 định nghĩa thuần chỉ cần 1 mỏ neo cấu trúc.
**(c) Nhất quán thước đo:** cùng một chỉ số dùng cùng một cách đo trong cả bài, ghi rõ khi có nhiều cách tính.
**(d) Độ tươi:** bài có số thị trường cần ≥ 1 mốc trong 18 tháng; mốc cũ ghi bối cảnh ("đỉnh chu kỳ 2022"), không gọi "đỉnh lịch sử" (`FACT-stale`).
**(e) Mất nguồn:** dùng dữ kiện cấu trúc không hết hạn của ngành (pack có thể liệt kê sẵn). Không bịa số.
**(f) Nhịp câu:** cứ 3–4 câu dài có ≥ 1 câu ≤ 7 từ, và câu ngắn phải mang dữ kiện. Đặt sau chuỗi giải thích hoặc trước kết luận.
**(g) Không lặp khung H2** của bài đã có (> 55% trùng = template cũ đổi chủ đề, `SLOP-template`); trừ series có chủ ý.

| Lỗi máy báo | Sửa |
|---|---|
| `SLOP-rhythm` / `SLOP-burstiness` / `SLOP-uniform-run` | Chèn câu 3–7 từ có dữ kiện mỗi 3–4 câu dài; gộp/cắt câu để đổi nhịp (§8.7f) |
| `SLOP-evidence` / `SLOP-anchor` | Thêm tên riêng, mốc tháng/năm, % thật vào đúng claim đang thiếu (§8.7a) |
| `SLOP-filler` / `SLOP-vague` | Xoá câu nhận xét rỗng hoặc thay bằng câu có dữ kiện |
| `SLOP-template` | Đổi khung H2 theo intent thật của keyword (§8.7g) |
| `FACT-stale` | Thêm 1 mốc trong 18 tháng gần nhất (§8.7d) |

*Sinh từ template engine ngày 2026-11-29. Sửa theo phản hồi thật của project; rule chung cho mọi project → `.agents/memory/instincts-core.md`.*
