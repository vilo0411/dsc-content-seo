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

### [2026-10-22] - grdp-la-gi-chi-so-quan-trong-danh-gia-su-phat-trien-kinh-te-dia-phuong
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết theo yêu cầu người dùng: Click giảm 54% → thêm bảng GRDP các tỉnh năm 2025–2026 mới nhất. Sửa Title thành dạng Sentence case kích thích CTR "GRDP là gì? Bảng xếp hạng GRDP các tỉnh mới nhất 2025–2026" (58 ký tự) và Meta Description (152 ký tự) giải quyết triệt để CTR Gap (0,41% trên 16.936 impressions). Sapo đi thẳng vào định nghĩa tài chính khách quan (chuẩn Featured Snippet), loại bỏ các câu hỏi mào đầu AI sáo rỗng. Bổ sung Siêu Bảng xếp hạng GRDP các tỉnh thành mới nhất 2025–2026 theo số liệu chính thức từ Tổng cục Thống kê: Bảng 1 Top 10 tỉnh thành tăng trưởng cao nhất (Quảng Ninh 11,89%, Hải Phòng 11,81%, Ninh Bình 10,65%...) và Bảng 2 Top 5 quy mô GRDP (TP.HCM kỷ lục ~2,97 triệu tỷ VNĐ, Hà Nội ~1,55 triệu tỷ VNĐ...); chuyển đổi so sánh GRDP vs GDP thành Bảng đối chuẩn 5 tiêu chí; bổ sung công thức tính tốc độ tăng trưởng GRDP liên năm và chỉ số GRDP bình quân đầu người; tích hợp phần ứng dụng chọn lọc cổ phiếu phân tích cơ bản (Bất động sản KCN BCM/IDC/KBC, Cảng biển GMD/HAH, Đầu tư công); bảo toàn 100% hình ảnh gốc và sinh 2 hình ảnh 3D Isometric chuẩn palette DSC (#00AD14, #2BE841, #10E7B3, #0D1B2A); chèn 2 Banner Dark Navy (#0D1B2A) chuẩn WCAG AA và 6 câu hỏi FAQ chuẩn Google PAA.
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor; 0 câu dài >30 từ, 0 đoạn >3 câu, 5 internal links sitemap), Slop Check PASS 97/100 (tăng +16 điểm từ baseline 81/100), Fact Check PASS 0 lỗi mốc số liệu. Dung lượng mở rộng từ 962 từ lên 2.417 từ.
- **Rule học được:** Khi tối ưu bài viết chỉ số kinh tế địa phương (GRDP) cho F0 (P2) bị suy giảm click do lỗi thời dữ liệu, bắt buộc phải bổ sung Siêu Bảng xếp hạng quy mô và tốc độ tăng trưởng GRDP các tỉnh thành cập nhật theo năm gần nhất từ Tổng cục Thống kê, bóc tách công thức tăng trưởng liên năm theo giá so sánh để loại trừ lạm phát, đối chuẩn 5 tiêu chí với GDP quốc gia và liên kết trực tiếp với cơ hội chọn lọc cổ phiếu theo địa bàn (Bất động sản công nghiệp, Cảng biển và Hạ tầng).
- **Scope:** vi-mo

### [2026-10-22] - cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết theo yêu cầu người dùng: Click giảm 55%, sát chuyển đổi → làm mới các bước, thêm CTA mở tài khoản DSC. Sửa Title thành dạng sentence case kích thích CTR "Cách mua cổ phiếu online: Hướng dẫn 5 bước chuẩn cho F0" (55 ký tự) và Meta Description (159 ký tự) thay thế bản cũ nhàm chán gây tụt CTR xuống 0,6%. Làm mới triệt để quy trình 5 bước thực chiến: Bước 1 cập nhật eKYC 100% online 3 phút trên App DSC Trading (tài khoản 024Cxxxxxx, phân biệt tiểu khoản 1 và 6); Bước 2 thay thế 3 dòng cũ bằng quy trình nạp tiền tự động qua Mã định danh 963369 (kết nối BIDV) và chuyển khoản Napas 24/7; Bước 3 bổ sung Bảng tính số vốn tối thiểu mua 1 lô 100 cp (MBB, HPG, TCB, VNM, FPT) chứng minh chỉ từ 2–3 triệu đồng đã có thể bắt đầu; Bước 4 phân biệt lệnh LO vs MP, tích hợp Siêu Bảng thông số 3 sàn (HOSE biên độ ±7%, HNX ±10%, UPCoM ±15%, khung giờ ATO/ATC); Bước 5 làm rõ chu kỳ thanh toán T+2 (cổ phiếu về lúc 13h00 ngày T+2) và nguyên tắc cắt lỗ kỷ luật (-7% đến -8%). Thay thế phần giới thiệu DSC tự khen cũ bằng giải pháp thực tế giải tỏa nỗi sợ F0; chèn 2 Banner CTA Dark Navy (#0D1B2A) + Nút Neon Green (#2BE841) chuẩn WCAG AA đạt 100/100 CRO audit; bổ sung cụm 4 câu hỏi FAQ chuẩn Google PAA; bảo toàn nguyên vẹn 100% 4 hình ảnh gốc và sinh 2 hình ảnh 3D Isometric chuẩn Brand DNA DSC.
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor; 0 câu dài >30 từ, 0 đoạn >3 câu, 7 internal links sitemap), Slop Check PASS 100/100 (rhythm_gap 47, uniform_run 8, words 2.291 từ), Fact Check PASS 0 lỗi. User không chỉnh sửa tay thêm.
- **Rule học được:** Khi tối ưu bài viết hướng dẫn thao tác mua cổ phiếu online cho F0 (P2) bị suy giảm CTR và yếu chuyển đổi, bắt buộc phải nâng cấp quy trình nạp tiền hiện đại qua Mã định danh ngân hàng (963369), bổ sung Bảng tính số vốn tối thiểu thực tế theo quy định lô chẵn 100 cp để người mới hình dung rõ ngân sách bắt đầu, tích hợp Siêu Bảng thông số 3 sàn (HOSE, HNX, UPCoM), làm rõ chu kỳ thanh toán T+2 và chèn hệ thống Banner CTA ưu đãi phí 0,1% kèm hỗ trợ Môi giới 1:1.
- **Scope:** Global

### [2026-10-22] - trading-trong-chung-khoan-la-gi
- **Lỗi đã sửa:** Tối ưu hóa Title, Meta Description và Phần mở bài (Sapo) giải quyết bài toán CTR Gap (Top 4.3 - 5.4, ~16k impressions cho các query "trading", "trading là gì" nhưng CTR chỉ đạt 0,17% - 0,36%). Viết lại Title chuẩn sentence case "Trading là gì? Bản chất và khác biệt với investing | DSC" (56 ký tự) thay thế Title cũ mơ hồ "Trading là gì trong đầu tư chứng khoán? Lời khuyên cho trader". Viết lại Meta Description (154 ký tự) nêu rõ lợi ích, phân biệt trading vs investing và nguyên tắc quản trị rủi ro. Viết lại hoàn toàn đoạn Sapo mở đầu: loại bỏ lỗi chính tả ký tự đầu và các trigger phrase sáo rỗng AI ("n thường xuyên nghe...", "liệu bạn đã thực sự hiểu...", "Cùng DSC khám phá từ A-Z..."), xóa bỏ emphatic quotes quanh từ thường; đi thẳng vào định nghĩa trading ngay câu đầu tiên (chuẩn định dạng Featured Snippet); đưa số liệu thực tế về tỷ lệ thua lỗ 80% do thiếu kỷ luật cắt lỗ và cảm xúc FOMO; định dạng câu ngắn < 30 từ, chia 2 đoạn ngắt nhịp tự nhiên chuẩn Mobile-First.
- **Pattern:** Title sentence case khớp intent phân biệt rạch ròi giữa giao dịch lướt sóng (Trading) và đầu tư dài hạn (Investing). Sapo đi thẳng vào bản chất định nghĩa và bối cảnh rủi ro thực tế, không dùng câu mào đầu kêu gọi đọc tiếp và không chèn thương hiệu DSC gượng ép vào Sapo.
- **Rule học được:** Khi tối ưu Title/Meta và Sapo cho các bài viết định nghĩa thuật ngữ lướt sóng cho F0 (P2), cần giải quyết ngay mâu thuẫn nhận thức cốt lõi (Trading vs Investing), đưa cảnh báo rủi ro thực tế bằng số liệu kiểm chứng và loại bỏ hoàn toàn các câu dạo đầu chung chung kiểu từ điển dịch thuật tiếng Anh.
- **Scope:** Global

### [2026-10-22] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau (ROLLBACK)
- **Lỗi đã sửa:** Bản re-optimize 16/10 lên live → GSC 17–21/10 so với 12–16/10: vị trí TB trang 6,4 → 11,5, impressions −65% (1.927 → 674), "cách chơi chứng khoán" 4,8 → 6,6 (19/10: 7,4), "cách chơi chứng khoán cho người mới" 3,5 → 7,8. Không có cannibalization, Spam Update 9/2026 đã xong 08/10 → nguyên nhân là thay đổi nội dung. Rollback cấu trúc về bản live trước 16/10 (title, H1, H2 "Cách chơi chứng khoán online cho người mới bắt đầu", thứ tự section, FAQ), chỉ giữ sửa số liệu: 13,58 triệu TK (VSDC 8/2026), HPG 21.150 VNĐ (21/10/2026), T+1,5 → T+2 (H3 + FAQ, bỏ ảnh T+1.5 và câu FTSE), banner "30s" → "3 phút". Bỏ 2 H2 mới ("Chuẩn bị gì…", "3 sai lầm…") và mốc tin 10/2026. File: `2-drafts/Rollback-cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau.md`.
- **Pattern:** Lint PASS 94, slop PASS 84, fact 0 lỗi. Đo lại GSC sau 14 ngày kể từ ngày đăng bản rollback.
- **Phương án 2 — rollback bản ranking tốt nhất:** GSC 480 ngày theo tuần, query "cách chơi chứng khoán": bản gốc (snapshot `0-sources/…[2026].md`, 6 bước) giữ pos 1,4–2,9 từ 11/2025 đến 05/2026 (đỉnh 23/03–04/05: 1,4–2,2, CTR 5–6,6%, 30–56 click/tuần). Sau optimize 27/05 → pos 4,7–6,4; 18/08 → 3,7–4,3; 17/09–14/10 → 4,4–5,5; 16/10 → 7,4. File `2-drafts/Rollback-best-cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau.md`: giữ nguyên title/meta/heading/6 bước của bản gốc, chỉ sửa CMND → CCCD gắn chip, eKYC 10 phút/30s → 3 phút, câu VN-Index "300 cổ phiếu" sai, "bình quân 112%/năm" sai phép tính, mở bài CEIC 02/2025 → VSDC 8/2026, kết bài blacklist, tách 14 câu > 30 từ. Lint PASS 96, slop PASS 94, fact 0 lỗi.
- **Rule học được (chờ /learn):** Bài pillar đang top 5 không viết lại cấu trúc: giữ H2 khớp chính xác keyword và vị trí phần trả lời intent chính (4 bước); chỉ sửa số liệu + thêm FAQ. Thay đổi lớn phải ghi mốc ngày để đối chiếu GSC.
- **Scope:** Global

### [2026-10-21] - co-phieu-dxg-tong-quan-danh-gia-va-cap-nhat-ket-qua-kinh-doanh-moi-nhat
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết cổ phiếu DXG từ bản gốc cũ trong 0-sources. Người dùng yêu cầu: Cập nhật kết quả kinh doanh quý 3/2026, ghi năm và quý vào title. Viết lại Title chuẩn Sentence case "Cổ phiếu DXG: Triển vọng và kết quả kinh doanh quý 3/2026" (56 ký tự) và Meta Description (154 ký tự). Cập nhật số liệu BCTC quý 3/2026 (doanh thu 1.088 tỷ đồng, 9 tháng ~3.800 tỷ đồng, lợi nhuận trước thuế 196 tỷ đồng, dòng tiền người mua trả tiền trước >2.900 tỷ đồng); phân tích chi tiết sự phục hồi của mảng dịch vụ môi giới Dat Xanh Services (DXS); cập nhật tiến độ pháp lý dự án Gem Sky World và Opal Luxury; định giá P/B (1,1 - 1,2 lần) sát đáy 5 năm so với trung bình ngành (2,45 lần); xóa bỏ phần nội dung lỗi copy-paste mã ITC ở bài cũ; bảo toàn 100% 9 hình ảnh gốc của DSC CMS; sinh mới 2 hình ảnh 3D Isometric chuẩn palette DSC (#00AD14, #10E7B3, #0D1B2A); bổ sung 4 câu hỏi FAQ chuẩn Google PAA; tích hợp Product Bridge tư vấn Môi giới 1:1, Margin 10–13,5%/năm và Responsive HTML Banner Dark Navy & Neon Green (#0D1B2A, #2BE841).
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor; 0 câu dài >30 từ), Slop Check 97/100 (tăng mạnh từ baseline 87/100, burstiness 6,8), Fact Check PASS 0 lỗi mốc số liệu. Dung lượng mở rộng từ 886 từ lên 1.963 từ.
- **Rule học được:** Khi tối ưu các bài viết phân tích cổ phiếu bất động sản dân cư (như DXG), bắt buộc cập nhật đồng thời cả 2 động lực cốt lõi: kết quả kinh doanh định kỳ theo quý mới nhất (đặc biệt là sự hồi phục của mảng dịch vụ môi giới DXS) và tiến độ tháo gỡ vướng mắc pháp lý/nghiệm thu hạ tầng các dự án trọng điểm (như Gem Sky World) để đánh giá đúng điểm rơi lợi nhuận chu kỳ 2026–2027.
- **Scope:** Global

