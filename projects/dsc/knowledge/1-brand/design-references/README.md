# Thư viện tham khảo thiết kế DSC

Ngày tạo: 02/12/2026. Phạm vi: poster, ảnh social, key visual và bộ ảnh campaign. Đây là tài liệu học thiết kế; chuẩn màu, font, logo và điều cấm vẫn lấy từ [DESIGN.md](../DESIGN.md) và [brand.json](../brand.json).

Mục tiêu là giúp ảnh DSC có ý tưởng rõ, chiều sâu tốt và bố cục linh hoạt hơn. Mỗi thiết kế cần chọn một cơ chế thị giác phục vụ thông điệp, sau đó dựng lại bằng nhận diện DSC.

- [Mở thư viện ảnh và ghi chú](index.html).
- [Hướng dẫn áp dụng cho DSC](playbook.md).
- [Nền tảng design và phân tích poster thử nghiệm](design-foundations-dsc.md): phân cấp, tương phản, căn gióng, xa gần; đọc trước khi lên concept.
- [Danh mục nguồn, trạng thái tải và file](manifest.json).
- `images/`: bản JPEG dùng để nghiên cứu nội bộ, không phải asset sản xuất đã duyệt.

## Phạm vi đã và chưa xem

Board [Chứng khoán trên Pinterest](https://www.pinterest.com/nguyenvietloc0411/ch%E1%BB%A9ng-kho%C3%A1n/) trả về 15 ảnh trong phần công khai ban đầu. Số tải thành công và kết quả xem từng ảnh nằm trong manifest; không coi đây là toàn bộ board. Pinterest có thể thay đổi thứ tự: dùng ID đi cùng URL và hash trong manifest, không đánh lại số theo vị trí lần truy cập sau.

Năm project Behance user gửi được giữ trong `manifest.json` với trạng thái truy cập riêng. Trang trả HTTP 403 ở lần kiểm tra này; chưa phân tích nội dung các project đó. Hai nguồn Behance bổ sung, nếu tải được ảnh CDN công khai, được ghi riêng bằng mã B01–B02; không thay thế hay đại diện cho năm project user chọn.

Ba thư mục ảnh user vừa thêm: đang chờ xác định đường dẫn, chưa nằm trong phần đã xem. Khi có đường dẫn, bổ sung theo cùng schema, giữ nguyên file gốc và đối chiếu hash để tránh trùng.

## Quy trình dùng ở các job sau

1. Đọc brief, persona và DESIGN.md; chọn mục tiêu của ảnh: giải thích, giới thiệu sản phẩm, thông báo hoặc chuyển đổi.
2. Chọn 1–2 ref trong gallery, ghi rõ ID và kỹ thuật muốn học. Ví dụ: `P09 — độ lớn chủ thể và phân cấp; không lấy màu, chữ, logo`.
3. Dùng mẫu brief trong playbook để chốt một ẩn dụ, một điểm nhìn chính và vùng dành cho chữ. Chỉ dùng asset tự tạo/được phép sử dụng hoặc thư viện DSC đã duyệt.
4. Với engine hiện tại, đưa bố cục về layout có thật; xem bảng ánh xạ trong playbook. Không coi tên concept là layout đã triển khai.
5. Làm một ảnh thử, QA máy và QA mắt theo `/creative`, xem ở kích thước điện thoại rồi mới nhân bản khổ/bộ ảnh.

Ref có logo, tiền, biểu đồ lợi nhuận hoặc người thật vẫn có thể được lưu để học bố cục; các thành phần đó không được đưa sang ảnh DSC trái DESIGN.md. Nguồn tham khảo không được nhập vào `assets/library/index.json` hoặc `creative.py pick` như asset sẵn sàng xuất bản. Quyền tác giả chưa được xác minh thì chỉ sử dụng để nghiên cứu, không cắt ghép, đổi logo hay đăng lại.

## Bổ sung nguồn

Mỗi ref lưu: ID ổn định, nguồn trang, URL ảnh, tác giả nếu xác minh được, ngày thu thập, kích thước, hash, trạng thái xem, thẻ kỹ thuật và cách chuyển sang DSC. Tách ba việc: tải được ảnh; đã nhìn và phân tích; được quyền dùng trong sản xuất. Không suy ra việc sau từ việc trước.

Các nhận xét ở đây là đánh giá thị giác, chưa phải bài học hiệu quả quảng cáo. Chỉ cập nhật learnings CTR/CPL khi có dữ liệu thực tế của DSC.
