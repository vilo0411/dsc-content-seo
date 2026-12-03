# Hướng dẫn thiết kế poster social và campaign DSC

Ngày tạo: 02/12/2026. Dùng cùng [thư viện ref](index.html), [DESIGN.md](../DESIGN.md), [brand.json](../brand.json) và quy trình `/creative`. Các hướng dưới đây là đề xuất thiết kế rút từ ảnh đã xem, chưa có bằng chứng cải thiện CTR hay chuyển đổi.

## 1. Các kỹ thuật nên học

Trước khi chọn vật liệu/ánh sáng, đọc [nền tảng design áp dụng cho DSC](design-foundations-dsc.md). Chốt thông điệp, thứ tự nhìn và thử hai hướng khối xám (chữ làm chủ thể / hình làm chủ thể), rồi mới phát triển một hướng thành ảnh. Không lấy một nền 3D đúng màu làm bằng chứng rằng ý tưởng hoặc bố cục đã tốt.

| Ref | Quan sát trên ảnh | Cách chuyển sang DSC | Thành phần không chuyển sang |
|---|---|---|---|
| P01 | Lưới chia ô, vật thể kim loại vượt ranh giới ô, bề mặt kính mờ tạo lớp trước/sau | Một dải kính xanh xuyên qua 2–3 vùng; chữ vẫn nằm trên một lưới căn rõ | Đồng xu, ký hiệu tiền, nền đỏ, phối serif |
| P03 | Điện thoại chiếm phần lớn một bên; các thẻ nhỏ nghiêng tạo nhịp; ánh sáng dưới chủ thể | Khối kính xanh làm tâm điểm; nếu nói về thao tác app, ghép ảnh DSC thật và giới hạn thẻ phụ | Logo/app đối thủ, tay người trong ảnh gốc, các con số của mẫu |
| P04 | Spotlight từ trên, một vùng sáng trung tâm và các lớp tối quanh rìa | Dùng spotlight làm nổi bề mặt trừu tượng; dành vùng tối sạch cho tiêu đề | Mũi tên tăng giá, bóng trader và màn hình gợi lợi nhuận |
| P05 | Đường chéo dẫn mắt; vật thể phía trước, nhân vật phía sau; tiêu đề giữ một góc ổn định | Học độ sâu do che khuất và hướng chéo; dùng mảng kính thay nhân vật | Màu tím, người thật, logo, số ngày và nội dung sản phẩm ngoại |
| P09 | Công tắc quá khổ là một ẩn dụ đơn giản; nhãn chức năng gom quanh chủ thể; CTA tách thành một hàng | Chuyển ý “bắt đầu” thành khe sáng mở giữa hai lớp kính; một cụm chức năng hoặc một ảnh app thật | Công tắc như giao diện DSC nếu sản phẩm không có; các đồ thị/tiền và nội dung đối thủ |
| P10 | Các thẻ xếp lớp trong một vật chứa; cạnh sáng làm tách bề mặt; khối chữ nằm phía trên | Dùng các phiến kính trừu tượng biểu đạt thứ tự thông tin; slide giáo dục dùng số/chữ HTML | Tên hạng tài khoản, ưu đãi hay dịch vụ không có ở DSC; màu cam/vàng ngoài theme được phép |

ID trên chỉ những ảnh đã xem trực tiếp. Ghi chú các ảnh còn lại nằm ở gallery và manifest sau khi kiểm tra. Dáng vẻ 3D trong ảnh không xác nhận tác giả đã dùng phần mềm dựng 3D nào.

## 2. Dựng chiều sâu có chủ đích

**Chủ thể.** Một ảnh có một vật thể chính hoặc một cụm gắn kết. Thu nhỏ ảnh về màn hình điện thoại: cần nhận ra ý chính trước khi đọc dòng phụ. Không thêm biểu tượng tài chính chỉ để lấp khoảng trống.

**Ba lớp.** Nền ambient mờ → chủ thể có cạnh và bề mặt rõ → một lớp tiền cảnh nhỏ nếu cần. Dùng che khuất, độ lớn và độ nét để tạo khoảng cách; tránh nhiều lớp trong suốt chồng lên vùng chữ.

**Vật liệu.** Mỗi concept chọn một vật liệu chính: kính xanh mờ, khối mềm xanh hoặc dải lụa theo DESIGN.md. Vật liệu phụ chỉ giúp tách lớp. Không làm mọi thứ cùng phát sáng hoặc phản chiếu như kim loại.