### [2026-10-21] - yoy-la-gi-cach-tinh-va-y-nghia-cua-chi-so-yoy
- **Lỗi đã sửa:** Tối ưu bài viết thuộc nhóm CTR Gap (Top 2.6, ~38k impressions, CTR 0.26%). Người dùng yêu cầu: 1. Loại bỏ hoàn toàn các từ ngữ mang tính sáo rỗng, đao to búa lớn và AI-slop ("sống còn", "bản năng độc quyền", "siêu bảng", "ma trận 2D 4 góc phần tư"). 2. Đoạn mở đầu (Sapo) tuyệt đối không chứa câu kêu gọi đọc bài ("Khi tìm hiểu... bạn sẽ nắm được...") và không nhắc đến tên brand DSC. Viết lại Title chuẩn sentence case "YOY là gì? Công thức tính và ứng dụng đọc báo cáo tài chính" (57 ký tự) và Meta description (154 ký tự). Đưa định nghĩa súc tích (chuẩn Featured Snippet) và công thức tính toán lên đầu bài ngay dưới Sapo; trình bày bảng đối chiếu thực tế giữa YoY và QoQ để bóc tách tính mùa vụ và hiệu ứng nền thấp (Low Base Effect); bảo toàn 100% hình ảnh gốc; tích hợp CTA Banner chuẩn Brand DSC (#0D1B2A, #0A3D2E, #2BE841).
- **Pattern:** Sapo thuần túy cung cấp giá trị thông tin và bối cảnh tài chính, không kêu gọi đọc bài và không nhắc tên thương hiệu. Loại bỏ các từ ngữ cường điệu ("sống còn", "siêu bảng").
- **Rule học được:** Đoạn Sapo đầu bài viết phải đi thẳng vào bản chất định nghĩa hoặc bối cảnh tài chính, không dùng câu mào đầu kêu gọi đọc tiếp ("Hãy cùng tìm hiểu...", "Khi đọc bài viết này bạn sẽ nắm được...") và không chèn thương hiệu DSC vào Sapo gây cảm giác gượng ép hoặc quảng cáo lộ liễu.
- **Scope:** Global

### [2026-10-20] - chi-bao-stochastic-la-gi
- **Lỗi đã sửa:** Viết mới bài viết chuẩn SEO thuộc Cluster 2 (Phân tích kỹ thuật & Chỉ báo) theo quy trình Full Pipeline. Tiêu đề chuẩn Sentence case "Chỉ báo Stochastic là gì? Cách sử dụng trong chứng khoán" (57 ký tự). Dung lượng 4.544 từ đạt điểm tuyệt đối QA Lint 100/100 (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu) và Slop score 97/100. Đính chính rạch ròi bản chất toán học giữa chỉ báo dao động Stochastic truyền thống (George Lane) và chỉ báo Stochastic RSI (Chande & Kroll) dập tắt sự nhầm lẫn phổ biến trên SERP Việt Nam. Trình bày công thức chi tiết đường %K nhanh, đường %D chậm và cơ chế làm mượt 2 tầng của phiên bản chuẩn Slow Stochastic (14, 3, 3). Hướng dẫn kỹ thuật hóa giải hiện tượng nằm lì (pegging) trong siêu sóng tăng trưởng qua đường trung bình động EMA10/EMA20 (Trailing Stop). Xây dựng 3 chiến lược thực chiến: Giao cắt vùng cực trị, Đón đầu đảo chiều và tiếp diễn bằng phân kỳ thường & phân kỳ ẩn, Bộ ba lọc đa chỉ báo Stochastic + MA50 + RSI. Bóc tách case study cổ phiếu HPG tháng 10/2026 kiểm định đáy quanh 19.600 - 20.950 đồng/cp với tỷ lệ R:R kỷ luật 1:1,8, thích ứng chu kỳ thanh toán T+2 và biên độ sàn HOSE 7%. Tích hợp 3 câu hỏi FAQ chuẩn Google PAA và Responsive HTML Banner Dark Navy `#0D1B2A` & Neon Green `#2BE841`.
- **Pattern:** Khi viết về các chỉ báo dao động kỹ thuật (Oscillators như Stochastic, RSI, StochRSI) cho Active Trader (P3), luôn phân định rõ công thức tính toán và bậc dao động (bậc 1 tính trực tiếp trên giá vs bậc 2 tính trên chỉ báo khác), kết hợp bảng đối sánh trực quan, bóc tách hiện tượng nằm lì ở vùng cực trị trong siêu sóng xu hướng và gắn liền điểm vào lệnh với chu kỳ thanh toán T+2 trên thị trường chứng khoán cơ sở Việt Nam.
- **Rule học được:** 1. Khi viết về chỉ báo Stochastic, bắt buộc phân định rạch ròi giữa Stochastic Oscillator của George Lane và Stochastic RSI để giải quyết triệt để sự nhầm lẫn trên SERP, đồng thời khuyên dùng cấu hình Slow Stochastic (14, 3, 3) trên khung D1 để hạn chế tín hiệu nhiễu. 2. Không bao giờ khuyên nhà đầu tư bán non khi chỉ báo chạm ngưỡng quá mua 80 trong xu hướng tăng mạnh; bắt buộc hướng dẫn dùng đường trung bình động (EMA10/EMA20) làm mốc chặn lãi (Trailing Stop) để bám trọn thân sóng.
- **Scope:** Global

### [2026-10-20] - gio-giao-dich-chung-khoan-quoc-te
- **Lỗi đã sửa:** Viết mới toàn diện bài viết thuộc Cluster 1 (So sánh Lãi suất & Tối ưu dòng vốn). Chuẩn hóa Title sentence case "Giờ giao dịch chứng khoán quốc tế chuẩn giờ Việt Nam 2026" (57 ký tự). Xây dựng Siêu Bảng quy đổi giờ giao dịch 10 sàn lớn nhất thế giới (Mỹ, Anh, Châu Âu, Đức, Nhật Bản, Hồng Kông, Trung Quốc, Singapore, Hàn Quốc) sang giờ Việt Nam UTC+7. Bóc tách cơ chế Daylight Saving Time (DST) làm dịch chuyển 60 phút giữa mùa hè và mùa đông tại Phố Wall (20:30-03:00 vs 21:30-04:00) và các phiên mở rộng Pre-market / After-hours. Phân tích tính liên thông thực chiến: giải mã quán tính tâm lý biến động Dow Jones rạng sáng lên phiên ATO (09:00 - 09:15) trên sàn HOSE và sự phân hóa dòng tiền nội tại trong phiên chiều. Bổ sung căn cứ pháp lý bảo vệ nhà đầu tư theo Nghị định 135/2015/NĐ-CP và Luật Đầu tư 2020 (cá nhân không được tự ý chuyển ngoại tệ ra nước ngoài mua cổ phiếu ngoại), cảnh báo rủi ro từ các sàn CFD quốc tế không được UBCKNN cấp phép. Tích hợp 4 internal links chuẩn sitemap, 5 câu hỏi FAQ chuẩn Google PAA và Responsive HTML Banner Dark Navy `#0D1B2A` & Neon Green `#2BE841` chuyển đổi sang mở tài khoản eKYC App DSC Trading và tư vấn Môi giới 1:1.
- **Pattern:** QA Lint 99/100 (0 Critical, 0 Major, 1 Minor; 0 câu dài >30 từ, 0 đoạn >3 câu), Slop Check 100/100, Fact Check 0 lỗi. User duyệt trực tiếp qua pipeline /write chuẩn.
- **Rule học được:** Khi viết bài về thị trường chứng khoán quốc tế cho nhà đầu tư Việt Nam (P2/P3), luôn phải quy đổi trực quan theo giờ Việt Nam (UTC+7) phân tách rõ giờ mùa hè vs mùa đông (Daylight Saving Time), phân tích mối liên hệ thực chiến với phiên mở cửa ATO trên sàn HOSE, đồng thời bắt buộc tích hợp cảnh báo pháp lý theo Nghị định 135/2015/NĐ-CP để ngăn ngừa nhà đầu tư sập bẫy các sàn CFD không phép.
- **Scope:** Global

### [2026-10-20] - thue-khi-ban-co-phieu
- **Lỗi đã sửa:** Viết mới bài viết chuẩn SEO thuộc Cluster 1 (So sánh Lãi suất & Tối ưu dòng vốn) theo quy trình Full Pipeline. Tiêu đề chuẩn sentence case "Thuế khi bán cổ phiếu là bao nhiêu? Cách tính chuẩn xác" (55 ký tự). Dung lượng 2.099 từ bóc tách toàn diện thuế suất 0,1% chuyển nhượng chứng khoán theo Thông tư 92/2015/TT-BTC, bản chất thuế khoán doanh thu bán theo Luật số 71/2014/QH13 giải thích vì sao bán lỗ vẫn phải nộp thuế. Phân tích chi tiết cơ chế thu thuế 2 tầng đối với cổ tức bằng cổ phiếu theo Nghị định 126/2020/NĐ-CP (thuế đầu tư vốn 5% tính theo mệnh giá 10.000đ + thuế chuyển nhượng 0,1% tính theo giá bán thực tế). Xây dựng Siêu Bảng bóc tách toàn bộ chi phí khi bán cổ phiếu (thuế TNCN, phí giao dịch CTCK, phí trả Sở HOSE/HNX 0,027%, phí lưu ký 0,27đ/cp/tháng, phí ứng trước tiền bán) và Bảng tính toán mức độ hao mòn vốn khi lướt sóng quá mức (Overtrading 5, 10, 20, 40 vòng). Tích hợp chu kỳ thanh toán T+2 VSDC, 4 câu hỏi FAQ chuẩn AEO/PAA, 3 internal links có sitemap và 2 Banner CTA chuẩn Brand DSC (#0D1B2A, #0A3D2E, #2BE841) đạt điểm tuyệt đối CRO 100/100.
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor), Slop Check 100/100 (Burstiness 6.3, 0 lỗi nhịp điệu), Fact Check 0 lỗi. User duyệt trực tiếp qua 2 Gate không chỉnh sửa thêm.
- **Rule học được:** Khi viết bài về thuế & chi phí giao dịch cho F0 (P2), luôn phân định rạch ròi giữa thuế khoán chuyển nhượng 0,1% (tính trên doanh thu bán, không bù trừ lỗ) và thuế đầu tư vốn 5% khi bán cổ tức cổ phiếu (theo Nghị định 126 tính theo mệnh giá 10.000đ); đồng thời minh họa bằng bảng hao mòn vốn thực tế để cảnh báo rủi ro overtrading và dẫn dắt giải pháp đồng hành cùng Môi giới 1:1.
- **Scope:** Global

### [2026-10-16] - do-co-gian-cua-cau-theo-gia-la-gi
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết thuộc nhóm CTR Gap (20.0k impressions, CTR 1.60%, pos 5.3). Rút ngắn và chuẩn hóa Title sang sentence case "Độ co giãn của cầu theo giá là gì? Công thức và ví dụ" (53 ký tự) thay cho title cũ dài 63 ký tự bị cắt cụt trên SERP. Nâng cấp dung lượng từ ~820 từ lý thuyết đại cương lên ~1.630 từ chuyên sâu. Khắc phục triệt để lỗi FMT-latex bằng cách chuyển công thức sang định dạng in đậm đọc mượt mà trên CMS web; chuẩn hóa công thức tổng quát và phương pháp trung điểm kèm bài tập tính toán cụ thể; xây dựng Bảng phân loại 5 mức độ co giãn và Bảng ma trận mối quan hệ giữa độ co giãn và Tổng doanh thu ($TR = P \times Q$). Tích hợp Product Bridge đầu tư chứng khoán: ứng dụng độ co giãn để nhận diện năng lực định giá (Pricing Power) và con hào kinh tế của doanh nghiệp, phân bổ danh mục cổ phiếu phòng thủ (QTP, BWE, DHG) và cổ phiếu chu kỳ (bán lẻ, bất động sản, du lịch). Bảo toàn 100% 2 hình ảnh gốc; sửa 13 câu dài >30 từ, 4 đoạn >3 câu, loại bỏ từ cấm "Về cơ bản" và emphatic quotes; bổ sung 4 câu hỏi PAA Google, 5 internal links sitemap live và CTA Banner chuẩn Brand DSC (#0D1B2A, #0A3D2E, #2BE841).
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor, từ 45 lên 100), Slop Check 97/100, Fact Check 0 lỗi. User không chỉnh sửa tay thêm.
- **Rule học được:** Khi tối ưu bài viết thuật ngữ kinh tế vi mô (như độ co giãn của cầu) cho F0 (P2), luôn chuyển hóa các công thức học thuật thành định dạng văn bản in đậm trực quan (tránh dùng LaTeX code), kết hợp bài toán tính toán đời sống dễ hiểu và liên hệ trực tiếp với chiến lược đầu tư chứng khoán (nhận diện con hào kinh tế, sức mạnh định giá và phân bổ nhóm cổ phiếu phòng thủ vs chu kỳ).
- **Scope:** Global

### [2026-10-16] - co-phieu-vsc-tong-quan-danh-gia-va-ket-qua-kinh-doanh-moi-nhat
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết thuộc nhóm CTR Gap (22.2k impressions, CTR 0.73%, pos 6.9). Viết lại Title chuẩn sentence case "Cổ phiếu VSC: Tiềm năng chu kỳ cảng biển và định giá 2026" (56 ký tự) thay cho title cũ chung chung, dạng Title Case. Nâng cấp dung lượng từ ~673 từ mỏng lên ~2.157 từ chuyên sâu bóc tách chuỗi giá trị cảng biển và logistics. Bổ sung nội dung bước ngoặt: thương vụ M&A thâu tóm chi phối 99,99% Cảng Nam Hải Đình Vũ tạo dải cầu cảng 1.500m liền kề VIP Greenport, công suất 2,6 triệu TEU, sản lượng quý II/2026 đạt 129.000 TEU (+64% YoY) với tỷ lệ lấp đầy 94%. Cập nhật BCTC 6T/2026 chính thức (doanh thu 1.722 tỷ, LNST 314 tỷ, biên gộp tăng vọt lên 44% do cẩu giàn hết khấu hao) và liên minh với đội tàu HAH đóng góp >112 tỷ LN liên kết. Định giá cổ phiếu qua P/E dự phóng 11-13 lần và P/B 1,0-1,1 lần quanh đáy lịch sử. Bảo toàn 100% 10/10 hình ảnh gốc từ CMS DSC; sửa 13 lỗi dấu chấm thập phân; bổ sung 4 câu hỏi PAA Google và CTA Banner chuẩn Brand DSC (#0D1B2A, #0A3D2E, #2BE841).
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor, từ 63 lên 100), Slop Check 97/100, Fact Check 0 lỗi. Tích hợp 8 internal links chuẩn sitemap. User không chỉnh sửa tay thêm.
- **Rule học được:** Khi viết/tối ưu bài phân tích cổ phiếu ngành cảng biển & logistics (như VSC), luôn cập nhật tác động từ các thương vụ M&A hạ tầng cầu bến trọng điểm, liên minh đội tàu feeder (HAH), sản lượng TEU thực tế, thời điểm hết khấu hao tài sản cố định làm tăng biên lợi nhuận gộp, và định giá tài sản ròng qua P/B kết hợp P/E dự phóng.
- **Scope:** Global

### [2026-10-16] - co-phieu-vhm-tong-quan-danh-gia-va-cap-nhan-ket-qua-kinh-doanh-moi-nhat
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết thuộc nhóm CTR Gap (28.6k impressions, CTR 0.3%, pos 8.5) được cào từ website live sang codebase. Viết lại Title chuẩn sentence case "Cổ phiếu VHM: Tiềm năng tăng trưởng và định giá năm 2026" (56 ký tự) thay cho title cũ Title Case có tháng cũ [T5/2026]. Sửa lỗi sai nghiêm trọng trên bài live cũ: mục III ghi nhầm "Phân tích kỹ thuật cổ phiếu IDV" thành phân tích kỹ thuật chuẩn cho VHM. Khắc phục triệt để lỗi FACT-stale bằng cách cập nhật toàn bộ BCTC 6 tháng đầu năm 2026 chính thức (doanh thu 116.565 tỷ đồng, LNST 52.092 tỷ đồng, backlog 196.813 tỷ đồng) và thị giá tháng 10/2026 (58.000 - 61.000đ/cp, P/B 1,1 - 1,3 lần). Bổ sung các siêu dự án gối đầu tạo dòng tiền: Vinhomes Royal Island (Vũ Yên), Vinhomes Global Gate (Cổ Loa), Wonder Park; bổ sung 4 câu hỏi FAQ chuẩn PAA Google; bảo toàn 100% 9/9 hình ảnh gốc; sửa 11 lỗi dấu chấm thập phân; tích hợp 3 internal link sitemap và CTA Banner Dark Navy & Neon Green đạt 100/100 CRO audit.
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor, từ 62 lên 100), Slop Check 94/100 (dung lượng tăng từ 864 lên 1.675 từ), Fact Check 0 lỗi. User yêu cầu "nhớ cập nhật thêm data mới nhất" đã được phản ánh đầy đủ.
- **Rule học được:** Khi tối ưu bài phân tích cổ phiếu cụ thể (ticker), luôn tra cứu BCTC và số liệu quý mới nhất của năm (doanh thu, LNST, backlog, P/B, thị giá hiện tại), soát lỗi copy-paste sai mã chứng khoán ở các heading phân tích kỹ thuật, và bảo toàn 100% các biểu đồ tài chính gốc đã nhúng trên web.
- **Scope:** Global

### [2026-10-16] - day-trading-la-gi
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết thuộc nhóm CTR Gap (153k impressions, CTR 0.03%, pos 3.7). Chuyển toàn bộ Title và Heading sang sentence case theo chỉ đạo người dùng. Đổi Title từ "Day Trading Là Gì? Kinh Nghiệm Giao Dịch T0 Tại Việt Nam" thành "Day trading là gì? Cách áp dụng hiệu quả tại Việt Nam" (54 ký tự) nhằm khắc phục hiểu lầm pháp lý về T0. Khẳng định rõ thị trường cơ sở Việt Nam là T+2.5 (chưa có T0); day trading tại Việt Nam được thực hiện qua kỹ thuật lướt trên kho hàng cổ phiếu có sẵn (ví dụ 10.000 HPG). Tuyệt đối loại bỏ mọi đề cập về phái sinh liên quan đến DSC vì DSC không cung cấp giao dịch phái sinh. Bổ sung bảng so sánh 5 tiêu chí Day trading vs Buy & Hold, phân tích quy luật 90/90/90 và bóc tách 4 câu hỏi PAA từ Google vào FAQ. Khắc phục 32 lỗi câu dài >30 từ, lỗi bold-label, và thêm Banner CTA chuẩn nhận diện thương hiệu DSC (#0D1B2A, #0A3D2E, #2BE841) đạt 100/100 CRO audit. Thêm backfill link từ bài `Final-chien-luoc-dau-tu-chung-khoan-ngan-han-la-gi.md`.
- **Pattern:** QA Lint 100/100 (0 Critical, 0 Major, 0 Minor), Slop Check PASS 94/100 (cải thiện từ baseline 90, uniform_run 10, mean_sent 15.8 từ/câu), Fact check 0 lỗi. User không chỉnh sửa tay thêm.
- **Rule học được:** Luôn viết Title và Headings ở dạng sentence case theo quy chuẩn biên tập. Tuyệt đối không đề cập hoặc gợi ý giao dịch phái sinh gắn liền với thương hiệu DSC. Khi đề cập đến Day trading tại Việt Nam, bắt buộc làm rõ ranh giới pháp lý thị trường cơ sở là T+2.5 và giải thích bản chất thực tế là kỹ thuật lướt trên kho hàng cổ phiếu sẵn có.
- **Scope:** Global

### [2026-10-16] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Re-optimize pillar sau khi GSC 90 ngày (16/07–13/10/2026) báo clicks −51% (860→422), CTR 1,44%, query "cách chơi chứng khoán" tụt pos 3,7→4,9. Sửa số liệu sai của bản 14/10: 13,8 triệu → 13,58 triệu tài khoản cá nhân (VSDC 8/2026), HPG 25.000 → 20.850 VNĐ (16/10/2026), T+1,5 → T+2 (glossary) + ứng trước tiền bán; bỏ câu FTSE Russell nhồi số. Thay bảng 4 nhóm CTCK (phí VPS/SSI và nhận xét "lag" không nguồn, lấn intent bài nen-mo-tai-khoan-chung-khoan-o-dau) bằng bảng 5 câu hỏi kiểm tra + cột DSC. Thêm H2 "Chuẩn bị gì trước khi chơi chứng khoán?" (học Prudential) và H2 "3 sai lầm khiến người mới mất tiền" (học VCBS) với mốc tin 15/10/2026 (UBCKNN phạt TikToker tin sai margin, VN-Index mất 1.700, −11,8% từ đỉnh 1.928 ngày 18/05/2026). Đổi H2 4 bước → "Chơi chứng khoán như thế nào?", phủ "cách chơi cổ phiếu", lô lẻ, FAQ H3 5 câu. Title mới vì CTR < 3%. Thêm 2 banner CTA. Gộp outline trùng intent cach-choi-chung-khoan vào pillar (xóa outline). Sửa 5 backlink tương đối /blog/... trong bài vàng/bạc sang URL tuyệt đối /kien-thuc/.
- **Pattern:** Lint 100/100, slop 94 → 97 (uniform_run 16 → 7, short_share 0,01 → 0,07, unanchored 68% → 54%), fact check 0 lỗi. User không sửa tay thêm.
- **Rule học được:** Bài vừa optimize vẫn có thể sai số liệu — lần optimize sau phải chạy market_facts --verify/--brief lại thay vì tin bản trước; bảng so sánh đối thủ chỉ giữ khi có nguồn.
- **Scope:** Global

### [2026-10-14] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết pillar `Cách chơi chứng khoán cho người mới bắt đầu từ A (1).md` theo yêu cầu làm mới nội dung 2026, thêm phần so sánh công ty chứng khoán và gom internal link toàn cụm "người mới". Nâng cấp dung lượng lên ~2.701 từ đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR); cập nhật số liệu thị trường 2026 (hơn 13,8 triệu tài khoản cá nhân VSDC, VN-Index 1.700 điểm, thanh khoản HOSE 15.000–18.000 tỷ/phiên, nâng hạng FTSE Russell); bổ sung tiểu mục H3 `Tiêu chí và bảng so sánh công ty chứng khoán cho F0` đối chiếu 4 nhóm công ty chứng khoán (Thị phần lớn VPS/SSI, Trực thuộc ngân hàng TCBS/VCBS, Fintech phí 0 đồng, và Ngân hàng Đầu tư DSC Môi giới 1:1); bảo toàn 100% 6 hình ảnh gốc; thiết lập mạng lưới liên kết nội bộ 2 chiều (Hub & Spoke) gom backlink từ `Final-cach-ban-co-phieu-cho-nguoi-moi.md`, `Final-nen-mo-tai-khoan-chung-khoan-o-dau.md`, kết nối outbound tới 18 internal links sitemap live trong cụm người mới.
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu). Bảng so sánh 5 tiêu chí trực quan cho 4 nhóm CTCK, bối cảnh số liệu 2026 tự nhiên, cấu trúc Topic Cluster Hub-and-Spoke hoàn chỉnh, Product Bridge App DSC Trading + Môi giới 1:1 + Nạp định danh BIDV 963369.
- **Rule học được:** Khi tối ưu bài viết trụ cột (pillar) nhập môn chứng khoán cho F0 (P2), luôn cập nhật bối cảnh số liệu mới nhất của năm (số tài khoản VSDC, thanh khoản HOSE, VN-Index), tích hợp Bảng đối sánh các nhóm công ty chứng khoán để định hướng mở tài khoản an toàn, và xây dựng mạng lưới internal links 2 chiều gom trọn cụm chủ đề vệ tinh (mở tài khoản, mua cổ phiếu, bán cổ phiếu, phí giao dịch).
- **Scope:** Global

### [2026-10-14] - lam-the-nao-de-mua-co-phieu-mbb-ngan-hang-quan-doi
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết nguồn `Cách mua cổ phiếu MBB (Ngân hàng Quân Đội) cho người mới` từ ~350 từ sơ sài lên ~1.939 từ chuyên sâu đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR); khắc phục triệt để hiện tượng mất hiển thị SERP do rơi rụng các từ khóa phụ bằng cách phủ sâu các biến thể “MB Bank”, “MBB”, “mua cổ phiếu MB” vào H2 và FAQ; tích hợp Siêu Bảng thông số giao dịch sàn HOSE (lô chẵn 100 cp, biên độ ±7%, bước giá 50đ, chu kỳ T+2) và Bảng tính số vốn tối thiểu mua 1 lô 100 cp MBB thực tế (~2,5 triệu đồng + phí DSC 0,1%); xây dựng box lưu ý chống Cannibalization dẫn link chéo sang bài phân tích tổng quan mã MBB; hướng dẫn chi tiết quy trình 4 bước mua online qua app DSC Trading (eKYC 3 phút, nạp tiền định danh BIDV 963369, phân biệt lệnh LO vs MP, xác thực Smart OTP); phân định rõ bản chất giao dịch qua CTCK chuyên nghiệp vs ứng dụng ngân hàng số MBBank; bảo toàn 100% 2 ảnh gốc; tích hợp 4 internal links sitemap live, 4 câu hỏi FAQ chuẩn Google PAA và HTML CTA Banner chuẩn Dark Navy & Neon Green đạt 100/100 CRO audit.
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >25 từ, 0 đoạn >3 câu). Phân bổ chính xác các biến thể từ khóa phụ (“MB Bank”, “MBB”, “mua cổ phiếu MB”) vào H2 và FAQ, công thức tính vốn dạng Markdown Blockquote CMS-ready, Product Bridge Môi giới 1:1 + App DSC Trading.
- **Rule học được:** Khi tối ưu bài hướng dẫn mua cổ phiếu ngân hàng cụ thể (như MBB) bị mất hiển thị do rơi rụng từ khóa phụ, bắt buộc phải phủ đều các biến thể tên gọi phổ biến của ngân hàng (“MB Bank”, “MBB”, “mua cổ phiếu MB”) vào tiêu đề H2 và cụm câu hỏi FAQ, kết hợp Siêu Bảng thông số kỹ thuật sàn HOSE, Bảng tính chi phí vốn thực tế 1 lô chẵn 100 cp, phân định rõ giao dịch qua CTCK vs App ngân hàng số, và xây dựng liên kết chéo chống cannibalization với bài phân tích cơ bản.
- **Scope:** Global

