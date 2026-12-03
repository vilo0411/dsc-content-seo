# Quà từ video "Claude Code SEO": khung CLAUDE.md 3 tầng và checklist trang SEO chuẩn mới

Đây là tài liệu đi kèm video "Claude Code SEO: Cách Mình Chạy Cả Phòng SEO Bằng AI" trên kênh YouTube Vincent Do. Tài liệu gồm 2 phần bạn dùng được ngay:

> 1. **Khuôn mẫu:** khung file CLAUDE.md 3 tầng, cấu trúc thư mục và bộ prompt mẫu, để bạn dựng bộ máy Claude Code của riêng mình.  
> 2. **Checklist:** checklist 5 lớp của một trang SEO chuẩn mới và checklist 6 lỗi AI hay mắc, kèm khâu bắt từng lỗi.

Skill audit onpage (bộ thứ 3 trong video) là file .zip riêng, link ở phần mô tả video.  
Bạn tạo bản sao của tài liệu này để điền thông tin riêng: **Tệp → Tạo bản sao**.

## Phần 1\. Khuôn mẫu: bộ setup Claude Code 3 tầng

### 3 tầng bạn cần nhớ

| Tầng | Là gì | Claude dùng để làm gì   |
| :---- | :---- | :---- |
| 1\. Ngữ cảnh, luật, bài mẫu | File CLAUDE.md, file giọng viết, thông tin công ty, 2–3 bài mẫu | Đọc trước mọi việc, nên bài nào cũng theo cùng một chuẩn |
| 2\. Mỗi trạm một workflow | Mỗi việc (research, dàn ý, viết, kiểm số, ảnh, humanize) là một thư mục có skill, quy trình, checklist, giải thích, script kiểm | Sai ở trạm nào thì sửa trạm đó, không phải viết lại cả prompt dài |
| 3\. Cổng nối website | MCP, CLI, backup, staging, trang duyệt trước khi ghi | Chạm website thật nhưng chưa bấm Duyệt thì không chữ nào lên web |

Bạn có thể hình dung như tuyển một nhân sự giỏi mới vào công ty. Người đó giỏi, nhưng chưa biết sản phẩm, giọng viết và quy trình của bạn. Tầng 1 là sổ tay nhân viên mới. Tầng 2 là quy trình từng việc. Tầng 3 là chữ ký duyệt trước khi hàng ra khỏi kho.

### Cấu trúc thư mục gợi ý

du-an-seo/  
├── CLAUDE.md                  ← Claude đọc file này đầu tiên (Tầng 1\)  
├── 00-context/  
│   ├── cong-ty.md             ← sản phẩm, khách hàng, điểm khác biệt  
│   ├── giong-viet.md          ← xưng hô, từ nên dùng, từ cấm  
│   └── bai-mau/               ← 2–3 bài tốt nhất của bạn  
├── 01-research/               ← mỗi thư mục là một trạm (Tầng 2\)  
├── 02-dan-y/  
├── 03-viet-bai/  
├── 04-kiem-so/  
├── 05-anh/  
├── 06-humanize/  
└── 07-len-web/                ← cổng nối website (Tầng 3\)

Bắt đầu từ tầng 1: một file luật và hai bài mẫu. Sau đó dựng 2 trạm đầu (research, dàn ý) để học cách làm, rồi mới dựng tiếp các trạm sau.

### Khung CLAUDE.md (chép vào file, thay chỗ trong ngoặc vuông)

\# \[Tên dự án\] — luật cho Claude

Đọc file này đầu tiên mỗi phiên. File này nói bạn là ai, làm theo thứ tự nào và dừng ở đâu.

\#\# 1\. Bạn là ai trong dự án

\- Vai trò: content writer và người vận hành quy trình SEO cho \[tên công ty / website\].  
\- Người đọc bài: \[ai, làm nghề gì, đang gặp vấn đề gì\].  
\- Mục tiêu của bài: \[ví dụ: người đọc hiểu và để lại thông tin tư vấn\].