**Ánh sáng.** Một hướng sáng chính, một ánh viền nhẹ nếu cần. Bloom tập trung ở cạnh chủ thể; vùng chữ cần tương phản ổn định. Chỉ dùng token màu/gradient trong brand.json; không lấy màu mẫu.

**Phối cảnh.** Cùng một cụm phải có cùng hướng nhìn và bóng đổ. Tránh ghép thẻ chính diện lên thiết bị có góc nghiêng mà không biến đổi phối cảnh. Với ảnh app thật, giữ đúng nội dung và tỉ lệ; không dùng AI bịa giao diện hoặc số dư.

**Đồ họa phẳng.** Grid, đường phân chia, nhãn và thanh tiến trình là phần cấu trúc. Mỗi đường nối phải biểu đạt quan hệ cụ thể; không dùng mạng nối trang trí. Bỏ bớt chi tiết khi thu nhỏ thấy chủ thể mất nét.

## 3. Sáu bố cục để bắt đầu

Các tỷ lệ dưới đây là điểm xuất phát để thử, không phải quy chuẩn mới. Chuẩn chữ/khoảng trống theo DESIGN.md; chữ tiếng Việt và logo luôn dựng thật bằng công cụ thiết kế.

| Hướng | Bố trí | Phù hợp | Ánh xạ engine hiện có |
|---|---|---|---|
| Chủ thể lệch phải | Khối chữ bên trái khoảng 40–50% khung; chủ thể ở phải và hơi tràn mép | Poster sản phẩm, bìa campaign | `kv-left` nghĩa là vùng trống/chữ bên trái |
| Chủ thể lệch trái | Đảo hướng sáng và vùng chữ để có bố cục cân đối mới | Biến thể cùng concept | `kv-right` nghĩa là vùng trống/chữ bên phải |
| Chủ thể dưới tiêu đề | Tiêu đề trên; vật thể chính phía dưới; dòng CTA có khoảng cách riêng | Một thông điệp nổi bật | `kv-center`, cần kiểm vùng trống thực tế của ảnh |
| Các lớp có thứ tự | Một cụm phiến kính có lớp trước/sau; tối đa vài nhãn ngắn, không biến thành dashboard | Giải thích khái niệm hoặc tiến trình | KV làm nền; thông tin nhiều chuyển thành `steps`/carousel |
| Luận điểm và bằng chứng | Tiêu đề lớn + một ảnh app DSC thật hoặc một sơ đồ cần thiết | Giáo dục và tính năng có thể kiểm chứng | `thesis`, `hero` hoặc `rows` tùy lượng thông tin |
| Một con số có nguồn | Con số là điểm nhìn chính; khối hỗ trợ rất ngắn, điều kiện đủ đọc | Thời gian, lịch, thông báo; claim sản phẩm chỉ khi đã xác minh | `bignum`; không dùng `gold3d` vàng cho bài thường |

Không ép mọi poster thành nền tối. Social giáo dục nên xen kẽ nền trắng/mint và sơ đồ rõ theo S02/S03 ở `knowledge/4-channels/social/visual-styles.md`. Dùng 3D khi nó giúp diễn đạt ý, không đặt 3D vào mọi slide.

## 4. Phân cấp chữ và khoảng thở

Chọn một tiêu đề ngắn từ copy đã duyệt, ngắt dòng theo cụm nghĩa tiếng Việt. Nhấn một cụm bằng weight hoặc màu hợp lệ. Plus Jakarta Sans là font chính; không mượn serif, script hay font hẹp của ref.

Tối đa ba cấp chữ. Badge chỉ xuất hiện nếu giúp nhận diện nội dung; không mặc định phải có cả badge, script, sub và CTA. Vùng chủ thể có nhiều cạnh sáng thì chuyển chữ sang vùng tối hoặc dùng scrim từ nền. Không thu nhỏ chữ để nhồi thêm thông tin.

Xem bản đầy đủ, bản 390px và thumbnail. Nếu tiêu đề chỉ đọc được khi phóng to hoặc CTA chìm vào glow, cần sửa bố cục trước khi sửa hiệu ứng. Chú thích điều kiện có thể lớn hơn mức tối thiểu trong guideline nếu bản điện thoại khó đọc.

## 5. Từ một ảnh sang cả campaign

Giữ cùng ý tưởng, vật liệu, hướng ánh sáng, vị trí logo và cách phân cấp chữ. Thay góc nhìn, độ lớn, điểm cắt và nền sáng/tối theo nhiệm vụ của từng ảnh. Không chỉ thay headline trên cùng một nền.