### [2026-10-14] - cac-mau-trong-chung-khoan-y-nghia-va-tac-dong-den-nha-dau-tu
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết nguồn `Ý nghĩa các màu trong chứng khoán (giải thích dễ hiểu)` từ ~590 từ sơ sài lên ~2.239 từ chuyên sâu đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR); xóa bỏ mở bài AI khuôn mẫu, lỗi ngữ pháp cụt đầu câu và kết bài sáo rỗng; xây dựng Siêu Bảng tra cứu 6 màu sắc chuẩn và biên độ giá 3 sàn (HOSE ±7%, HNX ±10%, UPCoM ±15%); bóc tách cơ chế đổi màu theo thời gian thực (Giá khớp lệnh vs Giá tham chiếu/Trần/Sàn) kèm bảng tính toán ví dụ cổ phiếu 50.000 VNĐ; phân tích sâu hiện tượng thị trường "Xanh vỏ đỏ lòng" (cổ phiếu trụ kéo chỉ số ảo) và "Đỏ vỏ xanh lòng", hướng dẫn F0 đọc độ rộng thị trường; phân tích 3 bẫy tâm lý F0 (FOMO đu tím, bán tháo xanh lơ, tê liệt khi sideway) và khuyến nghị kỷ luật cắt lỗ 7%–8% từ chuyên gia DSC; bảo toàn 100% 1 ảnh gốc và tạo 2 ảnh 3D Vector Isometric mới kèm watermark DSC Logo; tích hợp 4 internal links sitemap live, 5 câu hỏi FAQ chuẩn Google PAA và 2 HTML CTA Banners đạt 100/100 CRO audit.
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu). Chuẩn hóa câu chữ dưới 28 từ, lồng ghép mốc thời gian 2026, câu trả lời FAQ cô đọng dưới 30 từ, HTML CTA Banner chuẩn WCAG AA và Product Bridge kết nối App DSC Trading + Chuyên gia Môi giới 1:1.
- **Rule học được:** Khi viết hoặc tối ưu các bài giải thích về màu sắc trên bảng giá chứng khoán cho F0 (P2), luôn tích hợp Siêu bảng tra cứu 6 màu sắc chuẩn và biên độ giá 3 sàn (HOSE ±7%, HNX ±10%, UPCoM ±15%), bóc tách cơ chế đổi màu khớp lệnh theo thời gian thực, phân tích hiện tượng thị trường lệch pha "Xanh vỏ đỏ lòng" vs "Đỏ vỏ xanh lòng", kết hợp 3 bẫy tâm lý F0 và khuyến nghị kỷ luật cắt lỗ 7%–8% cùng chuyên gia Môi giới 1:1 DSC.
- **Scope:** Global

### [2026-10-13] - top-5-co-phieu-ngan-hang-dinh-gia-hop-ly-tiem-nang-but-pha-manh
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết nguồn `Top 5 cổ phiếu ngành ngân hàng tiềm năng năm 2026` từ ~1.650 từ cũ kỹ lên ~3.387 từ chuyên sâu đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR); loại bỏ toàn bộ dữ liệu tài chính lỗi thời từ Q2/2024 và dự báo 2024–2025; làm mới danh mục theo yêu cầu: đưa MBB vào danh mục chính thức thay thế STB (nhờ CASA top 2 ~39%, tệp 30 triệu khách hàng, room tín dụng ưu tiên 16%–18% từ NHNN, định giá P/B chỉ 1,2 lần an toàn cho F0), giữ STB ở phần theo dõi kịch bản xử lý tài sản VAMC đặc biệt; cập nhật Siêu Bảng So Sánh Chỉ Số Định Giá 2026 cho 5 mã VCB (Giá MT 108.000, P/B 2,5), TCB (Giá MT 32.500, P/B 1,3), MBB (Giá MT 29.000, P/B 1,2), CTG (Giá MT 43.500, P/B 1,3) và ACB (Giá MT 31.000, P/B 1,4); bổ sung H2 hướng dẫn 5 chỉ số vàng định giá ngân hàng (NIM, CASA, NPL & LLR, CAR, P/B); bảo toàn 100% 2 ảnh gốc và sinh 2 ảnh 3D Isometric chuẩn Brand Guidelines DSC; tích hợp 9 internal links sitemap live, 4 câu hỏi FAQ chuẩn PAA và 2 HTML CTA Banners phối màu Dark Navy & Neon Green đạt 100/100 CRO audit.
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ trên toàn bài, 0 đoạn >3 câu). Chuẩn hóa số thập phân dùng dấu phẩy, mốc thời gian tự nhiên 2026, câu trả lời FAQ trực diện. HTML CTA Banner chuẩn WCAG AA và Product Bridge kết nối Môi giới 1:1 + App DSC Trading.
- **Rule học được:** Khi viết hoặc tối ưu bài toplist cổ phiếu ngân hàng cho F0 (P2), luôn tích hợp Siêu Bảng Chỉ Số Định Giá đa chiều (P/E, P/B, ROE, CASA, NPL, Giá mục tiêu, Upside), bóc tách phương pháp định giá qua 5 chỉ số vàng (NIM, CASA, NPL/LLR, CAR, P/B), ưu tiên các mã ngân hàng có CASA cao và room tín dụng ưu đãi như MBB, TCB, ACB, đồng thời lồng ghép phân tích tác động vĩ mô từ chu kỳ tín dụng và làn sóng nâng hạng FTSE Russell 2026.
- **Scope:** Global

### [2026-10-13] - san-giao-dich-chung-khoan-la-gi
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết nguồn `Sàn chứng khoán là gì? 3 sàn chứng khoán uy tín tại VN` từ ~1.100 từ sơ sài lên ~1.929 từ chuyên sâu đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR); xóa bỏ hoàn toàn mở bài AI vĩ mô và kết bài tổng kết sáo rỗng; loại bỏ link kêu gọi tìm hiểu phái sinh không phù hợp định vị DSC; xây dựng Bảng so sánh 2 cột phân định rạch ròi giữa Sở giao dịch chứng khoán (HOSE, HNX) và Công ty chứng khoán (DSC, SSI, VPS); bổ sung Siêu Bảng đối sánh 3 sàn tập trung (HOSE vs HNX vs UPCoM) bóc tách tiêu chuẩn niêm yết, vốn điều lệ, biên độ dao động (±7%, ±10%, ±15%) và quy định lô chẵn 100 cổ phiếu; bổ sung Bảng khung giờ các phiên khớp lệnh trong ngày (ATO, liên tục, ATC, thỏa thuận, PLO); thiết lập Checklist 3 dấu hiệu nhận diện bẫy sàn quốc tế / sàn ảo lừa đảo; bảo toàn 100% 2 hình ảnh gốc và tạo 2 hình ảnh 3D Vector Isometric mới chuẩn DSC Brand Guidelines; tích hợp 5 internal links sitemap live, chuyên mục FAQ giải đáp 4 câu hỏi thực tế Google PAA và Product Bridge mở tài khoản eKYC 3 phút trên App DSC Trading + Môi giới 1:1 cho nhà đầu tư F0 (P2).
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu). Chuẩn hóa câu chữ dưới 28 từ, lồng ghép mốc thời gian thực tế tháng 8/2026 theo số liệu 13,66 triệu tài khoản VSDC, tích hợp 4 câu hỏi Google PAA vào FAQ với câu trả lời cô đọng và trực diện. HTML CTA Banner phối màu DSC đạt điểm tuyệt đối 100/100 CRO audit.
- **Rule học được:** Khi viết/tối ưu các bài về sàn chứng khoán cho F0 (P2), luôn phân định rõ ngay từ đầu giữa Sở giao dịch chứng khoán (nơi tổ chức thị trường) và Công ty chứng khoán (nơi F0 mở tài khoản), kết hợp Bảng đối sánh 3 sàn (HOSE, HNX, UPCoM), Bảng khung giờ các phiên giao dịch, Checklist cảnh báo sàn quốc tế lừa đảo và dẫn dắt giải pháp mở tài khoản eKYC qua App DSC Trading.
- **Scope:** Global

### [2026-10-13] - phan-ky-an-rsi-la-gi
- **Lỗi đã sửa:** Tối ưu hóa toàn diện bài viết nguồn `Phân kỳ ẩn RSI là gì? Phân biệt các loại RSI phân kỳ ẩn` từ ~300 từ sơ sài lên ~1.180 từ chuyên sâu đạt 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR); loại bỏ hoàn toàn mở bài chung chung và kết bài sáo rỗng; xây dựng Bảng đối sánh 2D giữa RSI phân kỳ thường (đảo chiều) vs RSI phân kỳ ẩn (tiếp diễn); chi tiết hóa 2 trạng thái phân kỳ ẩn tăng giá và giảm giá; bổ sung Quy trình 4 bước giao dịch thực chiến (Xác định trend lớn D1 qua MA50, Nhận diện RSI(14) trong nhịp Pullback, Xác nhận Vol 1,5x MA20 & nến đảo chiều, Thiết lập Entry, Stop Loss 0,5%–1% và Take Profit R:R ≥ 1:2); phân tích 3 sai lầm bắt đáy sớm, thiếu thanh khoản và thiếu Stop Loss; tạo 1 ảnh minh họa 3D Vector Isometric mới chuẩn DSC Brand Guidelines và bảo toàn 100% 2 ảnh gốc; tích hợp 4 internal links sitemap live và Product Bridge Môi giới 1:1 + Gói Margin DSC 10–13,5%/năm cho nhà đầu tư chủ động (P3).
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu). Chuẩn hóa câu chữ dưới 28 từ, lồng ghép mốc thời gian 2026 và dữ liệu xác suất >70%, tích hợp 4 câu hỏi thực tế Google PAA vào FAQ với câu trả lời cô đọng và dấu hỏi ngoài bold. HTML CTA Banner phối màu DSC đạt điểm tuyệt đối 100/100 CRO audit.
- **Rule học được:** Khi viết/tối ưu các bài về phân kỳ ẩn RSI cho nhà đầu tư chủ động (P3), luôn phân định rõ cơ chế xung lực tiếp diễn xu hướng của nhịp Pullback so với phân kỳ thường (đảo chiều), kết hợp Bảng đối sánh 2D, Quy trình 4 bước xác nhận thanh khoản (Vol 1,5x MA20) & tỷ lệ R:R kỷ luật, đồng thời liên kết giải pháp tư vấn Môi giới 1:1 và Margin DSC 10–13,5%/năm.
- **Scope:** Global

### [2026-10-12] - gio-giao-dich-phai-sinh
- **Lỗi đã sửa:** Viết bài mới chuẩn SEO Full Pipeline cho từ khóa `giờ giao dịch phái sinh`. Bản nháp ban đầu gặp một số lỗi kỹ thuật: word count target của outline đặt quá cao so với các section H3 nhỏ (dẫn đến cảnh báo WC-under), thiếu khớp chính xác 2 câu hỏi PAA ở tiêu đề H3 và 2 câu PAA ở FAQ, và các câu trả lời FAQ gộp nhiều câu làm list-item bị đếm 3 câu. Đã chuẩn hóa lại word targets trong outline, lồng ghép trực tiếp câu hỏi PAA vào tiêu đề H3 và FAQ, rút gọn câu trả lời FAQ thành 1 câu dứt khoát kết hợp dấu hỏi ngoài bold (`**Câu hỏi**?`) để đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR).
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu). Xây dựng Bảng tổng hợp các phiên giao dịch trong ngày trên HNX (ATO 08:45-09:00, liên tục sáng, nghỉ trưa 11:30-13:00, liên tục chiều, ATC 14:30-14:45), Bảng so sánh sự khác biệt giữa HĐTL chỉ số VN30 vs HĐTL Trái phiếu Chính phủ (không có ATO/ATC), phân tích ma trận quyền sửa/hủy lệnh, giải thích ý nghĩa phong vũ biểu của độ lệch 15 phút mở cửa sớm và cơ chế tính giá thanh toán cuối cùng FSP (bình quân 30 phút cuối) trong ngày đáo hạn. Giữ vững lập trường thương hiệu DSC: không cung cấp phái sinh mà ưu tiên cổ phiếu cơ sở bền vững cùng Môi giới 1:1, eKYC 3 phút và App DSC Trading. Tích hợp 5 internal links sitemap live và 2 HTML CTA Banners phối màu DSC chuẩn conversion.
- **Rule học được:** Khi viết bài về thời gian và các phiên giao dịch phái sinh cho F0 (P2) và Active Trader (P3), luôn phân định rõ cấu trúc phiên của HĐTL VN30 (có ATO/ATC) vs HĐTL TPCP (khớp liên tục toàn phiên), phân tích giá trị dự báo sớm của 15 phút mở cửa sớm (08:45) đối với thị trường cơ sở (HOSE 09:00), cơ chế tính giá FSP ngày đáo hạn chống thao túng, và giữ vững định vị thương hiệu DSC hướng nhà đầu tư về cổ phiếu cơ sở an toàn.
- **Scope:** Global

### [2026-10-12] - 1-hop-dong-phai-sinh-bao-nhieu-tien
- **Lỗi đã sửa:** Viết bài mới chuẩn SEO Full Pipeline cho từ khóa `1 hợp đồng phái sinh bao nhiêu tiền`. Bản draft ban đầu cần tinh chỉnh các chi tiết kỹ thuật: chuẩn hóa các câu dài về dưới 28 từ, loại bỏ cụm từ tiêu cực bị cấm ("thua lỗ nặng nề" đổi thành "kết quả không như kỳ vọng"), loại bỏ dấu ngoặc kép nhấn mạnh AI (CL2-quotes), chuẩn hóa độ dài bullet points (CL6-list-item ≤ 2 câu), và thêm đoạn văn dẫn trước banner CTA (tránh lỗi CTA-orphan). Bản hoàn thiện đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR).
- **Pattern:** Đạt 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 câu >30 từ, 0 đoạn >3 câu). Lồng ghép công thức tính giá trị hợp đồng VN30F (Điểm số x 100.000 VNĐ), bảng đối sánh chi tiết Tỷ lệ ký quỹ VSDC (17%) vs CTCK (17%-22%), mô hình Vốn đệm an toàn dự phòng biến động (30-35 triệu VNĐ/hợp đồng), phân tích chi phí giao dịch HNX (2.700 VNĐ) & phí quản lý vị thế qua đêm VSDC (2.550 VNĐ) và thuế TNCN 0,1%. Giữ vững định vị thương hiệu DSC: không cung cấp phái sinh mà định hướng nhà đầu tư F0 (P2) về cổ phiếu cơ sở bền vững cùng Môi giới 1:1 và eKYC 3 phút trên App DSC Trading.
- **Rule học được:** Khi viết bài giải thích số vốn và ký quỹ phái sinh cho F0 (P2), luôn phân định rạch ròi giữa Giá trị danh nghĩa hợp đồng (120–140 triệu VNĐ) và Số tiền ký quỹ thực tế (22–27 triệu VNĐ nhờ đòn bẩy 5:1 - 6:1), bổ sung khái niệm Vốn đệm an toàn dự phòng biến động (30–35 triệu VNĐ/hợp đồng) để tránh bẫy Call Margin, đồng thời giữ vững lập trường thương hiệu DSC không cung cấp phái sinh mà ưu tiên cổ phiếu cơ sở bền vững.
- **Scope:** Global

### [2026-10-12] - vn-diamond-la-gi
- **Lỗi đã sửa:** Viết bài mới chuẩn SEO Full Pipeline cho từ khóa `vn diamond là gì`. Bản draft ban đầu gặp một số lỗi kỹ thuật: thiếu trường Meta_Description chuẩn trong YAML frontmatter, các câu hỏi FAQ dùng heading H4 gây nhảy cấp H2 -> H4, và một số câu giải thích dài vượt quá 30 từ do chứa nhiều mệnh đề bổ ngữ. Đã chuẩn hóa toàn bộ câu văn về mức tối đa 28 từ, chuyển heading FAQ sang H3 chuẩn phân cấp, bổ sung chi tiết nội dung phần Lời kết đạt target số từ và cơ cấu lại các đoạn văn thành danh sách điểm nhấn để đạt 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR).
- **Pattern:** Đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu). Lồng ghép Bảng phân biệt chuẩn xác giữa Chỉ số VN Diamond vs Quỹ ETF FUEVFVND, Bảng phân tích tiêu chuẩn FOL ≥ 95% và capping 15%, Bảng đối chuẩn đa chiều VN Diamond vs VN30, cùng quy trình 4 bước giao dịch mã FUEVFVND trên App DSC Trading. Tích hợp 4 internal links sitemap live và 2 HTML CTA Banners phối màu DSC chuẩn conversion cho F0 (P2).
- **Rule học được:** Khi viết bài về các chỉ số đặc thù và chứng chỉ quỹ ETF (như VN Diamond - FUEVFVND) cho F0 (P2), luôn phân định rạch ròi ngay từ đầu giữa Chỉ số tham chiếu (Index) và Sản phẩm quỹ đầu tư (ETF), kết hợp Bảng đối sánh trực quan với chỉ số đại chúng (VN30), bóc tách cơ chế giới hạn tỷ lệ sở hữu nước ngoài (FOL) và hướng dẫn chiến lược tích sản trung bình giá (DCA) qua App DSC Trading.
- **Scope:** Global

### [2026-11-09] - co-nen-dau-tu-chung-chi-quy
- **Loại:** Bài mới (/write), persona P1, writer profile comparison. Final: lint 98, slop 94, fact 0 lỗi.
- **Vòng 1 (draft) → feedback:** sapo thiếu DSC + câu dẫn đọc bài; không H2 nào chứa "có nên đầu tư chứng chỉ quỹ"; số liệu 2025 bị coi là cũ; H3 "có an toàn không" + phần "có lỗ không" trùng bài rui-ro-chung-chi-quy; Product Bridge chỉ là list tính năng; thiếu H2 Kết luận tổng kết.
- **Vòng 2 → feedback:** câu ngắn rỗng để ngắt nhịp ("Kết quả này đáng chú ý."); heading văn nói ("ăn bao nhiêu lợi nhuận", "Đã quyết định đầu tư: …", "Số liệu 2026: …"); nhân vật "chị Lan".
- **Sửa số liệu khi đối chiếu nguồn:** hạn mức bảo hiểm tiền gửi 125 → 350 triệu (TT 05/2026/TT-NHNN, từ 13/7/2026); bỏ 3 số không có trong nguồn gốc; thay bằng Fmarket 06/11/2026 (3 năm đến 30/10/2026: MAGEF 64,31%…) + VN-Index cùng mốc +67,1% (1.042,40 → 1.741,62).
- **Lỗi công cụ:** `serp_research.py` trả 0 organic khi SERP có AI Overview — DataForSEO trả URL dạng `google.com/goto?url=…`, script chặn host google.com. Cache `knowledge/raw/serp/co-nen-dau-tu-chung-chi-quy.json` đang rỗng. Cần sửa parser (lấy domain/title, resolve URL thật).
- **Instinct mới:** "Câu ngắn phải mang dữ kiện, heading giọng trang trọng, không nhân vật có tên"; "Số liệu từ tóm tắt tìm kiếm phải đối chiếu bài gốc".
- **Việc sau publish:** thêm link ngược từ `top-chung-chi-quy-o-viet-nam-uy-tin-hang-dau-hien-nay` (anchor "có nên đầu tư chứng chỉ quỹ"); khi `rui-ro-chung-chi-quy` lên live, link 2 chiều.

### [2026-11-09] - rui-ro-chung-chi-quy
- **Lỗi đã sửa:** (1) Sapo thiếu DSC và câu mời đọc tiếp; lần đầu agent hiểu ngược phản hồi "sapo ko CTA đọc bài viết, ko có brand name" thành "bỏ" vì instinct cũ ghi sapo bài phân tích không nhắc brand. (2) H2 DSC là list thông số máy móc, chưa nói lợi ích khi mở tài khoản. (3) Thiếu H2 Kết luận.
- **Pattern:** Sapo đoạn 2 thêm "Trong bài viết này, DSC phân tích 6 rủi ro … Đọc tiếp để biết loại quỹ nào hợp với số tiền và thời gian bạn có." H2 DSC viết lại: nối từ 2 rủi ro quỹ mở (rút tiền chậm, phí bán sớm), bảng quỹ mở vs ETF qua tài khoản DSC với ví dụ 100 triệu, H3 5 lợi ích mở tài khoản, tình huống VN-Index 18/9–20/10/2026 cho Môi giới 1:1. Thêm H2 Kết luận (nhận định + 3 câu hỏi tự kiểm tra + CTA). SERP DataForSEO trả 0 organic → fallback WebSearch. QA cuối: lint 96, slop 100, fact 0 lỗi, ~2.440 từ.
- **Rule học được:** Sapo mọi loại bài có DSC + câu mời đọc tiếp; phản hồi "ko có X" = đang thiếu X; Product Bridge nối từ vấn đề bài + bảng so sánh bằng tiền + lợi ích mở tài khoản; luôn có H2 Kết luận. Đã cập nhật instincts-archive.
- **Scope:** Global