\#\# 2\. Đọc gì trước khi làm (Tầng 1\)

\| Việc \| Đọc trước \|  
\|---\|---\|  
\| Mọi việc \| \`00-context/cong-ty.md\`, \`00-context/giong-viet.md\` \|  
\| Viết bài \| 2 bài trong \`00-context/bai-mau/\`, đọc hết bài \|  
\| Sửa bài cũ \| Bài đang đăng \+ dữ liệu Search Console nếu có \|

\#\# 3\. Luật không đổi

1\. Xưng \[mình / tôi / chúng tôi\], gọi người đọc là \[bạn / anh chị\].  
2\. Không bịa số và nguồn. Số nào không tìm được nguồn gốc thì ghi \[cần nguồn\] và dừng.  
3\. Không hứa kết quả: không "top 1", "cam kết", "hoàn tiền".  
4\. Không tự đăng lên website. Mọi thay đổi trên web phải qua trang duyệt.  
5\. \[Luật riêng của bạn: ví dụ không nhắc tên đối thủ, đơn vị đo dùng mm\].

\#\# 4\. Bảng chọn trạm (Tầng 2\)

\| Lệnh của người dùng \| Thư mục trạm \| Skill \| Đầu ra \| Dừng khi \|  
\|---\|---\|---\|---\|---\|  
\| research \[từ khoá\] \| \`01-research/\` \| \[tên skill\] \| \`01-research/\[slug\].md\` \| Đủ từ khoá, SERP, khoảng trống \|  
\| dàn ý \[slug\] \| \`02-dan-y/\` \| \[tên skill\] \| \`02-dan-y/\[slug\].md\` \| Người duyệt dàn ý \|  
\| viết \[slug\] \| \`03-viet-bai/\` \| \[tên skill\] \| \`03-viet-bai/\[slug\].md\` \| Đủ section theo dàn ý \|  
\| kiểm số \[slug\] \| \`04-kiem-so/\` \| \[tên skill\] \| Báo cáo claim \| Còn claim chưa có nguồn thì không chuyển bước \|  
\| ảnh \[slug\] \| \`05-anh/\` \| \[tên skill\] \| Media plan \+ ảnh \| Người soát ảnh và chữ trên ảnh \|  
\| humanize \[slug\] \| \`06-humanize/\` \| \[tên skill\] \| \`06-humanize/\[slug\].md\` \| Chỉ sửa câu chữ, không đổi ý \|  
\| lên web \[slug\] \| \`07-len-web/\` \| \[tên skill\] \| Bản nháp trên site \| Người bấm Duyệt \|

Không bỏ trạm. Thứ tự: research → dàn ý → viết → kiểm số → ảnh → humanize → lên web.

\#\# 5\. Cổng nối website (Tầng 3\)

\- Công cụ nối: \[MCP / WP-CLI / API của CMS\].  
\- Trước khi ghi: backup, làm trên staging nếu có.  
\- Dựng trang duyệt: cột trái chữ đang chạy, cột phải chữ đề xuất. Chỉ ghi phần người đã bấm Duyệt.  
\- Website không cấp quyền thì dừng ở file đã sửa, người dán tay.

\#\# 6\. Tự kiểm trước khi báo xong

\- ☐ Đúng giọng trong \`giong-viet.md\`.  
\- ☐ Mọi số có nguồn.  
\- ☐ Đạt checklist của trạm. Chưa đạt thì tự sửa tối đa 2 vòng, vẫn chưa đạt thì dừng và báo đúng mục.

### Khung một trạm (Tầng 2\)

Mỗi trạm đủ 5 thứ:

| \# | Thứ | Nằm ở đâu | Ví dụ ở trạm kiểm số   |
| :---- | :---- | :---- | :---- |
| 1 | Skill: làm gì, khi nào, ranh giới | SKILL.md | "Kiểm là đối chiếu với nguồn gốc, không phải viết lại câu" |
| 2 | Quy trình | Các bước trong SKILL.md | Tìm claim → phân loại → tìm nguồn → kiểm → xử lý |
| 3 | Checklist | Cuối SKILL.md | Kết quả chỉ có 3 loại: ĐẠT, CẦN XEM, CẦN SỬA |
| 4 | Giải thích | Thư mục references/ | Cách kiểm từng loại số, nguồn tin cậy theo ngành |
| 5 | Script kiểm | Thư mục scripts/ | Còn claim chưa kiểm thì script báo lỗi, bài không sang bước sau |

### Prompt mẫu theo từng lớp và tầng

| \# | Dùng khi | Prompt   |
| :---- | :---- | :---- |
| P01 | Viết bài | Viết bài \[từ khoá\] theo dàn ý đã duyệt. Đánh dấu chỗ cần ảnh thật, sơ đồ, công cụ tương tác và link nội bộ. |
| P02 | Kiểm số | Kiểm mọi con số trong bài với nguồn gốc. Không tìm thấy nguyên văn thì dừng, không tự sửa. |
| P03 | Ảnh | Lập media plan cho bài: mỗi H2 một ảnh. Ghi ảnh thật cần tìm hay sơ đồ dựng bằng SVG, kèm alt và caption. |
| P04 | Công cụ | Bài này người đọc cần tự tính gì? Đề xuất 1 công cụ nhỏ bằng HTML, có bảng tĩnh dự phòng khi script không chạy. |
| P05 | Link nội bộ | Tìm các trang nên link về \[URL đích\]. Với mỗi trang, trích câu trước và sau chỗ đặt link, đề xuất anchor. Chưa sửa gì trên web. |
| P06 | Tốc độ | Đo PageSpeed trang này 3 lượt, lấy trung vị. Liệt kê lỗi theo mức ảnh hưởng, đề xuất cách sửa. Làm trên staging trước. |
| P07 | Tầng 1 | Đọc CLAUDE.md và 2 bài mẫu trong bai-mau trước khi viết. Ghi lại 3 điểm giọng viết bạn sẽ theo. |
| P08 | Tầng 2 | Chạy trạm kiểm số cho bài \[slug\]. Báo claim nào chưa có nguồn. |
| P09 | Tầng 3 | Dựng trang duyệt cho các thay đổi này. Chưa ghi gì lên web. |

## Phần 2\. Checklist 5 lớp của một trang SEO chuẩn mới

Viết chữ giờ gần như không tốn tiền, ai cũng có bài 3.000 chữ. Thứ khó chép là số được kiểm, hình thật, công cụ, link đúng chỗ và trang tải nhanh. Không phải bài nào cũng cần đủ 5 lớp: bài tin tức ngắn có 2 lớp đầu là đủ.

### Lớp 1\. Chữ có số được kiểm

> * ☐ Mỗi con số, trích dẫn trong bài có nguồn gốc (tổ chức, tài liệu, năm) nêu ngay trong câu.  
> * ☐ Số lấy từ nguồn gốc, không lấy từ bài viết lại của bên thứ ba.  
> * ☐ Trích ý kiến chuyên gia thì đọc lại ý đó có ủng hộ hay nói ngược kết luận của bài.  
> * ☐ Số nội bộ (giá, doanh số, số khách) do người trong công ty soát, máy không kiểm được.  
> * ☐ Còn số chưa kiểm thì bài chưa được đăng.

### Lớp 2\. Hình thật và sơ đồ

> * ☐ Mỗi H2 có một hình đúng ý heading, không lấy ảnh kho cho có.  
> * ☐ Ảnh người, ảnh sản phẩm là ảnh chụp thật. Không dùng ảnh AI có da quá mịn, nhìn là biết AI.  
> * ☐ Sơ đồ có chữ tiếng Việt thì dựng bằng SVG hoặc HTML để chữ không sai dấu. Có bản cho máy tính và bản cho điện thoại.  
> * ☐ Ảnh lấy từ YouTube, Pinterest hay website khác đã kiểm quyền sử dụng trước khi đăng.  
> * ☐ Ảnh có alt tả đúng nội dung, caption thêm thông tin, file .webp dưới 150 KB.

### Lớp 3\. Công cụ người đọc bấm được, và onpage

> * ☐ Bài có một công cụ nhỏ giúp người đọc tự ra con số của mình, khi ý định tìm kiếm cần việc đó (ví dụ: nhập kích thước tường ra số tấm cần mua).  
> * ☐ Ngay sau công cụ có bảng tĩnh dự phòng: script không chạy thì nội dung vẫn đủ.  
> * ☐ Công cụ chạy được trên điện thoại.  
> * ☐ Không làm công cụ trang trí. Công cụ không đúng việc người đọc cần chỉ làm trang nặng hơn.  
> * ☐ Onpage đạt: URL, title, meta, H1, H2 theo checklist P-series (chạy skill onpage đi kèm video).

### Lớp 4\. Link nội bộ có ngữ cảnh

> * ☐ Link nằm trong câu trả lời đúng ý, không chỉ ở menu hay chân trang.  
> * ☐ Trước khi đặt link, câu văn đã nhắc tới chủ đề của trang đích.  
> * ☐ Anchor là từ khoá của trang đích hoặc biến thể có trong trang đích.  
> * ☐ Không link qua URL có redirect, link thẳng tới trang đích.  
> * ☐ Máy chỉ đề xuất chỗ đặt link. Người đọc lại câu trước và sau rồi mới chốt.

### Lớp 5\. Tốc độ trang

> * ☐ Đo PageSpeed 3 lượt, lấy trung vị. Điểm trên điện thoại dao động theo lượt đo.  
> * ☐ Core Web Vitals đạt: LCP dưới 2,5 giây, INP dưới 200 ms, CLS dưới 0,1.  
> * ☐ Không còn URL trả lỗi 500 hay 404 trong link nội bộ.  
> * ☐ Ảnh nặng thay bằng WebP, sơ đồ thay bằng SVG. Ảnh dưới màn đầu tải chậm (loading="lazy").  
> * ☐ Sửa trên staging hoặc có backup trước khi đụng website đang chạy.

## Phần 3\. Checklist 6 lỗi AI hay mắc, và khâu bắt

AI viết rất tự tin, kể cả khi sai. Mỗi lỗi dưới đây cần một khâu bắt riêng trong quy trình.

| \# | Lỗi AI hay mắc | Khâu bắt   |
| :---- | :---- | :---- |
| 1 | Bịa số, bịa nguồn | Trạm kiểm số: tìm nguyên văn ở nguồn gốc, không thấy thì dừng |
| 2 | Trích nguồn yếu, trích người nói ngược kết luận của bài | Người duyệt bản nháp đọc lại từng trích dẫn |
| 3 | Dàn ý lệch ý định tìm kiếm | Cổng duyệt dàn ý trước khi viết |
| 4 | Ảnh AI lộ, chữ trên ảnh sai dấu | Media plan \+ người soát từng ảnh |
| 5 | Link đặt sai ngữ cảnh | Báo cáo link có câu trước, câu sau \+ biên tập viên chốt |
| 6 | Ghi đè chữ đang chạy trên website | Trang duyệt: chưa bấm Duyệt thì không ghi |

3 chỗ con người luôn phải quyết:

> 1. Chọn cụm chủ đề nào để ra khách hàng.  
> 2. Duyệt dàn ý, thêm số liệu và trải nghiệm thật.  
> 3. Bấm Duyệt trước khi bất cứ chữ nào lên website.

## Muốn đi sâu hơn

Bộ khung này là phần nền. Cách dựng đủ các trạm, viết skill cho từng trạm và nối website an toàn được hướng dẫn trong các khoá học của The AI Growth tại theaigrowth.io.  
Checklist P-series và cách làm trong tài liệu do đội ngũ GTV SEO đúc kết từ dự án thật. Tài liệu không cam kết thứ hạng hay lượng truy cập: kết quả phụ thuộc ngành, đối thủ và mức đầu tư của từng website.