Ví dụ một bộ giới thiệu kiến thức: bìa có một khối kính xanh mở lớp → slide cơ chế dùng sơ đồ phẳng → slide đối chiếu dùng hai cột → slide kết đưa lại một phần khối kính. Đây là khung đề xuất; nội dung cụ thể vẫn lấy từ brief/copy đã duyệt.

Làm ảnh chính 4:5 trước, kiểm logo/chữ rồi mới bố trí lại 1:1, 9:16 và ngang. Không crop tự động khi làm mất chủ thể hoặc vùng chữ. `creative.py adapt` hỗ trợ tạo biến thể nhưng từng khổ vẫn cần QA mắt; dùng safe zone hiện có và kiểm lại yêu cầu nền tảng lúc xuất bản.

## 6. Hướng phát triển motion

Chưa có clip chuyển động được xác minh từ những nguồn đang xem. Các ý sau là đề xuất phát triển từ bố cục tĩnh, không phải mô tả animation của tác giả.

| Mục đích | Chuyển động gợi ý | Giữ rõ |
|---|---|---|
| Thấy vật liệu | Một lượt sáng đi qua cạnh kính | Chữ và logo ổn định, không nhấp nháy |
| Thấy chiều sâu | Dịch rất nhẹ các lớp trước/sau | Một góc nhìn chính, tránh nhiều vật cùng quay |
| Hiểu trình tự | Mỗi lớp/nhãn hiện theo thứ tự nội dung | Mỗi trạng thái dừng đủ để đọc |
| Nối các ảnh trong campaign | Dải kính dẫn sang bố cục kế tiếp | Giữ dấu hiệu hình ảnh của cùng một bộ |

Trước khi sản xuất motion, làm một storyboard và chốt keyframe tĩnh. Khi có yêu cầu dựng video thực tế, dùng quy trình video tương ứng; bộ ref hiện tại không thay thế gate kịch bản và QA render.

## 7. Mẫu brief cho một ảnh

```text
Job / creative ID:
Vấn đề truyền thông:
Persona / kênh / khổ:
Một điều người xem cần hiểu:
Copy đã duyệt / file nguồn:
Ref ID và URL: [1–2 mẫu]
Kỹ thuật học từ từng ref: [độ sâu / lưới / ánh sáng / tỷ lệ chủ thể]
Ẩn dụ chính và lý do hợp thông điệp:
Chủ thể / vật liệu / hướng sáng:
Vùng chữ / vùng chủ thể / thứ tự đọc:
Chủ thể chính / trục căn / nhóm nội dung:
Hai hướng khối xám đã thử / lý do chọn:
Token nền / nhấn: [tên token từ brand.json]
Layout engine hiện có:
Asset sản xuất có quyền dùng / nguồn / trạng thái duyệt:
Claim cần xác minh / điều kiện / nguồn fact:
Biến thể cần thử: [chỉ đổi một yếu tố]
Tiêu chí đạt ở bản điện thoại:
```

Ví dụ mô tả nền để phát triển ý tưởng, chưa phải lệnh tạo ảnh: “Một dải kính xanh mờ tách thành ba lớp mềm liên tục, ánh cạnh Frosted Mint trên nền Gunmetal/Pine Teal theo brand.json. Chủ thể ở nửa phải, nửa trái tối và yên cho khối chữ. Không chữ, số, logo, người, tiền, mũi tên hay biểu đồ.” Sau khi có brief cụ thể vẫn kiểm prompt bằng quy trình `/creative`.

## 8. Kiểm trước khi trình

Đánh giá riêng ý tưởng và thứ tự nhìn theo [phiếu nền tảng](design-foundations-dsc.md). Xem bản xám và thumbnail trước khi kết luận; QA máy đạt chỉ xác nhận những điều máy kiểm được.

- Ý ảnh có thể giải thích bằng một câu; chủ thể phục vụ câu đó.
- Chữ/nguồn sản phẩm đã duyệt, claim đúng brand-facts; không đem ưu đãi hay kết quả giao dịch của ref sang DSC.
- Màu, font, logo và hình ảnh đúng DESIGN.md. Không dùng ảnh ref như asset sản xuất.
- Phối cảnh, bóng và vật liệu thống nhất; glow không che chữ, chủ thể không chạm logo.
- Tiêu đề rõ ở bản điện thoại, thứ tự đọc không bị các thẻ phụ tranh giành.
- Mọi khổ đã xem trực tiếp; render QA máy đạt và QA mắt theo `/creative` trước gate.

Đánh giá thẩm mỹ chưa xác nhận hiệu quả. Nếu thử A/B, giữ cùng audience/copy/offer và chỉ thay một yếu tố hình ảnh; chỉ kết luận khi có kết quả đo phù hợp.