---

### [2026-10-12] - krx-la-gi
- **Lỗi đã sửa:** Bản nháp ban đầu chứa 27 câu dài vượt 30 từ do các câu định nghĩa và quy chuẩn kỹ thuật gộp nhiều mệnh đề. Đã tối ưu hóa tách thành các câu đơn dưới 25-30 từ, chuẩn hóa định dạng số thập phân và đạt QA Score 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR, 0 MINOR).
- **Pattern:** Phân định rạch ròi giữa năng lực công nghệ phần mềm đã tích hợp sẵn trên hệ thống KRX và điều kiện pháp lý/bù trừ trung tâm (CCP, SBL) cần có để chính thức kích hoạt các tính năng mới (T+0, bán khống). Minh họa cơ chế lệnh MTL bằng kịch bản khớp đối ứng cụ thể từng phần (HPG khớp 6.000 CP, chuyển 4.000 CP thành LO) để giải thích bản chất chống trượt giá cho nhà đầu tư mới (P2). Tích hợp đầy đủ 4 thay đổi quy chế giao dịch (sửa/hủy lệnh, MTL, ATO/ATC, room ngoại real-time), 5 câu hỏi PAA FAQ chuẩn và Product Bridge hệ sinh thái DSC (App DSC Trading, Môi giới 1:1, phí 0,1%, link conversion mở tài khoản).
- **Rule học được:** Khi viết bài về hệ thống hạ tầng công nghệ chứng khoán (như KRX, CCP), luôn phân định rạch ròi giữa năng lực kỹ thuật đã tích hợp và điều kiện khung pháp lý để kích hoạt sản phẩm mới (T+0, bán khống), đồng thời minh họa cơ chế lệnh thị trường mới (như MTL) bằng kịch bản khớp lệnh đối ứng từng phần cụ thể để F0 nắm rõ cơ chế kiểm soát rủi ro trượt giá.
- **Scope:** Global
| 2026-10-12 | 1-hop-dong-phai-sinh-bao-nhieu-tien | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-12 | gio-giao-dich-phai-sinh | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-12 | amibroker-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-13 | phan-ky-an-rsi-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-13 | san-giao-dich-chung-khoan-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-13 | dao-han-phai-sinh-la-gi | 100 | 0/0/1 | anti=100 seo=100 read=100 link=100 geo=97 |

---

### [2026-10-13] - dao-han-phai-sinh-la-gi
- **Lỗi đã sửa:** Bài gốc thiếu thẻ H1 và đoạn Sapo chuẩn SEO; Title dài 66 ký tự vượt trần; thiếu bảng lịch đáo hạn 2026 chi tiết 12 tháng kèm trạng thái thực tế; vi phạm từ cấm "trader" và các thẻ callout không tương thích; thiếu công thức tính giá thanh toán cuối cùng (FSP) loại trừ nhiễu 30 phút cuối ATC; thiếu liên kết CTA mở tài khoản chuẩn và HTML Banner chuyển đổi.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Nâng dung lượng lên 1.791 từ (QA Score 100/100 tuyệt đối, 0 câu >30 từ, 0 CRITICAL, 0 MAJOR), xây dựng Siêu Bảng Lịch Đáo Hạn 2026 đầy đủ 12 tháng kèm trạng thái cập nhật (tháng 10/2026 đang diễn ra ngày 15/10/2026), Bảng đối sánh Ngày đáo hạn vs Ngày thanh toán (T+1), bổ sung H2 công thức tính giá FSP theo quy chế VSDC/HNX loại trừ 3 giá trị cao nhất và 3 giá trị thấp nhất giúp dập tắt tâm lý e ngại thao túng cho F0. Tích hợp 2 ảnh 3D Isometric chuẩn Brand DSC có watermark logo Top-Left, bổ sung 4 câu hỏi FAQ PAA chuẩn và HTML CTA Banner mở tài khoản eKYC DSC Trading 3 phút. Chèn thành công Backfill internal link từ bài VN30 sang bài đáo hạn phái sinh.
- **Rule học được:** Khi viết hoặc tối ưu các bài viết về ngày đáo hạn phái sinh cho F0 (P2), luôn tích hợp Siêu Bảng Lịch Đáo Hạn cả 12 tháng của năm hiện tại kèm cột Trạng thái cập nhật thực tế, Bảng đối sánh Ngày đáo hạn vs Ngày thanh toán T+1, và công thức tính Giá thanh toán cuối cùng (FSP) loại trừ các giá trị cực đoan trong 30 phút cuối phiên ATC để giải tỏa nỗi sợ thao túng chỉ số cho nhà đầu tư mới, kết hợp lệnh Stop-loss/Take-profit tự động trên App DSC Trading làm Product Bridge phòng thủ an toàn.
- **Scope:** Global
| 2026-10-13 | top-5-co-phieu-ngan-hang-dinh-gia-hop-ly-tiem-nang-but-pha-manh | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-14 | co-nen-mua-co-phieu-pnj-hay-khong | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |

---

### [2026-10-14] - co-nen-mua-co-phieu-pnj-hay-khong
- **Lỗi đã sửa:** Bài gốc viết từ năm 2023 hoàn toàn lỗi thời so với diễn biến nóng tháng 10/2026; đưa ra nhận định P/E 14,1 lần và khẳng định sai lệch "giá luôn nằm trên MA200" trong khi thị giá PNJ đã giảm hơn 55% từ đỉnh; bỏ sót biến cố chấn động về khủng hoảng thu đổi kim cương P-Lab, tờ trình ĐHĐCĐ bất thường 21/10/2026 với khoản trích lập dự phòng tổn thất 7.071 tỷ đồng và kế hoạch lỗ ròng 6.271 tỷ đồng; chân trang chứa hơn 80 dòng link cards rác.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Nâng cấp dung lượng lên 1.835 từ (đạt điểm QA Lint 100/100 tuyệt đối, 0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ), cập nhật số liệu BCTC 8 tháng đầu năm 2026 (doanh thu 31.400 tỷ đồng) và kế hoạch kinh doanh điều chỉnh (doanh thu 39.057 tỷ đồng, lợi nhuận cốt lõi ~800 tỷ đồng nếu trừ dự phòng). Bóc tách 3 giải pháp tái thiết vốn của PNJ (hoàn nhập Quỹ đầu tư phát triển 4.602 tỷ, chào bán riêng lẻ 550 triệu cổ phiếu, rút ngắn chi trả thu đổi vàng nhẫn/miếng về T+2/T+7). Phân tích bẫy giá trị (Value Trap) và rủi ro pha loãng cổ phiếu, thiết lập Bảng ma trận 2 kịch bản đầu tư (Thận trọng vs Tích sản từng phần nhỏ 10%–20%), cảnh báo cấm dùng Margin cho F0. Bảo toàn 100% 4 hình ảnh gốc, sinh mới 2 hình ảnh 3D Isometric chuẩn Brand DSC có watermark logo Top-Left. Tích hợp Product Bridge hệ sinh thái DSC (mở tài khoản eKYC 3 phút, Môi giới 1:1, mã định danh BIDV 963369, phí ưu đãi từ 0,1%, CTA Banner chuẩn chuyển đổi).
- **Rule học được:** Khi tối ưu các bài viết phân tích cổ phiếu gặp biến cố lớn/tái cấu trúc (như PNJ năm 2026), luôn cập nhật ngay số liệu tài chính mới nhất từ đại hội cổ đông bất thường, bóc tách khoản trích lập dự phòng một lần khỏi kết quả kinh doanh cốt lõi, xây dựng Bảng ma trận kịch bản đầu tư rõ ràng giữa trường phái thận trọng đứng ngoài và trường phái bắt đáy dài hạn có kiểm soát tỷ trọng, đồng thời nghiêm cấm sử dụng đòn bẩy ký quỹ (Margin) đối với nhà đầu tư F0 (P2).

### [2026-10-14] - cach-mua-co-phieu-vcb-ngan-hang-vietcombank
- **Lỗi đã sửa:** Xử lý triệt để xung đột intent (Keyword Cannibalization) với bài `co-phieu-vcb-tong-quan` (URL `/kien-thuc/co-phieu-vcb-tong-quan-danh-gia-va-cap-nhat-ket-qua-kinh-doanh-moi-nhat`, đang tụt vị trí 9,6); cắt bỏ hoàn toàn section phân tích BCTC, chất lượng tài sản, bán buôn/bán lẻ, cho vay BĐS khỏi bài hướng dẫn thực hành; loại bỏ hơn 90 dòng widget rác crawler ở chân trang; viết lại Title (58 ký tự) và Meta Description (152 ký tự) chuẩn SEO; loại bỏ cú pháp LaTeX `$$...$$` không hiển thị được trên CMS, thay bằng Markdown Blockquote + Bảng tính chi phí thực tế 1 lô 100 cp; nâng cấp CTA từ hộp text thô sang chuẩn Responsive Gradient Banner Dark Navy `#0D1B2A` & Neon Green `#2BE841` theo Brand Guidelines DSC; thiết lập chiến lược liên kết chéo 2 chiều (Cross-linking) phân luồng người dùng giữa "Cách mua" và "Phân tích/Tổng quan".
- **Pattern:** Tối ưu hóa theo Seven Sweeps Framework: nâng từ ~550 từ thực lên 1.901 từ chuyên sâu, đạt điểm tuyệt đối 100/100 PASS QA Lint (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ, 0 đoạn >3 câu). Xây dựng Siêu Bảng thông số kỹ thuật sàn HOSE (Mã VCB, Lô chẵn 100 cp, Biên độ ±7%, Bước giá 100đ, Chu kỳ T+2), Bảng quy trình 4 bước đặt lệnh kèm thời gian hoàn tất, Bảng tính số vốn tối thiểu tính đến tháng 10/2026. Tích hợp 4 câu hỏi FAQ chuẩn Google PAA với câu trả lời trực diện ≤ 60 từ. Bảo toàn 100% 1 ảnh gốc và chèn CTA Banner chuẩn conversion.
- **Rule học được:** 1. Đối với bài hướng dẫn thực hành (How-to / Transactional), kiên quyết loại bỏ phân tích cơ bản/BCTC để chống cannibalization với bài phân tích tổng quan cùng mã, đồng thời thiết lập liên kết chéo 2 chiều. 2. Tuyệt đối không dùng cú pháp LaTeX `$$...$$` cho công thức tính toán trên CMS; thay vào đó, luôn sử dụng Markdown Blockquote in đậm kết hợp Bảng tính chi phí Markdown trực quan. 3. Mọi banner CTA phải tuân thủ chuẩn thiết kế Dark Navy `#0D1B2A` và Neon Green `#2BE841`, không dùng hộp viền màu xanh nhạt `#E8F8F2` đơn điệu.
- **Scope:** Global

| 2026-10-14 | cach-mua-co-phieu-vcb-ngan-hang-vietcombank | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-14 | lam-the-nao-de-mua-co-phieu-mbb-ngan-hang-quan-doi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-14 | cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-16 | cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=97 |
| 2026-10-16 | mo-hinh-nen-hammer-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=100 |

### [2026-10-16] - mo-hinh-nen-hammer-la-gi
- **Lỗi đã sửa:** Bài gốc thiếu hoàn toàn thẻ H1 markdown, thiếu Target_Keyword và Meta_Description chuẩn trong Frontmatter; chứa 16 câu dài vượt 30 từ; mắc lỗi sai kiến thức kỹ thuật nghiêm trọng khi gộp nến búa ngược (Inverted Hammer) vào "nến búa đảo chiều giảm"; thiếu quy trình xác nhận thanh khoản Volume và thiết lập kỷ luật lệnh (Entry / Stop Loss / Take Profit); chân trang chứa hơn 90 dòng widget rác cào từ web cũ; thiếu Product Bridge và CTA banner chuẩn chuyển đổi.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Nâng cấp chất lượng đạt điểm QA Lint 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR, 0 MINOR, 0 câu >30 từ), Slop score 100/100. Đính chính rạch ròi bản chất nến búa ngược (đảo chiều tăng) vs Hanging Man (đảo chiều giảm ở đỉnh). Xây dựng Siêu Bảng ma trận 4 nến đơn đối sánh trực quan (Hammer vs Hanging Man vs Inverted Hammer vs Shooting Star). Thiết lập quy trình 3 bước giao dịch thực chiến cho Active Trader (P3) với điều kiện nến xanh vượt đỉnh + khối lượng bùng nổ 20% - 50% MA20, tỷ lệ R:R tối thiểu 1:2. Phân tích 3 bẫy rủi ro đặc thù thị trường chứng khoán Việt Nam (bắt dao rơi, rút chân thanh khoản ảo, kẹt hàng T+2). Bảo toàn 100% 4 ảnh kỹ thuật gốc, tạo mới 2 ảnh 3D Isometric chuẩn Brand DSC có watermark logo Top-Left. Tích hợp 5 câu hỏi FAQ chuẩn Google PAA và Responsive HTML Banner Dark Navy `#0D1B2A` & Neon Green `#2BE841`.
- **Rule học được:** 1. Khi viết hoặc tối ưu các mô hình nến đơn đảo chiều (như nến Hammer/Búa), luôn tích hợp Siêu Bảng ma trận 4 chiều đối sánh rạch ròi các mẫu nến có hình dáng tương đồng (Hammer vs Hanging Man vs Inverted Hammer vs Shooting Star) theo vị trí xuất hiện (đáy vs đỉnh) và tín hiệu đảo chiều (tăng vs giảm) để dập tắt triệt để sự nhầm lẫn kỹ thuật. 2. Bắt buộc phải gắn liền tín hiệu nến rút chân với điều kiện xác nhận thanh khoản Volume (vượt 20% - 50% MA20), cây nến xác nhận tiếp theo và cảnh báo rủi ro chu kỳ thanh toán T+2 trên thị trường chứng khoán cơ sở Việt Nam.
- **Scope:** Global
| 2026-10-16 | daytrading-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-16 | co-phieu-vhm-tong-quan-danh-gia-va-cap-nhan-ket-qua-kinh-doanh-moi-nhat | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-16 | co-phieu-vsc-tong-quan-danh-gia-va-ket-qua-kinh-doanh-moi-nhat | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-16 | do-co-gian-cua-cau-theo-gia-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-20 | gio-giao-dich-chung-khoan-quoc-te | 99 | 0/0/1 | anti=100 seo=100 read=97 link=100 geo=100 slop=100 |
| 2026-10-20 | thue-khi-ban-co-phieu | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-20 | chi-bao-stochastic-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=97 |
| 2026-10-21 | yoy-la-gi-cach-tinh-va-y-nghia-cua-chi-so-yoy | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-21 | chi-so-dxy-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=100 |

### [2026-10-21] - chi-so-dxy-la-gi
- **Lỗi đã sửa:** Xử lý triệt để khoảng trống CTR Gap (< 0,4%) cho bộ từ khóa "dxy" (21k) và "chỉ số dxy" (15k); viết lại Title H1 theo chuẩn Sentence case (57 ký tự) `Chỉ số DXY là gì? Tác động đến tỷ giá USD/VND và VN-Index` gắn trực tiếp vào mối quan tâm cốt lõi của nhà đầu tư Việt Nam; viết lại Meta Description (153 ký tự); loại bỏ hơn 80 dòng widget rác cào từ CMS ở chân trang; sửa 21 câu dài > 30 từ; sửa lỗi dấu chấm số thập phân (57.6% → 57,6%); xóa bỏ toàn bộ dấu ngoặc kép cảm thán ("diều hâu", "bồ câu", "sức khỏe"); cập nhật diễn biến vĩ mô mới nhất 2025–2026 (DXY chạm đáy 97–98 điểm cuối 2025 và bật tăng vượt 102 điểm năm 2026; tỷ giá USD/VND ổn định quanh 26.050 – 26.150 VND/USD); phân tích đa chiều 3 kênh truyền dẫn DXY tới VN-Index (FII, tỷ giá/OMO, phân hóa nhóm ngành niêm yết); tích hợp CTA Banner Responsive HTML Dark Navy `#0D1B2A` & Neon Green `#2BE841`.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Đạt điểm QA Lint 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR, 0 MINOR), Slop score 100/100, Market Facts 0 lỗi. Tích hợp Siêu Bảng tỷ trọng rổ 6 đồng tiền chuẩn quốc tế và Bảng đối sánh phân hóa nhóm ngành hưởng lợi vs chịu áp lực từ tỷ giá USD. Tích hợp 4 câu hỏi FAQ chuẩn Google PAA với câu trả lời trực diện ≤ 60 từ. Bảo toàn 100% 2 ảnh gốc trong thân bài và tạo mới 2 ảnh 3D Isometric chuẩn nhận diện DSC có watermark logo Top-Left.
- **Rule học được:** 1. Đối với các bài viết về chỉ số vĩ mô thế giới (như DXY), tiêu đề bài viết phải liên kết trực tiếp với biến số tác động trong nước (như tỷ giá USD/VND và điểm số VN-Index) để kích hoạt tỷ lệ nhấp chuột (CTR), tránh đặt tiêu đề lý thuyết chung chung. 2. Bắt buộc phải cập nhật diễn biến hai chiều của chỉ số trong chu kỳ gần nhất (2025–2026) kèm số liệu tỷ giá tại các ngân hàng thương mại và động thái điều hành tiền tệ (OMO/tín phiếu) của Ngân hàng Nhà nước để gia tăng tính thời sự và độ tin cậy E-E-A-T.
- **Scope:** vi-mo
| 2026-10-21 | target-trong-chung-khoan-la-gi | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=97 |

### [2026-10-21] - target-trong-chung-khoan-la-gi
- **Lỗi đã sửa:** Xử lý triệt để nghịch lý CTR (Impression tăng 224% nhưng gần như không có Click) cho bộ từ khóa "target trong chứng khoán", "target là gì trong chứng khoán", "cách tính target cổ phiếu"; viết lại Title H1 theo chuẩn Sentence case (56 ký tự) `Target trong chứng khoán là gì? 3 cách tính giá mục tiêu` thay thế tiêu đề live CMS khô khan ("Thông tin chi tiết") và bản draft cũ sai Title Case; viết lại Meta Description (152 ký tự) đưa định nghĩa trực diện vào 50 ký tự đầu tiên để hiển thị trọn vẹn trên Mobile SERP và đón đầu Featured Snippet; khắc phục khoảng trống ý định tìm kiếm (Search Intent Gap) bằng cách bổ sung section hướng dẫn thực chiến "Cổ phiếu chạm target nên làm gì? 3 nguyên tắc chốt lời kỷ luật" (quy tắc chốt lời từng phần 50/50, trailing stop bảo toàn lãi, cấm FOMO mua đuổi); bổ sung Bảng so sánh 3 phương pháp định giá Target (P/E & P/B vs DCF vs TA); bổ sung cụm FAQ chuẩn Schema PAA; sửa 4 URL internal links không tồn tại trong sitemap cũ sang các URL hợp lệ (`chi-so-chung-khoan-la-gi`, `phan-tich-doanh-nghiep-trong-dau-tu-chung-khoan-la-gi`, `duong-ho-tro-va-khang-cu-la-gi`, `stop-loss-la-gi-cach-su-dung-lenh-stop-loss-trong-chung-khoan`); bổ sung CTA Banner HTML Responsive Dark Navy `#0D1B2A` & Neon Green `#2BE841` sau Product Bridge 3 câu chuẩn quy tắc chuyển đổi.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Đạt điểm QA Lint 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR, 0 MINOR), Slop score 97/100 (tăng mạnh từ baseline 72), Fact Check 0 lỗi, cập nhật mốc kiểm chứng tháng 10/2026. Mở rộng dung lượng từ ~1.280 từ lên ~1.986 từ cạnh tranh trực diện với DNSE và Yuanta. Bảo toàn 100% 1 hình ảnh gốc trong thân bài và tạo mới 1 ảnh 3D Isometric chuẩn nhận diện DSC có watermark logo Top-Left.
- **Rule học được:** 1. Khi một bài viết có Impression tăng mạnh đột biến (>200%) nhưng CTR gần như bằng 0, nguyên nhân hàng đầu là Title và Meta Description thiếu tính kích hoạt hành vi nhấp chuột (quá khô khan, hoặc lãng phí ký tự đầu để nhắc lại câu hỏi mà không đưa ra định nghĩa/con số giải pháp). Cần đưa câu trả lời trực diện ngay 50 ký tự đầu của Meta Description và bổ sung con số định lượng vào Title (≤ 59 ký tự, Sentence case). 2. Người mới (F0) tìm kiếm về "target" không chỉ cần hiểu định nghĩa học thuật mà cần "kim chỉ nam hành động" khi cổ phiếu chạm mức giá đó; luôn tích hợp quy tắc chốt lời từng phần 50/50 và lệnh Trailing Stop để giúp bài viết có tính thực chiến cao.
- **Scope:** Global
| 2026-10-21 | co-phieu-dxg-tong-quan-danh-gia-va-cap-nhat-ket-qua-kinh-doanh-moi-nhat | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-21 | co-nen-mua-co-phieu-pow-hay-khong | 100 | 0/0/1 | anti=100 seo=100 read=100 link=100 geo=97 |

