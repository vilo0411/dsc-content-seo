# Bộ asset 3D DSC phiên bản 1

Ngày tạo: 02/12/2026. Ba ảnh PNG RGBA 1254×1254, tạo bằng image_gen, chưa duyệt. [Mở bản xem và đổi nền](preview.html). Prompt đầy đủ lưu cạnh từng PNG; thông số, hash và nguồn trong [manifest.json](manifest.json).

## Các thành phần

| ID | Ý nghĩa có thể dùng | Cách bố trí |
|---|---|---|
| `mo-clarity-frame-v1` | Nhìn rõ, mở góc nhìn, làm rõ thông tin | Một chủ thể chính hoặc khung đặt hình khác phía sau; giữ lỗ mở không bị chữ che |
| `mo-layered-glass-v1` | Phân tích, tổ chức kiến thức, nhiều lớp thông tin | Đặt lệch bên làm đối trọng với tiêu đề; chữ giải thích ở vùng riêng |
| `mo-flow-ribbon-v1` | Dòng chảy, kết nối giữa các vùng trong bố cục | Dẫn mắt hoặc đi sau một chủ thể khác; tránh dùng cùng lúc nhiều dải |

## Cách sử dụng

1. Chốt thông điệp, chủ thể và thứ tự nhìn trước; chỉ lấy motif giúp diễn đạt ý đó.
2. Đặt PNG lên nền Gunmetal/Pine Teal hoặc nền sáng đúng brand.json; xem độ rõ của cạnh và khoảng trống.
3. Đặt chữ tiếng Việt và logo thật bằng bộ dựng DSC. Không thêm số, biểu đồ hay giao diện bằng AI vào mặt kính.
4. Giữ tỷ lệ ảnh, không kéo méo hoặc phóng to vượt khả năng của raster. Khi cần khổ lớn hơn hay góc máy khác, tạo biến thể mới.
5. Cả bộ dùng key light trên trái. Lật ngang một asset sẽ đảo hướng sáng; cần kiểm lại khi ghép với asset khác.
6. PNG chỉ chứa một lớp ảnh đã render; không tự xoay vật thể trong không gian hay thay hướng sáng như file Blender/GLB. Độ khúc xạ trên mặt kính đã được thể hiện trong ảnh, không tự tính lại theo nội dung đặt phía sau.

Đây là asset tự tạo từ mô tả kỹ thuật học từ ref, không cắt ghép artwork của nguồn. Không chứa chữ, logo, claim sản phẩm hoặc vật thể hứa lợi nhuận. Cặp khung kính/phiến kính học nguyên tắc phân lớp và tương phản vật liệu; dải lụa học vật liệu mềm, theo DESIGN.md. Không coi đây là bản sao vật thể trong ref.

Các asset đang nằm trong `drafts/`, chưa đưa vào `index.json` active của thư viện. Sau khi chọn mẫu phù hợp mới thêm bằng `asset_lib.py add`; khi dùng vào poster vẫn cần QA bố cục, chữ và từng khổ.