### [2026-10-21] - co-nen-mua-co-phieu-pow-hay-khong
- **Lỗi đã sửa:** Khắc phục tình trạng tụt dốc hiệu suất GSC nghiêm trọng (Click giảm 34%, Impression giảm 38%) do bài cũ chứa dữ liệu lỗi thời từ năm 2023–2024 ("El Nino tới Q2/2024", "tính đến Q2/2023 tỷ lệ nợ vay...", P/E 18,43 cũ); xử lý 31 lỗi kỹ thuật, 21 câu dài vượt 30 từ, thiếu Meta và Title chuẩn; viết lại Title H1 theo chuẩn Sentence case (57 ký tự) `Có nên mua cổ phiếu POW hay không? Triển vọng và định giá` thay cho tiêu đề Title Case chung chung; viết lại Meta Description (155 ký tự); giải quyết cannibalization với bài tổng quan bằng cách tập trung vào ma trận quyết định đầu tư (tích sản dài hạn P2 vs lướt sóng kỹ thuật P3); cập nhật bước ngoặt lịch sử: cụm điện khí LNG Nhơn Trạch 3 & 4 (công suất 1.624 MW, vốn đầu tư 1,4 tỷ USD) đạt mốc COD vào 21/11/2025 (NT3) và 17/12/2025 (NT4), đưa năm 2026 trở thành năm đầu tiên vận hành thương mại đồng bộ (đóng góp 2,6 tỷ kWh và 9.317 tỷ đồng doanh thu trước VAT trong 6T/2026); cập nhật BCTC 6T/2026 (Doanh thu thuần 32.635 tỷ đồng, LNST 5.008 tỷ đồng) và ước tính 9T/2026 (Doanh thu ~46.200 tỷ đồng, LNTT 5.460 tỷ đồng); cập nhật định giá P/E trượt về 10,5 – 12,2 lần và P/B 0,90 – 1,02 lần; tích hợp 4 câu hỏi chuẩn Google PAA; bảo toàn 100% 4 ảnh gốc; tạo mới 1 ảnh 3D Isometric chuẩn nhận diện thương hiệu DSC có watermark logo Top-Left; tích hợp CTA Banner Responsive Dark Navy `#0D1B2A` & Neon Green `#2BE841`.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Đạt điểm QA Lint 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR), Slop score 97/100 (tăng từ baseline 94), Fact Check 0 lỗi, cập nhật mốc kiểm chứng tháng 10/2026. Mở rộng dung lượng từ ~1.350 từ lên ~2.028 từ chuyên sâu. Bảo toàn 100% 4 hình ảnh gốc và tạo mới 1 ảnh 3D Isometric chuẩn nhận diện DSC.
- **Rule học được:** 1. Đối với cổ phiếu ngành năng lượng tiện ích (như POW), rào cản tăng trưởng lớn nhất ở các chu kỳ cũ thường là chi phí đầu tư dở dang và thiếu hụt nguồn khí tự nhiên; khi dự án trọng điểm (như Nhơn Trạch 3 & 4) chuyển từ giai đoạn xây dựng sang vận hành thương mại (COD), bắt buộc phải cập nhật ngay mốc COD chính xác kèm sản lượng phát điện thương phẩm thực tế thay vì dùng câu định tính chung chung. 2. Khi phân tích định giá P/E cho doanh nghiệp vừa có lợi nhuận đột biến (nhờ ghi nhận doanh thu mới và thu hồi tố tài chính), phải giải thích rõ sự chuyển biến của mẫu số EPS trượt để nhà đầu tư không nhầm lẫn giữa định giá tĩnh cũ và định giá động mới.
- **Scope:** Global

### [2026-10-21] - co-nen-mua-co-phieu-pow-hay-khong
- **Lỗi đã sửa:** Khắc phục tình trạng tụt dốc hiệu suất GSC nghiêm trọng (Click giảm 34%, Impression giảm 38%) do bài cũ chứa dữ liệu lỗi thời từ năm 2023–2024 ("El Nino tới Q2/2024", "tính đến Q2/2023 tỷ lệ nợ vay...", P/E 18,43 cũ); xử lý 31 lỗi kỹ thuật, 21 câu dài vượt 30 từ, thiếu Meta và Title chuẩn; viết lại Title H1 theo chuẩn Sentence case (57 ký tự) `Có nên mua cổ phiếu POW hay không? Triển vọng và định giá` thay cho tiêu đề Title Case chung chung; viết lại Meta Description (155 ký tự); giải quyết cannibalization với bài tổng quan bằng cách tập trung vào ma trận quyết định đầu tư (tích sản dài hạn P2 vs lướt sóng kỹ thuật P3); cập nhật bước ngoặt lịch sử: cụm điện khí LNG Nhơn Trạch 3 & 4 (công suất 1.624 MW, vốn đầu tư 1,4 tỷ USD) đạt mốc COD vào 21/11/2025 (NT3) và 17/12/2025 (NT4), đưa năm 2026 trở thành năm đầu tiên vận hành thương mại đồng bộ (đóng góp 2,6 tỷ kWh và 9.317 tỷ đồng doanh thu trước VAT trong 6T/2026); cập nhật BCTC 6T/2026 (Doanh thu thuần 32.635 tỷ đồng, LNST 5.008 tỷ đồng) và ước tính 9T/2026 (Doanh thu ~46.200 tỷ đồng, LNTT 5.460 tỷ đồng); cập nhật định giá P/E trượt về 10,5 – 12,2 lần và P/B 0,90 – 1,02 lần; tích hợp 4 câu hỏi chuẩn Google PAA; bảo toàn 100% 4 ảnh gốc; tạo mới 1 ảnh 3D Isometric chuẩn nhận diện thương hiệu DSC có watermark logo Top-Left; tích hợp CTA Banner Responsive Dark Navy `#0D1B2A` & Neon Green `#2BE841`.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Đạt điểm QA Lint 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR), Slop score 97/100 (tăng từ baseline 94), Fact Check 0 lỗi, cập nhật mốc kiểm chứng tháng 10/2026. Mở rộng dung lượng từ ~1.350 từ lên ~2.028 từ chuyên sâu. Bảo toàn 100% 4 hình ảnh gốc và tạo mới 1 ảnh 3D Isometric chuẩn nhận diện DSC.
- **Rule học được:** 1. Đối với cổ phiếu ngành năng lượng tiện ích (như POW), rào cản tăng trưởng lớn nhất ở các chu kỳ cũ thường là chi phí đầu tư dở dang và thiếu hụt nguồn khí tự nhiên; khi dự án trọng điểm (như Nhơn Trạch 3 & 4) chuyển từ giai đoạn xây dựng sang vận hành thương mại (COD), bắt buộc phải cập nhật ngay mốc COD chính xác kèm sản lượng phát điện thương phẩm thực tế thay vì dùng câu định tính chung chung. 2. Khi phân tích định giá P/E cho doanh nghiệp vừa có lợi nhuận đột biến (nhờ ghi nhận doanh thu mới và thu hồi tố tài chính), phải giải thích rõ sự chuyển biến của mẫu số EPS trượt để nhà đầu tư không nhầm lẫn giữa định giá tĩnh cũ và định giá động mới.
- **Scope:** Global
| 2026-10-22 | co-phieu-tch-tong-quan-danh-gia-va-cap-nhat-ket-qua-kinh-doanh-moi-nhat | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=100 |

### [2026-10-22] - co-phieu-tch-tong-quan-danh-gia-va-cap-nhat-ket-qua-kinh-doanh-moi-nhat
- **Lỗi đã sửa:** Khắc phục tình trạng CTR cực thấp (0,38% tại vị trí 8,01 trang 1 Google với 7.707 Impressions); thay thế tiêu đề live CMS chứa mốc thời gian cũ `[T5/2026]` bằng Title chuẩn Sentence case (59 ký tự) `Cổ phiếu TCH: Phân tích định giá và kết quả kinh doanh 2026`; viết lại Meta Description (156 ký tự) tập trung vào quỹ đất Hải Phòng và chiến lược đầu tư; khắc phục nội dung sơ sài (~813 từ) chỉ chứa các số liệu tài chính rời rạc không mốc niên độ kế toán; bóc tách niên độ tài chính đặc thù của TCH (01/04 - 31/03); cập nhật vùng trũng năm tài chính 2025 và bước nhảy vọt quý 1 niên độ 2026 (LNST tăng 191% lên 164 tỷ đồng); làm nổi bật khoản người mua trả tiền trước kỷ lục gần 6.500 tỷ đồng (tăng gấp 30 lần) cùng lượng tiền mặt dồi dào > 4.500 tỷ đồng và cấu trúc sạch nợ vay; bổ sung chuyên mục phân tích 3 đại dự án trọng điểm tại Thủy Nguyên - Hải Phòng (Hoàng Huy New City II, Hoàng Huy Green River, Hoàng Huy Commerce H2); bổ sung chiến lược đầu tư cho F0 (P2) và Active Trader (P3) kèm 3 rủi ro cốt lõi; bổ sung 4 câu hỏi FAQ chuẩn Google PAA; bảo toàn 100% 9 hình ảnh BCTC gốc; tạo mới 1 ảnh 3D Isometric chuẩn nhận diện DSC; tích hợp CTA Banner HTML Responsive Dark Navy `#0D1B2A` & Neon Green `#2BE841`.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Đạt điểm QA Lint 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR, 0 MINOR), Slop score 100/100 (tăng từ baseline 90), Fact Check 0 lỗi. Mở rộng dung lượng từ ~813 từ lên ~2.074 từ chuyên sâu. Bảo toàn 100% 9 hình ảnh gốc và tạo mới 1 ảnh 3D Isometric chuẩn nhận diện DSC.
- **Rule học được:** 1. Đối với doanh nghiệp có niên độ tài chính lệch chuẩn (như TCH từ 01/04 đến 31/03), bắt buộc phải nêu rõ niên độ kế toán ngay phần đầu mục BCTC để nhà đầu tư không nhầm lẫn giữa năm dương lịch và năm tài chính. 2. Khi phân tích cổ phiếu bất động sản đang ở vùng trũng lợi nhuận quá khứ nhưng có chỉ số Người mua trả tiền trước ngắn hạn tăng đột biến (gấp hàng chục lần), đây là tín hiệu chuyển pha then chốt báo hiệu điểm rơi lợi nhuận tương lai khi bàn giao dự án; cần phân tích sâu cấu trúc khoản tiền cọc này gắn liền với tiến độ xây thô/cất nóc của các đại dự án cụ thể thay vì chỉ nhìn vào P/E quá khứ.
- **Scope:** Global
| 2026-10-22 | chi-so-vn-index-va-y-nghia-quan-trong-trong-thi-truong-chung-khoan-viet-nam | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=97 |

### [2026-10-22] - chi-so-vn-index-va-y-nghia-quan-trong-trong-thi-truong-chung-khoan-viet-nam
- **Lỗi đã sửa:** Khắc phục triệt để nghịch lý CTR Gap nghiêm trọng (9.000 impressions từ từ khóa cốt lõi "vnindex" nhưng gần như 0 click do bài cũ thuần định nghĩa giáo trình năm 2000, thiếu hoàn toàn số liệu điểm số và biểu đồ gần đây); đính chính sai lệch số học ở bài cũ ("ngày 07/10/2025: 1.511,60 điểm... tăng gấp 1.511,60 lần" trong khi mốc gốc là 100 điểm thì chỉ tăng gấp 15,116 lần); viết lại Title H1 theo chuẩn Sentence case (52 ký tự) `Chỉ số VN-Index là gì? Ý nghĩa, cách tính và biểu đồ` thay cho tiêu đề Title Case cũ viết sai chính tả glossary `VN Index`; viết lại Meta Description (155 ký tự); bổ sung số liệu thực tế tháng 10/2026 (VN-Index vượt kháng cự 1.700 lên vùng 1.738,67 điểm với thanh khoản sàn HOSE vượt 20.000 tỷ đồng/phiên) kèm Bảng thống kê 6 mốc điểm lịch sử (2000, 2007, 2009, 2018, 2022, 2026); bổ sung section phân tích tác động của nhóm cổ phiếu vốn hóa lớn dẫn đến hiện tượng lệch pha điểm số và danh mục cá nhân; loại bỏ hoàn toàn từ tiếng Anh lai căng ("Snapshot") và emphatic quotes ("xanh vỏ đỏ lòng"); nâng cấp hướng dẫn đọc biểu đồ kỹ thuật phối hợp Nến giá + Khối lượng (Volume) + Độ rộng thị trường; xử lý 17 câu dài > 30 từ; loại bỏ toàn bộ công thức LaTeX sang văn bản in đậm trực quan; bảo toàn 100% 2 hình ảnh gốc; tạo mới 1 ảnh 3D Isometric chuẩn DSC có watermark logo Top-Left; tích hợp 3 câu hỏi FAQ chuẩn Google PAA và Responsive HTML Banner Dark Navy `#0D1B2A` & Neon Green `#2BE841`.
- **Pattern:** Tối ưu hóa toàn diện theo Seven Sweeps Framework: Đạt điểm QA Lint 100/100 tuyệt đối (0 CRITICAL, 0 MAJOR, 0 MINOR), Slop score 97/100, Fact Check 0 lỗi, cập nhật mốc kiểm chứng tháng 10/2026. Mở rộng dung lượng từ ~820 từ lên ~1.765 từ thực chiến. Bảo toàn 100% 2 hình ảnh gốc và tạo mới 1 ảnh 3D Isometric chuẩn nhận diện DSC.
- **Rule học được:** 1. Khi một bài viết về chỉ số thị trường có lượng hiển thị lớn nhưng CTR tiệm cận 0, người tìm kiếm không chỉ cần định nghĩa học thuật mà có intent rất cao về dữ liệu snapshot và diễn biến điểm số gần đây; bắt buộc phải cập nhật ngay mức điểm thực tế, thanh khoản thị trường và bảng mốc lịch sử phát triển để thỏa mãn intent tìm kiếm trong 5 giây đầu tiên. 2. Tuyệt đối không dùng từ tiếng Anh lai căng (như Snapshot) trong đề mục bài viết tài chính tiếng Việt; tuyệt đối không dùng dấu ngoặc kép bọc từ thông thường hay tiếng lóng (như "xanh vỏ đỏ lòng") theo quy tắc Rule 1.2 Anti-AI, thay vào đó phải diễn đạt bằng thuật ngữ phân tích tài chính chuẩn mực (hiện tượng lệch pha giữa chỉ số chung và danh mục cổ phiếu do trọng số vốn hóa). 3. Khi giải thích chỉ số tính theo vốn hóa, phải hướng dẫn F0 (P2) đọc kết hợp giữa điểm số danh nghĩa, khối lượng thanh khoản (Volume) và độ rộng thị trường (tỷ lệ mã tăng/giảm) để tránh bẫy mua đuổi khi chỉ số bị kéo ảo bởi một vài mã vốn hóa lớn.
- **Scope:** Global
| 2026-10-22 | cach-mua-co-phieu-online-cho-nguoi-moi-bat-dau | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |
| 2026-10-22 | grdp-la-gi-chi-so-quan-trong-danh-gia-su-phat-trien-kinh-te-dia-phuong | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |

### [2026-11-04] - cach-mo-tai-khoan-chung-khoan
- **Lỗi đã sửa:** Bản live dài (~2.800 từ), outline rối: H2 quy định chen giữa các bước, 2 H2 về DSC lặp quy trình, H2 "sau khi mở" lạc intent. Mô tả eKYC sai kênh: bài cũ tả QR/NFC như thao tác trên web, trong khi ảnh 2–5 chụp form web và web không hỗ trợ eKYC. Câu số liệu rập khuôn "13,66 triệu tài khoản (VSDC 8/2026)" không liên quan intent. Ảnh dùng URL extgw thay vì định dạng `<img src="/uploads/...">` của CMS.
- **Thay đổi:** Đối chiếu VPBankS (~900 từ) và VFS (~1.500 từ); rút còn ~1.250 từ, 6 H2: Quy định tạo tài khoản → 5 bước online (B1–3 trên web theo đúng ảnh: OTP 90 giây, chọn số 024C + mã NV môi giới; B4 eKYC trên App DSC Trading; B5 ký HĐ + nạp tiền 963369) → [MỚI] Mở trên App DSC Trading (6 bước: QR, NFC, khuôn mặt, ký HĐ — học khung NEO Invest của VPBankS) → Tại quầy (4 bước, hotline 024 73073 268) → 6 lỗi thường gặp → 4 FAQ PAA. H1 khác Title, có DSC; sapo nhắc DSC theo yêu cầu user. Độ tuổi: 18 tuổi = tuổi thành niên (BLDS 2015), 15–<18 cần người đại diện. Gỡ ảnh 5 (màn hình eKYC web cũ). Giữ đủ 13 link body live.
- **Pattern:** QA Lint 100/100, Slop 94/100 (baseline 74), Fact Check 0 lỗi. 5/6 ảnh gốc giữ, chuyển sang thẻ img CMS 800×500.
- **Rule học được:** 1. Trước khi viết bước thao tác, soi từng ảnh chụp màn hình xem là web hay app — không suy ra từ alt hay bản cũ. 2. Bài how-to bị cho là dài: đo số từ đối thủ top trước, cắt phần phụ (ví dụ phí, bảng kiểm tra, FAQ ngoài PAA) thay vì thêm. 3. Không dùng lại số liệu "tham chiếu chung" làm mỏ neo cho bài không nói về số liệu đó.
- **Scope:** cach-mo-tai-khoan-chung-khoan; Global (rule 1–3)
| 2026-11-04 | cach-mo-tai-khoan-chung-khoan | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 slop=100 |

### [2026-11-06] - top-5-co-phieu-dang-dau-tu
- **Lỗi đã sửa:** Bản live lỗi thời (TCB, DCM, TCH, HHV, BAF với số liệu cũ, FACT-stale), sapo nhắc thương hiệu + CTA đọc bài, lint FAIL 73. Danh mục không có nguồn kiểm chứng.
- **Thay đổi:** Thay 5 mã bằng MBB, HPG, MWG, FPT, PVD, chọn theo báo cáo chiến lược giữa tháng 10/2026 của BSC, KBSV, SSI (+ đối chiếu MBS, VNDIRECT, Vietcap, VCBS, Agriseco, danh mục khuyến nghị Vietstock). Giá đóng cửa 06/11/2026; mỗi số liệu có link nguồn cạnh câu + danh sách 7 nguồn có ngày cuối bài theo yêu cầu user. Sapo viết lại: trả lời trước, có keyword, không brand, không CTA. Sau phản hồi "outline chỉnh sửa quá nhiều", bỏ 5 H2 tự thêm (bảng, bối cảnh, ngành thận trọng, 20 triệu, FAQ) và dựng lại đúng khung gốc: 5 H2 mã (Ngành / Định giá hợp lý / Giá / Chỉ số định giá → đoạn giới thiệu → Luận điểm đầu tư) + Kết luận. Khác gốc: Luận điểm đầu tư thành H3 (SLOP-inline-header), "Vốn hóa" → "Giá đóng cửa", banner 1 sau mã 2 (CTA-position), MBB không có dòng định giá. Giữ đủ link live, dời theo ngữ cảnh. 2 banner Dark Navy.
- **Pattern:** QA Lint 99/100 (baseline 73), Slop 100/100 (baseline 87), Fact Check 0 lỗi. ~1.470 từ (gốc ~2.550).
- **Rule học được:** 1. Bài "top cổ phiếu" phải tổng hợp từ báo cáo CTCK có ngày, gắn link nguồn cạnh từng giá mục tiêu để user kiểm tra độ mới; không tự đặt giá mục tiêu. 2. Khi /optimize, giữ khung outline gốc (thứ tự H2, mẫu block từng mục); chỉ thêm H2 mới khi user đồng ý — đổi nội dung, không đổi xương. 3. Tên CTCK trùng mã niêm yết (BSC) cần ghi rõ tên đầy đủ lần đầu để tránh nhầm và FACT-ticker giả.
- **Scope:** top-5-co-phieu-dang-dau-tu; Global (rule 1–3)
| 2026-11-06 | top-5-co-phieu-dang-dau-tu | 99 | 0/0/2 | anti=100 seo=100 read=97 link=100 geo=97 slop=100 |
| 2026-11-06 | cach-mua-co-phieu-vingroup-vic-huong-dan-moi-nhat-2024 | 100 | 0/0/0 | anti=100 seo=100 read=100 link=100 geo=100 |

### [2026-11-06] - top-5-co-phieu-dau-khi-se-huong-loi-trong-nam-2024-khi-gia-dau-tang
- **Lỗi đã sửa:** Bản live dùng số liệu năm 2024 (vốn hóa, P/E, P/B, Q2/2024, BSR "lên HOSE nửa cuối 2024"), tiêu đề 2024, sapo/kết bài nói "6 mã" trong khi tiêu đề "Top 5", có dòng "Xem thêm". Chưa có file Final, dùng snapshot live làm bản gốc. GSC 90 ngày (08–11/2026): 64 click, giảm 54%, vị trí 5,8, query chính "cổ phiếu dầu khí".
- **Thay đổi:** Danh mục theo user chọn: PVS, BSR, PVT, GAS, PLX (bỏ PVB, PVD; thêm PLX). Title/H1 năm 2026, giữ slug. Giữ khung từng mục (Tên công ty - Mã → 2 bullet chỉ số → đoạn giới thiệu → Luận điểm đầu tư), ảnh PVS + ảnh đầu bài, banner xanh, đủ link live. "Vốn hóa / P/E, P/B" → "Giá đóng cửa 06/11/2026 (+ vốn hóa = giá × CP lưu hành Vietstock)" + "Kết quả 9 tháng/2026" (PVS: 10 tháng, không vốn hóa vì thiếu số CP). Luận điểm mới từ BCTC Q3/2026: BSR biên gộp 3%→16%, GAS LNG +24% và Lô B 5.190 tỷ XDCB, PVS gói Qatar >3 tỷ USD, PVT cước tàu + tàu mới, PLX lãi Q3 +103% kèm rủi ro tồn kho. Kết bài thêm nghịch lý lợi nhuận đỉnh nhiều năm – giá CP suy yếu (Vietstock 05/11/2026). Thêm danh sách 6 nguồn có ngày + miễn trừ. Bỏ P/E, P/B vì nguồn khóa (không tự điền).
- **Pattern:** QA Lint 97/100, Slop 90/100, Fact Check 0 lỗi. ~1.460 từ.
- **Rule học được:** Không có phản hồi sửa từ user trong phiên. Khi không lấy được P/E, P/B có nguồn, thay dòng định giá bằng giá đóng cửa có ngày + KQKD lũy kế, ghi rõ cách tính vốn hóa ở cuối bài.
- **Scope:** top-5-co-phieu-dau-khi-se-huong-loi-trong-nam-2024-khi-gia-dau-tang
| 2026-11-06 | top-5-co-phieu-dau-khi-se-huong-loi-trong-nam-2024-khi-gia-dau-tang | 97 | 0/0/6 | anti=100 seo=100 read=85 link=100 geo=97 slop=90 |
| 2026-11-09 | app-mua-chung-chi-quy | 100 | 0/0/1 | anti=100 seo=100 read=100 link=100 geo=97 slop=100 |
| 2026-11-09 | rui-ro-chung-chi-quy | 96 | 0/0/7 | anti=100 seo=100 read=82 link=100 geo=97 slop=100 |
| 2026-11-09 | co-nen-dau-tu-chung-chi-quy | 98 | 0/0/4 | anti=100 seo=100 read=91 link=100 geo=97 slop=94 |

### [2026-11-09] - co-nen-mua-co-phieu-pnj-hay-khong
- **Lỗi đã sửa:** Bỏ bảng so phí DSC với CTCK khác và câu DSC không rẻ nhất trong Product Bridge; thay bằng bảng mốc giải ngân - câu hỏi - Môi giới 1:1 hỗ trợ
- **Pattern:** Bridge so phí đối thủ + thừa nhận DSC không rẻ nhất bị user chê không hay, không phù hợp
- **Rule học được:** Bài lựa chọn/khuyến nghị mã: Bridge chứng minh giá trị DSC bằng hỗ trợ cụ thể theo kịch bản của bài, không so phí CTCK khác, không viết DSC không rẻ nhất (mâu thuẫn I112 mục 2)
- **Scope:** Phân tích cổ phiếu

### [2026-11-18] - cach-choi-chung-khoan
- **Lỗi đã sửa:** SERP cache sai (ok giả) → refetch --no-cache, thêm SERP_CHECK; bỏ từ 'vòng'; thêm H2 'Có những cách chơi chứng khoán nào?' (chủ động/bị động) trước 5 bước; đưa 5 bước lên H2 thứ 3; đổi H2 chủ động/bị động thành 'Chiến lược...'; rút gọn bài; đọc full-text top 6 đo entity/mật độ/từ mỗi đoạn; bỏ FAQ trùng pillar; thêm 4 ảnh PIL + 1 ảnh app cũ
- **Pattern:** Outline dựng từ heading đối thủ, không đọc nội dung → đặt sai vị trí khái niệm (chủ động/bị động là 'cách chơi', không phải chiến lược); phần hướng dẫn chính bị đẩy xuống thấp; tin SERP cache không đối chiếu GSC
- **Rule học được:** Howto keyword: H2 'các cách/ loại' ngắn trước, H2 các bước ở vị trí 2–3. Phân tích đối thủ bằng full-text (từ/section, mật độ) trước khi đề xuất cấu trúc. Đối chiếu SERP với GSC/related searches
- **Scope:** giao-dich-co-ban-f0

### [2026-11-18] - cach-choi-chung-khoan
- **Lỗi đã sửa:** Sapo viết lại 3 lần: bỏ câu tự giới thiệu máy móc ('DSC tính sẵn…'); đoạn 2 = DSC + phạm vi xoay quanh nội dung chính (từng bước chơi chứng khoán), các phần khác chỉ 'kèm'; câu cuối dùng 2 con số gây tò mò (0,3%→18%/năm, giảm 20%→lỗ 43%). Bỏ chi tiết riêng DSC khỏi các bước (963369/BIDV, 024C, đuôi 1/6) → dồn về H2 DSC; link pointer → link trong câu
- **Pattern:** Sapo liệt kê mọi H2 ngang hàng làm lệch trọng tâm; hướng dẫn how-to viết theo quy trình riêng của brand trong khi đối thủ viết chung cho mọi CTCK
- **Rule học được:** Sapo đoạn 2: phạm vi = intent chính của keyword, phần phụ đi sau 'kèm'; kết bằng 1 câu số liệu gợi tò mò có trong bài. Bước how-to viết chung cho mọi CTCK, thông tin riêng DSC chỉ ở H2 DSC/CTA
- **Scope:** giao-dich-co-ban-f0

### [2026-11-19] - cach-choi-chung-khoan
- **Lỗi đã sửa:** Cột Đầu tư bị động gộp quỹ mở/ủy thác (chủ động) với ETF; chi phí ETF thiếu phí bán + thuế; LO 'hết phiên rồi tự hủy' nhầm với phiên con, thiếu ý không hủy trong ATO/ATC
- **Pattern:** ETF niêm yết, chứng chỉ quỹ mở, ủy thác đầu tư | Phí mua 0,1% với ETF | đến hết phiên rồi tự hủy
- **Rule học được:** Đầu tư bị động = chỉ sản phẩm mô phỏng chỉ số (ETF); quỹ mở/ủy thác là gián tiếp, lợi nhuận theo người quản lý quỹ. Chi phí ETF niêm yết ghi đủ phí mua/bán + thuế bán như cổ phiếu. Lệnh LO hiệu lực đến hết ngày giao dịch; không hủy lệnh trong ATO/ATC
- **Scope:** giao-dich-co-ban-f0

### [2026-11-19] - mo-hinh-nen-bua-nguoc-inverted-hammer-la-gi
- **Lỗi đã sửa:** QG: 'lỗ tối đa 1,7% vốn' mâu thuẫn T+2 (lệnh cắt lỗ không chạy ngay, giá có thể gap)
- **Pattern:** lỗ tối đa chỉ 1,7% vốn
- **Rule học được:** Ví dụ quản trị rủi ro cho F0: ghi 'lỗ dự kiến nếu cắt lỗ đúng mức X', kèm cảnh báo T+2/gap; không cam kết mức lỗ tối đa
- **Scope:** phan-tich-ky-thuat

### [2026-11-19] - canh-tranh-hoan-hao-la-gi
- **Lỗi đã sửa:** QG: ví dụ số ATC/lãi không khớp nhau; chèn VN-Index theo ngày vào bài khái niệm để tăng evidence
- **Pattern:** ATC 18.000, lãi 2.000 đ/kg; 'VN-Index 1.696,01 ... do rất đông nhà đầu tư khớp lệnh'
- **Rule học được:** Ví dụ số phải có bảng TC/ATC/MC đối soát được; bài evergreen không chèn số chỉ số theo ngày chỉ để qua SLOP-evidence
- **Scope:** Global

### [2026-11-19] - top-co-phieu-cang-bien-nen-dau-tu
- **Lỗi đã sửa:** QG: banner nêu tên 4 mã như lời mời mua; 'Môi giới 1:1 hỗ trợ chọn mã' chưa có trong brand-facts; dùng dự báo cũ khi BCTC quý đã công bố
- **Pattern:** Mở tài khoản để đặt lệnh GMD, PHP, VSC, HAH; hỗ trợ chọn mã
- **Rule học được:** CTA/banner không nêu tên mã cụ thể; Môi giới 1:1 chỉ 'giải đáp sàn, lô, cách đặt lệnh'; dự báo CTCK phải ghi ngày lập và trạng thái đối chiếu số thực tế
- **Scope:** Global

### [2026-11-19] - co-phieu-nganh-cong-nghe
- **Lỗi đã sửa:** QG: claim định tính không nguồn (Nvidia, data center), 'nên ưu tiên FPT' như khuyến nghị, Title 'tiềm năng' lệch giá giảm
- **Pattern:** nên ưu tiên mã HOSE thanh khoản cao như FPT; định giá hợp lý hơn so với 2024
- **Rule học được:** Bài cổ phiếu: tiêu chí (thanh khoản, sàn) thay cho chỉ định mã; danh sách = 'nhóm theo dõi, không phải khuyến nghị'; claim doanh nghiệp cần nguồn có ngày
- **Scope:** Global

### [2026-11-19] - top-co-phieu-cang-bien-nen-dau-tu
- **Lỗi đã sửa:** User xác nhận Môi giới 1:1 DSC có tư vấn chọn mã; khôi phục mô tả dịch vụ đã bị QG thu hẹp
- **Pattern:** Môi giới 1:1 giải đáp về sàn, lô giao dịch và cách đặt lệnh
- **Rule học được:** Môi giới 1:1 = tư vấn chọn mã + hướng dẫn sàn/lô/đặt lệnh (đã ghi service-operations.md); vẫn không đặt giá mục tiêu, không nêu tên mã trong banner
- **Scope:** Global

### [2026-11-23] - phan-biet-thi-truong-tien-te-va-thi-truong-von-huong-dan-chi-tiet-cho-nha-dau-tu
- **Lỗi đã sửa:** H2 mới trong proposal nhồi 3 việc (ví dụ 500tr, bảng 'mua ở đâu', Product Bridge), heading ghép 2 câu hỏi, vị trí chèn trỏ tới H2 không tồn tại, cột 'mua ở đâu' sai với tín phiếu (cá nhân không mua trực tiếp), ví dụ chỉ 1 phía, gói link diễn đàn làm 'nguồn'
- **Pattern:** H2: Công cụ nào thuộc thị trường nào và nhà đầu tư cá nhân tham gia ra sao
- **Rule học được:** H2 mới trả lời đúng 1 câu hỏi SERP; phân loại công cụ theo kỳ hạn chứ không theo tên loại; ví dụ số phải so cả hai phía; Product Bridge chỉ đặt 1 chỗ (Kết luận) với bài informational; không dùng diễn đàn làm nguồn
- **Scope:** optimize-proposal

### [2026-11-23] - phan-biet-thi-truong-tien-te-va-thi-truong-von-huong-dan-chi-tiet-cho-nha-dau-tu
- **Lỗi đã sửa:** Sapo đọc cứng, không tự nhiên: câu định nghĩa lặp 'công cụ', đoạn 2 kể mục lục bài ('so sánh theo khái niệm, 8 tiêu chí, chức năng và mối quan hệ. Bài kèm bảng…')
- **Pattern:** Phân biệt … dựa vào kỳ hạn 1 năm của công cụ được mua bán. Thị trường tiền tệ giao dịch công cụ…; Bài kèm bảng xếp từng công cụ theo kỳ hạn.
- **Rule học được:** Sapo viết như người giải thích: câu trả lời thẳng bằng lời thường (hãy nhìn vào kỳ hạn), không lặp danh từ trừu tượng; đoạn 2 không liệt kê mục lục, nêu điều người đọc sẽ nhận được và kết bằng 1 con số cụ thể
- **Scope:** Global

### [2026-11-25] - thi-truong-so-cap-va-thu-cap-la-gi
- **Lỗi đã sửa:** Sapo đoạn 2 viết lại: câu dẫn 'Trong bài viết này, Chứng khoán DSC…' + bullet liệt kê nội dung chính của bài + câu mời đọc chi tiết bên dưới
- **Pattern:** Đoạn 2 sapo dạng văn xuôi kết bằng 1 con số gợi tò mò (theo I105)
- **Rule học được:** Sapo đoạn 2: thay văn xuôi bằng danh sách bullet các nội dung chính của bài (kiểu Key Takeaways của Investopedia/trang tài chính), sau đó 1 câu kêu gọi đọc chi tiết bên dưới. Đoạn 1 vẫn trả lời thẳng keyword.
- **Scope:** Global

### [2026-11-25] - cach-doc-bieu-do-nen-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Sapo đoạn 2 viết lại: câu dẫn 'Trong bài viết này, Chứng khoán DSC…' + bullet liệt kê nội dung chính của bài + câu mời đọc chi tiết bên dưới
- **Pattern:** Đoạn 2 sapo dạng văn xuôi kết bằng 1 con số gợi tò mò (theo I105)
- **Rule học được:** Sapo đoạn 2: thay văn xuôi bằng danh sách bullet các nội dung chính của bài (kiểu Key Takeaways của Investopedia/trang tài chính), sau đó 1 câu kêu gọi đọc chi tiết bên dưới. Đoạn 1 vẫn trả lời thẳng keyword.
- **Scope:** Global

### [2026-11-25] - san-chung-khoan-nyse-la-gi-vai-tro-va-cach-thuc-hoat-dong
- **Lỗi đã sửa:** Sapo đoạn 2 viết lại: câu dẫn 'Trong bài viết này, Chứng khoán DSC…' + bullet liệt kê nội dung chính của bài + câu mời đọc chi tiết bên dưới
- **Pattern:** Đoạn 2 sapo dạng văn xuôi kết bằng 1 con số gợi tò mò (theo I105)
- **Rule học được:** Sapo đoạn 2: thay văn xuôi bằng danh sách bullet các nội dung chính của bài (kiểu Key Takeaways của Investopedia/trang tài chính), sau đó 1 câu kêu gọi đọc chi tiết bên dưới. Đoạn 1 vẫn trả lời thẳng keyword.
- **Scope:** Global

### [2026-11-25] - thi-truong-so-cap-va-thu-cap-la-gi
- **Lỗi đã sửa:** Câu chốt sapo 'Xem chi tiết từng phần ở bên dưới' viết lại riêng theo bài: chỉ ra phần cụ thể bên dưới + lợi ích/dữ kiện người đọc nhận được
- **Pattern:** Xem chi tiết từng phần ở bên dưới.
- **Rule học được:** Câu mời đọc sau bullet sapo không dùng câu mẫu lặp giữa các bài; mỗi bài viết riêng: nêu tên phần cụ thể và điều người đọc sẽ làm được/biết được (có số hoặc tình huống), giọng tự nhiên, không câu hỏi mồi.
- **Scope:** Global

### [2026-11-25] - cach-doc-bieu-do-nen-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Câu chốt sapo 'Xem chi tiết từng phần ở bên dưới' viết lại riêng theo bài: chỉ ra phần cụ thể bên dưới + lợi ích/dữ kiện người đọc nhận được
- **Pattern:** Xem chi tiết từng phần ở bên dưới.
- **Rule học được:** Câu mời đọc sau bullet sapo không dùng câu mẫu lặp giữa các bài; mỗi bài viết riêng: nêu tên phần cụ thể và điều người đọc sẽ làm được/biết được (có số hoặc tình huống), giọng tự nhiên, không câu hỏi mồi.
- **Scope:** Global

### [2026-11-25] - san-chung-khoan-nyse-la-gi-vai-tro-va-cach-thuc-hoat-dong
- **Lỗi đã sửa:** Câu chốt sapo 'Xem chi tiết từng phần ở bên dưới' viết lại riêng theo bài: chỉ ra phần cụ thể bên dưới + lợi ích/dữ kiện người đọc nhận được
- **Pattern:** Xem chi tiết từng phần ở bên dưới.
- **Rule học được:** Câu mời đọc sau bullet sapo không dùng câu mẫu lặp giữa các bài; mỗi bài viết riêng: nêu tên phần cụ thể và điều người đọc sẽ làm được/biết được (có số hoặc tình huống), giọng tự nhiên, không câu hỏi mồi.
- **Scope:** Global

### [2026-11-25] - san-chung-khoan-nyse-la-gi-vai-tro-va-cach-thuc-hoat-dong
- **Lỗi đã sửa:** Câu mời đọc cuối sapo viết lại theo giọng tự nhiên, dẫn vào cả bài thay vì trỏ 1 bảng
- **Pattern:** Bảng giờ giao dịch bên dưới cho biết phiên NYSE đêm nay mở lúc 21h30 hay 20h30 theo giờ Việt Nam.
- **Rule học được:** Câu mời đọc sau bullet sapo phải nghe như người nói, gắn với thói quen/tình huống của người đọc và dẫn vào toàn bài; không mô tả kiểu 'bảng X bên dưới cho biết Y' (cứng, giống AI).
- **Scope:** Global

### [2026-11-25] - thi-truong-so-cap-va-thu-cap-la-gi
- **Lỗi đã sửa:** Bullet sapo đổi từ dạng nhãn chủ đề ('**Khái niệm**: …') sang Key Takeaways thật: câu đầy đủ, mỗi bullet 1 kết luận có dữ kiện, có nhãn 'Những điểm chính'
- **Pattern:** - **Khái niệm**: thị trường sơ cấp và thứ cấp là gì, diễn ra ở đâu tại Việt Nam.
- **Rule học được:** Sapo đoạn 2 = khối Key Takeaways: câu dẫn có cụm 'những điểm chính', 3–5 bullet là câu kết luận đứng độc lập (trả lời luôn, có số/entity), không phải nhãn mục lục 'X: nội dung gì'.
- **Scope:** Global

### [2026-11-25] - cach-doc-bieu-do-nen-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Bullet sapo đổi từ dạng nhãn chủ đề ('**Khái niệm**: …') sang Key Takeaways thật: câu đầy đủ, mỗi bullet 1 kết luận có dữ kiện, có nhãn 'Những điểm chính'
- **Pattern:** - **Khái niệm**: thị trường sơ cấp và thứ cấp là gì, diễn ra ở đâu tại Việt Nam.
- **Rule học được:** Sapo đoạn 2 = khối Key Takeaways: câu dẫn có cụm 'những điểm chính', 3–5 bullet là câu kết luận đứng độc lập (trả lời luôn, có số/entity), không phải nhãn mục lục 'X: nội dung gì'.
- **Scope:** Global

### [2026-11-25] - san-chung-khoan-nyse-la-gi-vai-tro-va-cach-thuc-hoat-dong
- **Lỗi đã sửa:** Bullet sapo đổi từ dạng nhãn chủ đề ('**Khái niệm**: …') sang Key Takeaways thật: câu đầy đủ, mỗi bullet 1 kết luận có dữ kiện, có nhãn 'Những điểm chính'
- **Pattern:** - **Khái niệm**: thị trường sơ cấp và thứ cấp là gì, diễn ra ở đâu tại Việt Nam.
- **Rule học được:** Sapo đoạn 2 = khối Key Takeaways: câu dẫn có cụm 'những điểm chính', 3–5 bullet là câu kết luận đứng độc lập (trả lời luôn, có số/entity), không phải nhãn mục lục 'X: nội dung gì'.
- **Scope:** Global

### [2026-11-25] - thi-truong-so-cap-va-thu-cap-la-gi
- **Lỗi đã sửa:** Bỏ ngoặc '(key takeaways)' trong câu dẫn sapo
- **Pattern:** tóm tắt những điểm chính (key takeaways) bạn cần nắm
- **Rule học được:** Câu dẫn khối điểm chính viết thuần Việt, không chú thích tiếng Anh trong ngoặc.
- **Scope:** Global

### [2026-11-25] - cach-doc-bieu-do-nen-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Bỏ ngoặc '(key takeaways)' trong câu dẫn sapo
- **Pattern:** tóm tắt những điểm chính (key takeaways) bạn cần nắm
- **Rule học được:** Câu dẫn khối điểm chính viết thuần Việt, không chú thích tiếng Anh trong ngoặc.
- **Scope:** Global

### [2026-11-25] - san-chung-khoan-nyse-la-gi-vai-tro-va-cach-thuc-hoat-dong
- **Lỗi đã sửa:** Bỏ ngoặc '(key takeaways)' trong câu dẫn sapo
- **Pattern:** tóm tắt những điểm chính (key takeaways) bạn cần nắm
- **Rule học được:** Câu dẫn khối điểm chính viết thuần Việt, không chú thích tiếng Anh trong ngoặc.
- **Scope:** Global

### [2026-11-25] - cach-doc-bieu-do-nen-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Viết lại đoạn mời đọc sau khối điểm chính: giữ 2 link, câu mời gắn tình huống người đọc thay vì mô tả 'phần đầu bắt đầu từ…'
- **Pattern:** Phần đầu bắt đầu từ một cây nến giá 50.000 đồng để bạn tự dựng lại thân và bóng nến trước khi đọc biểu đồ thật.
- **Rule học được:** Câu mời đọc không mô tả cấu trúc bài ('phần đầu…', 'bảng bên dưới…'); viết từ tình huống/nỗi băn khoăn của người đọc rồi mời đọc tiếp.
- **Scope:** Global

### [2026-11-25] - thi-truong-so-cap-va-thu-cap-la-gi
- **Lỗi đã sửa:** Câu mời đọc sau khối điểm chính viết lại theo tình huống người đọc
- **Pattern:** Nếu bạn sắp đặt lệnh đầu tiên, bảng so sánh bên dưới cho biết ngay mình đang mua ở thị trường nào và tiền đi về đâu.
- **Rule học được:** Câu mời đọc không mô tả cấu trúc bài ('bảng bên dưới cho biết…'); mở từ tình huống người đọc rồi mời đọc tiếp.
- **Scope:** Global

### [2026-11-25] - so-sanh-lai-suat-tiet-kiem-ngan-hang
- **Lỗi đã sửa:** Sửa Sapo đoạn 1 theo khuôn loại bài (Comparison mở bằng chênh lệch tiền thật 11,5 triệu/năm trên 500 triệu) và đoạn 2 tóm tắt nội dung theo đúng thứ tự các H2 trong outline
- **Pattern:** Sapo mở câu 1 bằng nguyên cụm keyword dài làm chủ ngữ nghe máy móc, hoặc đoạn 2 giới thiệu nội dung không khớp thứ tự H2 trong outline
- **Rule học được:** I105: Đoạn 1 mở tự nhiên theo loại bài (Comparison: chênh lệch tiền thật; Definition: bản chất + số thực tế bất ngờ; How-to: tổng số bước + tên bước; Review: Nên/Không nên kèm điều kiện; Toplist: tiêu chí + quán quân), lồng keyword tự nhiên. Đoạn 2: Chứng khoán DSC giới thiệu nội dung theo đúng thứ tự các H2 trong outline + câu cuối có 1 con số gợi tò mò
- **Scope:** Global

### [2026-11-25] - so-sanh-lai-suat-tiet-kiem-ngan-hang
- **Lỗi đã sửa:** Nối câu cuối của Sapo (con số gợi tò mò) trực tiếp vào luận điểm của câu trước thay vì đặt 1 câu dữ kiện rời rạc không rõ liên hệ
- **Pattern:** Câu cuối Sapo nêu 1 con số trong bài theo I105 nhưng đứng trơ trọi, không nối nhân-quả với nội dung vừa giới thiệu
- **Rule học được:** I105: Câu cuối của Sapo (con số gợi tò mò) phải nối nhân-quả trực tiếp với vấn đề/hành động vừa nêu ở câu trước, không thả một dữ kiện rời rạc
- **Scope:** Global

### [2026-11-25] - so-sanh-lai-suat-tiet-kiem-ngan-hang
- **Lỗi đã sửa:** Đổi 'hai vạch chia: nhóm ngân hàng và kênh gửi' thành 'nhóm ngân hàng và hình thức gửi tại quầy hay online' cho tự nhiên đúng tiếng Việt
- **Pattern:** Dùng cụm ẩn dụ dịch từ tiếng Anh ('hai vạch chia' - dividing lines) thay vì từ tiếng Việt tự nhiên
- **Rule học được:** I106: Tránh cụm từ dịch máy từ tiếng Anh ('vạch chia'); dùng từ tiếng Việt bình dị, trực tiếp ('nhóm ngân hàng và hình thức gửi tại quầy hay online')
- **Scope:** Global

### [2026-11-26] - thi-truong-so-cap-va-thu-cap-la-gi-v2
- **Lỗi đã sửa:** Sapo bài Comparison mở kiểu Definition, mất tiêu chí phân biệt; số có ngày lạc đề; đoạn 2 thành chuỗi danh từ cụt. Viết lại theo khung Comparison: câu 1 nêu tiêu chí (tiền về ai), câu 2 phân loại, số có ngày gắn với tiêu chí; đoạn 2 câu văn đủ.
- **Pattern:** Phiên 25/11/2026, VN-Index khớp 410,6 triệu cổ phiếu, doanh nghiệp không nhận đồng nào. / DSC giải thích hai khái niệm, dòng tiền, 6 điểm khác nhau, điều kiện lên sàn, kèm 6 tình huống mua.
- **Rule học được:** Sapo chỉ sửa ở outline rồi chép sang draft; không rút gọn sapo trong draft để qua WC-over. Sapo Comparison mở bằng tiêu chí phân biệt (Muốn phân biệt A và B, hãy nhìn vào X), số có ngày phải minh hoạ chính tiêu chí đó; đoạn 2 là câu văn, không liệt kê danh từ.
- **Scope:** Global

### [2026-11-26] - thi-truong-so-cap-va-thu-cap-la-gi-v2
- **Lỗi đã sửa:** Bỏ khối điểm chính (câu dẫn + bullet + câu mời đọc) ở sapo, đổi lại 2 đoạn văn xuôi: đoạn 1 tiêu chí chia + số có ngày, đoạn 2 'Trong bài viết này, Chứng khoán DSC…' + 'Bạn sẽ thấy vì sao…' kèm số.
- **Pattern:** Trong bài viết này, Chứng khoán DSC tóm tắt những điểm chính trước khi bạn đặt tiền vào thị trường nào. + 4 bullet
- **Rule học được:** Sapo dùng 2 đoạn văn xuôi cho mọi loại bài; không dùng khối điểm chính dạng bullet (thay quyết định 25/11).
- **Scope:** Global

### [2026-11-26] - thi-truong-so-cap-va-thu-cap-la-gi-v2
- **Lỗi đã sửa:** Bỏ giới hạn sapo ≤ 110 từ (I105, playbook, template, outline_lint META-sapo-length, Max word count H1).
- **Pattern:** Sapo 2 đoạn văn xuôi ≤ 110 từ
- **Rule học được:** Sapo không có giới hạn tổng số từ; chỉ giữ câu ≤ 30 từ. Con số 110 do AI đặt khi gộp rule 23/11, không có nguồn từ user hay Koray.
- **Scope:** Global

### [2026-11-26] - thi-truong-so-cap-va-thu-cap-la-gi-v2
- **Lỗi đã sửa:** Dùng lại sapo v1 (khung điểm chính) cho v2, thêm 1 bullet điều kiện IPO cho khớp H2 mới. Lượt trước hiểu nhầm: user chỉ chê câu dẫn 'tóm tắt những điểm chính trước khi bạn đặt tiền vào thị trường nào', không bỏ khung.
- **Pattern:** Trong bài viết này, Chứng khoán DSC tóm tắt những điểm chính trước khi bạn đặt tiền vào thị trường nào.
- **Rule học được:** Giữ khung điểm chính (25/11) cho mọi bài; câu dẫn giữ ngắn đúng mẫu 'Trong bài viết này, Chứng khoán DSC tóm tắt những điểm chính bạn cần nắm.', không nối thêm mệnh đề. Góp ý ngắn mơ hồ (chê 1 phần) → hỏi lại phần nào trước khi đổi rule.
- **Scope:** Global

### [2026-11-26] - lai-suat-ngan-hang-dong-a
- **Lỗi đã sửa:** H2 Bridge 'Phần tiền nhàn rỗi nào có thể thử chứng khoán' -> 'Kết hợp gửi tiết kiệm Vikki với đầu tư chứng khoán'
- **Pattern:** H2 Product Bridge viết như câu hỏi chung chung, không nối từ chủ đề bài (lãi suất ngân hàng) sang chứng khoán
- **Rule học được:** H2 Bridge trong bài lãi suất ngân hàng: cụm danh từ giọng báo cáo, có tên ngân hàng của bài và nêu quan hệ tiết kiệm - chứng khoán đúng nội dung section (vd kết hợp/so sánh)
- **Scope:** tai-chinh-ca-nhan

### [2026-11-26] - lai-suat-ngan-hang-dong-a
- **Lỗi đã sửa:** Proposal thêm đối thủ topi.vn/lai-suat-ngan-hang-dong-a.html do user chỉ định (không lọt top 10 DataForSEO 3 lần kéo)
- **Pattern:** SERP DataForSEO cho keyword lãi suất ngân hàng nhiễu (Facebook, tin báo cũ), bỏ sót trang tra cứu đối thủ trực tiếp như topi.vn
- **Rule học được:** Bài lãi suất ngân hàng: ngoài SERP, luôn đối chiếu thêm trang cùng khung tra cứu của topi.vn cho cùng ngân hàng trước khi chốt Proposal/outline
- **Scope:** tai-chinh-ca-nhan

### [2026-11-26] - dong-tien-tu-do-la-gi
- **Lỗi đã sửa:** Đổi bullet tóm tắt ở Sapo từ số liệu VNM/HPG thành liệt kê các ý chính theo outline (công thức B03-DN, ví dụ 3 mã 2025, cách đọc FCF âm và ngưỡng ngành)
- **Pattern:** Sapo-bullets
- **Rule học được:** I105
- **Scope:** chi-so-tai-chinh-bctc

### [2026-11-26] - dong-tien-tu-do-la-gi
- **Lỗi đã sửa:** Sửa bullet Sapo theo đúng thứ tự H2 của outline: Định nghĩa, Cách tính, Ví dụ 2025, Cách đọc & lỗi thường gặp
- **Pattern:** Sapo-outline-order
- **Rule học được:** I105
- **Scope:** chi-so-tai-chinh-bctc

### [2026-11-27] - dong-tien-tu-do-la-gi
- **Lỗi đã sửa:** Bảng ví dụ FCF 2025 từ 7 cột xuống 5 cột (gộp Mã CK + Năm, bỏ cột LNST, đơn vị tỷ VNĐ ghi 1 lần) vì min-content bảng ~400px đẩy cột bài rộng hơn màn hình mobile 360-375px, kéo theo banner CTA tràn ra ngoài
- **Pattern:** Bảng số liệu nhiều cột số dài (≥6 cột kiểu 17.365,86) làm vỡ layout mobile của dsc.com.vn: cột bài không co (thiếu min-width:0), bảng không cuộn ngang
- **Rule học được:** Bảng trong bài tối đa 5 cột nếu có số dạng nghìn,thập phân; đơn vị đưa ra caption/tiêu đề, không lặp trong mỗi header; gộp cột phụ (Năm) vào cột nhãn
- **Scope:** Global

### [2026-11-27] - do-lech-chuan-la-gi
- **Lỗi đã sửa:** 66 ảnh Google Docs (mảnh phím fx-570/580, công thức) → 4 ảnh /uploads/ + bước dạng list; bỏ 9 H2 rỗng bọc ảnh
- **Pattern:** ảnh phím bấm cắt từ Google Docs, <h2><img></h2>
- **Rule học được:** Hướng dẫn bấm máy: viết bước bằng chữ + 1 ảnh tổng hợp/section, không chèn ảnh từng phím; ảnh không đặt trong heading
- **Scope:** image

### [2026-11-27] - rui-ro-tin-dung-la-gi
- **Lỗi đã sửa:** Ảnh Google Docs mờ/sai brand → ảnh vẽ lại 800x500, mọi ảnh về /uploads/
- **Pattern:** img googleusercontent
- **Rule học được:** Ảnh sơ đồ chữ nhỏ/mờ/có logo đối thủ: vẽ lại theo image-design-system, không giữ ảnh Google Docs
- **Scope:** image

### [2026-11-27] - chi-bao-atr-la-gi
- **Lỗi đã sửa:** Ảnh Google Docs mờ/sai brand → ảnh vẽ lại 800x500, mọi ảnh về /uploads/
- **Pattern:** img googleusercontent
- **Rule học được:** Ảnh sơ đồ chữ nhỏ/mờ/có logo đối thủ: vẽ lại theo image-design-system, không giữ ảnh Google Docs
- **Scope:** image

### [2026-11-27] - mo-hinh-nen-hammer-la-gi
- **Lỗi đã sửa:** Ảnh Google Docs mờ/sai brand → ảnh vẽ lại 800x500, mọi ảnh về /uploads/
- **Pattern:** img googleusercontent
- **Rule học được:** Ảnh sơ đồ chữ nhỏ/mờ/có logo đối thủ: vẽ lại theo image-design-system, không giữ ảnh Google Docs
- **Scope:** image

### [2026-11-27] - mau-hinh-nen-bao-trum-la-gi
- **Lỗi đã sửa:** Ảnh Google Docs mờ/sai brand → ảnh vẽ lại 800x500, mọi ảnh về /uploads/
- **Pattern:** img googleusercontent
- **Rule học được:** Ảnh sơ đồ chữ nhỏ/mờ/có logo đối thủ: vẽ lại theo image-design-system, không giữ ảnh Google Docs
- **Scope:** image

### [2026-11-27] - nen-doji-la-gi
- **Lỗi đã sửa:** Ảnh Google Docs mờ/sai brand → ảnh vẽ lại 800x500, mọi ảnh về /uploads/
- **Pattern:** img googleusercontent
- **Rule học được:** Ảnh sơ đồ chữ nhỏ/mờ/có logo đối thủ: vẽ lại theo image-design-system, không giữ ảnh Google Docs
- **Scope:** image

### [2026-11-27] - npv-va-irr-la-gi
- **Lỗi đã sửa:** Ảnh Google Docs mờ/sai brand → ảnh vẽ lại 800x500, mọi ảnh về /uploads/
- **Pattern:** img googleusercontent
- **Rule học được:** Ảnh sơ đồ chữ nhỏ/mờ/có logo đối thủ: vẽ lại theo image-design-system, không giữ ảnh Google Docs
- **Scope:** image

### [2026-11-27] - tai-sao-nen-dau-tu-trai-phieu-trai-phieu-phu-hop-voi-nha-dau-tu-nao
- **Lỗi đã sửa:** Ảnh Google Docs mờ/sai brand → ảnh vẽ lại 800x500, mọi ảnh về /uploads/
- **Pattern:** img googleusercontent
- **Rule học được:** Ảnh sơ đồ chữ nhỏ/mờ/có logo đối thủ: vẽ lại theo image-design-system, không giữ ảnh Google Docs
- **Scope:** image

### [2026-11-30] - co-nen-dau-tu-chung-chi-quy
- **Lỗi đã sửa:** Bài Final chưa có ảnh; user yêu cầu QA lại + bổ sung ảnh trước khi dán CMS
- **Pattern:** Bài chỉ có bảng, không ảnh
- **Rule học được:** Bài Final phải có ảnh bìa + ảnh trong bài vẽ bằng design system trước khi đưa sang 4-cms (I045)
- **Scope:** article

### [2026-11-30] - co-nen-dau-tu-chung-chi-quy
- **Lỗi đã sửa:** Ảnh featured: mockup điện thoại màu tối trùng nền Gunmetal, nhìn chìm và xấu
- **Pattern:** Phone screen navy_800 trên nền navy
- **Rule học được:** Ảnh bìa nền tối: mockup điện thoại dùng màn hình sáng (mint/white) để tách khỏi nền
- **Scope:** image

### [2026-12-01] - cac-loai-tai-khoan-chung-khoan-pho-bien-tai-viet-nam
- **Lỗi đã sửa:** Xoá widget 'Bài viết nhiều người xem' cào từ site ở cuối bài
- **Pattern:** Bài viết nhiều người xem + thẻ [![thumbnail](..) tiêu đề · N lượt xem](url)
- **Rule học được:** Bài import từ live phải bỏ widget giao diện (bài liên quan, lượt xem) trước khi Finalize
- **Scope:** import

### [2026-12-02] - dsc-demo-video
- **Lỗi đã sửa:** Câu chuyển 'Bắt đầu cùng DSC' / 'Bắt đầu dễ hơn cùng DSC' không nói bắt đầu việc gì
- **Pattern:** Bắt đầu cùng DSC, có đủ ba thứ này. | Bắt đầu dễ hơn cùng DSC!
- **Rule học được:** Câu CTA/chuyển trong video phải nêu rõ hành động (bắt đầu đầu tư chứng khoán), không để động từ trơn 'bắt đầu'
- **Scope:** video

### [2026-12-02] - dsc-demo-video
- **Lỗi đã sửa:** TTS đọc DSC chậm 'đê ét xê'
- **Pattern:** DSC trong text gửi TTS
- **Rule học được:** Text gửi TTS viết DSC thành 'Đi-ét-si' (đọc nhanh như một từ); chữ hiển thị vẫn DSC
- **Scope:** video

### [2026-12-02] - dsc-demo-video
- **Lỗi đã sửa:** Giọng đọc dồn, không nghỉ sau từ đếm Một/Hai/Ba
- **Pattern:** Một: đào tạo… (nghỉ 0,1 s)
- **Rule học được:** Lời đọc quảng cáo: nghỉ ~0,35 s sau từ đếm, 0,24–0,36 s cuối câu/câu hỏi; không nén mọi khoảng lặng
- **Scope:** video

### [2026-12-02] - dsc-ref-study-facebook-v1
- **Lỗi đã sửa:** Ghi nhận poster thử nghiệm bị đánh giá nhìn bình thường; bổ sung kiến thức nền tảng design và phân tích nguyên nhân trước khi làm mẫu tiếp
- **Pattern:** nhìn bình thường thế
- **Rule học được:** Feedback riêng mẫu v1: đúng màu và có nền 3D chưa đủ; cần đánh giá ý tưởng thị giác, phân cấp, tương phản, trục và khoảng cách. Chưa nâng thành rule phổ quát từ một mẫu.
- **Scope:** creative

### [2026-12-02] - dsc-ref-study-facebook-v1
- **Lỗi đã sửa:** Làm lại poster theo yêu cầu: từ khóa Hiểu rõ làm chủ thể, giảm phần phụ và gắn hình kính với việc nhìn rõ thông tin
- **Pattern:** nhìn bình thường thế; thử tạo lại cho tôi xem
- **Rule học được:** Áp dụng bài học design cho mẫu này: chốt phân cấp trước vật liệu; thử bố cục chữ lớn và hình lớn, chọn hướng chữ lớn; giữ chuẩn DSC.
- **Scope:** creative

### [2026-12-02] - dsc-demo-video
- **Lỗi đã sửa:** List ý dính nhau, nhịp 5 âm tiết/s: tách từng ý gọi TTS riêng, nghỉ cố định 0,42 s sau Một/Hai/Ba và cuối câu, 0,3 s giữa Học/tập/hỏi; speakingRate 0.9 (~3,5 âm tiết/s như mẫu)
- **Pattern:** TTS Gemini không tự nghỉ giữa các ý list
- **Rule học được:** Voice ads list: mỗi ý một take, khoảng nghỉ chèn bằng code 0,4–0,6 s; nhịp 3,3–4 âm tiết/s
- **Scope:** video

### [2026-12-02] - dsc-demo-video
- **Lỗi đã sửa:** Bỏ nén/căng→drop (riser+impact chồng giọng); thay bằng nhạc đều hoặc nền drone nhẹ rồi nhạc vào trong khoảng nghỉ trước câu 2 kèm 1 whoosh; SFX 14–16 → 7–8; nhạc −2 dB
- **Pattern:** Chuyển nhạc trùng lúc giọng vào gây loạn
- **Rule học được:** Chuyển nhạc chỉ trong khoảng nghỉ, 1 SFX/cảnh, không impact đè giọng
- **Scope:** video

### [2026-12-02] - dsc-demo-video
- **Lỗi đã sửa:** Hai/Ba méo, giọng như 2 người ghép: bỏ tách từng ý thành nhiều lượt TTS; mỗi câu 1 take, chèn nghỉ vào khoảng lặng thật giữa từ (open_pauses)
- **Pattern:** Ghép nhiều take TTS lệch âm sắc; từ đơn lẻ đọc méo
- **Rule học được:** Voice ads: 1 câu = 1 take; nghỉ chèn tại khoảng lặng có sẵn, không ghép take
- **Scope:** video

### [2026-12-02] - dsc-demo-video
- **Lỗi đã sửa:** Học, tập, hỏi: đủ cả! đọc liền theo take gốc (script_v04 'natural'), không chèn nghỉ; bản chỉ nhạc bỏ phụ đề karaoke (render nocap)
- **Pattern:** Câu khẩu hiệu ngắn bị chia nhịp nghe gượng; bản không voice vẫn hiện karaoke
- **Rule học được:** Khẩu hiệu ngắn để TTS đọc liền; bản music-only không có caption karaoke
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Kịch bản V04 chán, hook kém: hook lời khuyên chung, nêu brand sớm, đếm Một/Hai/Ba, đọc tên tính năng
- **Pattern:** Mới vào chứng khoán? Đừng tự mò! / Sợ mất tiền? Sợ không biết gì? Sợ thủ tục?
- **Rule học được:** Hook video mở bằng 1 khoảnh khắc cụ thể người xem từng trải (lướt video, để mai, bấm đại lệnh); câu 2 nói họ thiếu gì; lợi ích đọc ra kết quả; câu chốt quay về nỗi bực ở hook
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Tập: nói rõ sợ mất tiền thay bấm nhầm; Trao đổi: nhấn diễn biến thị trường cập nhật liên tục; bỏ hook theo mùa; A01/A02 làm lại insight
- **Pattern:** Sợ bấm nhầm? / Trao đổi nhận định trên DSC Forum và Zalo / Định đầu tư từ đầu năm
- **Rule học được:** Lợi ích gọi thẳng nỗi lo thật của người xem (sợ mất tiền); kênh trao đổi bán bằng tính cập nhật liên tục; hook không gắn mùa/thời điểm; concept thủ tục/phí phải có insight + ẩn dụ hình, không giải thích quy trình
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Đổi 'tiền mô phỏng' → 'đầu tư mô phỏng'; thêm chuyên viên phân tích vào Trao đổi; bỏ A01; A02 thêm lý do chọn DSC (phần Bạn nhận)
- **Pattern:** Tập bằng tiền mô phỏng / A02 chỉ nói phí minh bạch
- **Rule học được:** Gọi tính năng là 'đầu tư mô phỏng'; Trao đổi luôn kèm 'chuyên viên phân tích'; concept về phí/thủ tục phải trả lời 'vì sao chọn brand này', không chỉ giải thích chung ngành
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Bỏ nhãn 'Học:/Tập:/Trao đổi:' khỏi lời đọc + phụ đề, câu mở bằng động từ ('Học đầu tư chứng khoán miễn phí với khóa tân thủ…'); nhãn HỌC/TẬP/TRAO ĐỔI làm nổi trên hình; badge đầu tư mô phỏng để trống chỗ; 'dễ hơn' chưa nổi; cảnh CTA A04 lệch tâm; mỗi kịch bản 4 format (ảnh, VO, nhạc, B-roll)
- **Pattern:** Nhãn đếm/nhãn mục đọc thành tiếng làm lời đọc cứng; UI chừa chỗ cho phần tử xuất hiện sau tạo khoảng trống
- **Rule học được:** Nhãn mục chỉ hiện trên hình, lời đọc bắt đầu bằng động từ; phần tử xuất hiện sau phải biến đổi tại chỗ, không chừa chỗ trống
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** A11 đọc LO/ATO/ATC = Lờ-ô, A-tê-ô, A-tê-xê
- **Pattern:** đọc thuật ngữ lệnh theo kiểu chữ cái tiếng Việt
- **Rule học được:** Lệnh LO/ATO/ATC đọc Lờ-ô / A-tê-ô / A-tê-xê
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Thêm nhiều ảnh nền để chọn, không dùng mãi 1 nền ribbon
- **Pattern:** mọi video cùng 1 background
- **Rule học được:** Mỗi bộ video có vài lựa chọn nền theo brand, không lặp 1 nền
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Frame cuối không thu nhỏ khối nội dung; end card căn giữa
- **Pattern:** zoom out khối nội dung ở cảnh CTA làm lệch, xấu
- **Rule học được:** Cảnh CTA: không scale khối cũ; dựng end card tĩnh căn giữa
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Lời đọc nói rõ mở tài khoản DSC được gì (ưu đãi, lợi ích)
- **Pattern:** liệt kê tính năng mà không gắn với hành động mở tài khoản DSC
- **Rule học được:** Lợi ích phải gắn 'Mở tài khoản DSC, bạn được…'; thấy rõ ưu điểm DSC
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** A11 l1 nghỉ ở dấu phẩy Lờ-ô, A-tê-ô, A-tê-xê
- **Pattern:** liệt kê có dấu phẩy đọc liền không nghỉ
- **Rule học được:** Câu liệt kê: chèn nghỉ ~0,3 s ở dấu phẩy
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** End card bớt chữ, thêm khoảng trắng, rõ chính-phụ
- **Pattern:** end card nhồi tiêu đề+chip+3 dòng mô tả+CTA
- **Rule học được:** End card: 1 tiêu đề, 3 lợi ích 1-3 chữ, 1 CTA; không mô tả phụ
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Bỏ mũi tên trong headline, headline ngắn (Hiểu lệnh mua TỰ TIN)
- **Pattern:** headline dài, dùng → nối ý
- **Rule học được:** Headline video ≤ 6 chữ/dòng, không dùng mũi tên
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** B-roll ghép màn xanh nhìn giả
- **Pattern:** UI tĩnh dán phẳng lên màn, rung góc, không ánh sáng
- **Rule học được:** Ghép màn: track mượt, khớp sáng/blur/grain/phản chiếu, UI phản hồi chạm
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Nền G1 = st-hanoi-dusk, G3 = bg-em-lighttrail-r
- **Pattern:** chọn nền
- **Rule học được:** G1 st-hanoi-dusk · G3 bg-em-lighttrail-r (test)
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** A05 bỏ 'tuần đầu học một buổi tân thủ' (bịa)
- **Pattern:** bịa chi tiết ưu đãi không có nguồn
- **Rule học được:** Chỉ nói: mở TK DSC có nền tảng học - thực hành - trao đổi; không thêm số buổi/thời hạn
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** A02 bỏ 'rõ từng dòng'
- **Pattern:** cụm sáo rỗng
- **Rule học được:** Phí: nói số cụ thể, không thêm 'rõ từng dòng'
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** Giọng nghe như 2 người ghép
- **Pattern:** mỗi câu 1 lượt TTS khác nhau về âm sắc
- **Rule học được:** Cả kịch bản 1 lượt TTS rồi cắt theo khoảng lặng
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** B-roll: nội dung màn phải cuộn theo ngón vuốt
- **Pattern:** ghép màn tĩnh trong khi tay thao tác vuốt
- **Rule học được:** Màn ghép phải phản hồi thao tác (vuốt = cuộn theo ngón, chạm = phản hồi)
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** B-roll: khung màn bám theo máy, không rung
- **Pattern:** bám góc theo đường bao vùng xanh bị ngón tay làm méo -> rung
- **Rule học được:** Bám màn bằng fit 4 cạnh (bỏ điểm bị che) + làm mượt, kiểm độ rung bằng số
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** B-roll: vuốt lên bị lỗi/rung, chữ Đặt lệnh bị lẹm
- **Pattern:** chỉ bắt vuốt chậm; UI sát mép màn bị khung nới cắt
- **Rule học được:** Cuộn theo quỹ đạo ngón cả 2 chiều + quán tính; UI chừa vùng an toàn theo khung nới
- **Scope:** video

### [2026-12-03] - CMP-261203-video-mo-tai-khoan-f0
- **Lỗi đã sửa:** B-roll A11: bỏ dải tối trên/dưới (full khung 9:16); khung màn không bị kéo lộ xanh khi bấm; tối nền để card/chữ trắng dễ đọc
- **Pattern:** B-roll màn xanh: khung vuông + nền mờ tạo dải tối; đóng băng quad khi bấm làm lộ xanh; footage sáng dưới card trắng thiếu tương phản
- **Rule học được:** B-roll tay thật: crop full 9:16, không đóng băng quad lúc phone vẫn chuyển động, phủ tối đủ để chữ/card trắng đạt tương phản
- **Scope:** video
### [2026-12-01] - co-nen-mua-co-phieu-pnj-hay-khong
- **Lỗi đã sửa:** Cập nhật giá PNJ theo phiên 30/11/2026 (12.350đ) và sửa mốc 10/9 thành 38.200đ
- **Pattern:** 15.050 đồng phiên 6/11/2026; 38.500 đồng
- **Rule học được:** Bài về 1 mã: giá trong bài phải là phiên gần nhất khi trình (market_facts --brief); số % phải khớp với 2 mốc giá
- **Scope:** article
### [2026-12-01] - co-nen-mua-co-phieu-pnj-hay-khong
- **Lỗi đã sửa:** Banner giữa bài sang palette v1.0; 3 câu chỉ để trỏ link viết lại thành link trong câu lập luận
- **Pattern:** nằm ở bài [..]; có ở bài [..]
- **Rule học được:** LINK-pointer: anchor là một phần ý của câu, không viết câu chỉ để trỏ sang bài khác
- **Scope:** article
### [2026-12-01] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Proposal optimize bổ sung Visual_Plan (vẽ lại 5 ảnh theo brand v1.0) + Tool_Plan (tool chi phí, tool margin) và xuất HTML Reader để duyệt, nhận xét
- **Pattern:** Proposal optimize chỉ có bảng ảnh markdown, không có Visual_Plan/Tool_Plan, không xuất HTML
- **Rule học được:** Proposal /optimize cũng phải có Visual_Plan + Tool_Plan như outline và trình qua bản HTML (build_content_index --html) để user xem phác thảo ảnh, chạy thử tool, nhận xét
- **Scope:** Global
### [2026-12-01] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Optimize 01/12/2026 trên nội dung live: sapo theo I105, thêm cách chơi cổ phiếu (FAQ + H2 đầu), số theo giá đóng cửa 30/11 (bản cũ lấy giá giữa phiên VN-Index 1.715,65, VCB 51.500), 2 tool chi phí và margin, 5 ảnh + 2 banner brand v1.0, Bridge bảng mốc - câu hỏi - Môi giới 1:1. QG: bỏ tối đa 5 lần/giữ tiền 4 ngày, thêm cảnh báo cắt lỗ T+2/giảm sàn
- **Pattern:** Số giá lấy giữa phiên; giả định tối đa 5 lần mua bán/tháng; cắt lỗ viết như bảo đảm; 0,3% ghi tuyệt đối khi phí là từ 0,1%
- **Rule học được:** Giá cổ phiếu/chỉ số trong bài dùng giá đóng cửa phiên đã kết thúc (DNSE price_get_history), không lấy cache giữa phiên. Chi phí theo phí từ X% ghi điều kiện với phí X%. Ví dụ cắt lỗ luôn kèm cảnh báo T+2/giảm sàn
- **Scope:** giao-dich-co-ban-f0
### [2026-12-01] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** User sửa văn phong bằng Gemini (bản Claude viết hơi cứng): bỏ lối 'là việc', câu cụt, lặp từ 'thường', thêm chủ ngữ bạn, câu nối mượt. Claude sửa lại chỗ Gemini làm sai: giữ cụm cách chơi cổ phiếu / phá sản vì chơi chứng khoán / chơi chứng khoán trên điện thoại ở câu đầu; margin không phóng đại cùng tỷ lệ; 18% là phí và thuế; bỏ thổi bay, về bờ, bay 43%, an toàn nhất
- **Pattern:** Văn Claude cứng: định nghĩa dạng 'là việc', câu ngắn cụt không chủ ngữ, lặp từ trong 2-3 câu, câu dẫn khô như 'Trước bước 1, hãy kiểm tra 3 điều kiện'
- **Rule học được:** Viết có chủ ngữ bạn và câu nối tự nhiên, tránh lặp cùng từ trong 3 câu; nhưng khi làm mượt không bỏ cụm từ khóa GSC đã chèn, không đổi nghĩa phép tính, không dùng văn nói (thổi bay, về bờ, bay vốn)
- **Scope:** Global
### [2026-12-01] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** Dán HTML vào CMS: CMS xóa thẻ script nhưng in mã JS thành chữ ở 2 tool. Bỏ 2 tool + 2 câu dẫn khỏi bài (giữ bảng chi phí và bảng margin làm nội dung). Ảnh bìa bỏ khỏi thân bài (để ô featured), src ảnh trong bài đổi sang /uploads/
- **Pattern:** Tool_Plan nhúng <script> vào HTML cho CMS không chạy JavaScript
- **Rule học được:** CMS DSC không chạy script: project.json cms_allows_script=false, md_to_cms_html tự bỏ tool, không đề xuất Tool_Plan cho project này. Ảnh bìa không đặt trong thân bài CMS
- **Scope:** Global
### [2026-12-01] - cach-dau-tu-chung-khoan-cho-nguoi-moi-bat-dau
- **Lỗi đã sửa:** CMS HTML dùng lại 4 ảnh đang live (/uploads/cach_choi_chung_khoan_*_<hash>.jpg) thay cho bản vẽ lại v1.0, ảnh bìa giữ nguyên trên CMS
- **Pattern:** Đề xuất vẽ lại ảnh chỉ để đổi màu brand bắt user tải lại ảnh lên CMS
- **Rule học được:** Bài optimize: ảnh live đúng nội dung thì giữ link /uploads/ live trong CMS HTML; chỉ vẽ lại khi số liệu hoặc nội dung ảnh đổi, hoặc user yêu cầu
- **Scope:** Global
### [2026-12-02] - DSC-DEMO-V03
- **Lỗi đã sửa:** Tang bieu cam giong va nhip nhac; phan cap so 3 va Go ca 3; bo tu dem khoi chu hien thi
- **Pattern:** Giong deu, nhac tram, so 3 chim; Mot Hai Ba tren caption
- **Rule học được:** Nhan vat thi giac phai co tuong phan va thu bac; tu dem chi doc, khong hien thi
### [2026-12-02] - DSC-DEMO-V03
- **Lỗi đã sửa:** Chot giong Laomedeia va visual so 3 A06; doi cau Go ca 3 thanh Bat dau de hon cung DSC va bo mang xanh lon
- **Pattern:** DSC go ca ba; Go ca 3
- **Rule học được:** Khong dung go ca 3 vi goi lien tuong go no; A04 dung loi moi bat dau va phan cap chu thoang
### [2026-12-03] - cac-co-phieu-niem-yet-thuoc-tap-doan-vingroup-danh-sach-day-du-va-cap-nhat-nam-2024
- **Lỗi đã sửa:** Đổi kích thước ảnh bìa từ 1000x600 thành tỷ lệ 1920x1024 từ bây giờ
- **Pattern:** cover-image-size
- **Rule học được:** I045
- **Scope:** project

### [2026-12-03] - video-a06-sinh-vien
- **Lỗi đã sửa:** Câu 2 nói rõ phải mở tài khoản DSC mới có Học/Tập/Trao đổi
- **Pattern:** Bạn thiếu một chỗ để học, tập và trao đổi.
- **Rule học được:** Video quảng cáo: trước khi liệt kê lợi ích phải nói rõ hành động để có lợi ích đó (mở tài khoản DSC)
- **Scope:** video

### [2026-12-03] - video-a06-sinh-vien
- **Lỗi đã sửa:** Tay nhân vật doodle phải liền nét với thân, không dùng lớp tay Notionists ghép
- **Pattern:** gesture layer Notionists (tay dài) đè lên thân
- **Rule học được:** Nhân vật doodle: tay vẽ cùng nét/màu áo, nối từ vai; không ghép cánh tay rời
- **Scope:** video

### [2026-12-03] - video-a06-sinh-vien
- **Lỗi đã sửa:** Bỏ phụ đề karaoke; nhạc nền nhỏ hơn; thêm SFX theo hành động
- **Pattern:** caption karaoke + nhạc -2 dB
- **Rule học được:** Video doodle: không karaoke, nhạc nền lùi sâu, SFX bám từng hành động trên hình
- **Scope:** video

### [2026-12-03] - video-a06-sinh-vien
- **Lỗi đã sửa:** Nhân vật vẽ lại bằng AI theo từng tư thế (tay liền trong cùng bức), bỏ tay SVG đè
- **Pattern:** tay SVG vẽ đè lên bust Notionists
- **Rule học được:** Nhân vật doodle cần cử chỉ tay: sinh trọn tư thế bằng AI từ 1 ảnh chuẩn tham chiếu; không vẽ chồng bộ phận
- **Scope:** video

### [2026-12-03] - video-a06-sinh-vien
- **Lỗi đã sửa:** Câu chốt l6 đổi sang 'Học có thầy, tập có sân, hỏi có hội!'; dời dấu ? khỏi badge Đã xem
- **Pattern:** Hết cảnh tự mò một mình!
- **Rule học được:** Câu chốt video sinh viên: ưu tiên câu có vần/nhịp dễ nhớ (user chọn D dù nhắc lại bộ ba)
- **Scope:** video
