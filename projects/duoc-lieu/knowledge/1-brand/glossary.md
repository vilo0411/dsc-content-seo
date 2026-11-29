# Glossary — Thư Viện Dược Liệu

> `qa_lint` đọc mục 7 (`CL3`) — giữ nguyên tên mục. Thuật ngữ chuẩn ngành: `.agents/packs/duoc-lieu-vn/README.md`.

Mục đích: giữ nhất quán thuật ngữ giữa các bài (tránh 1 khái niệm bị gọi 2-3 tên khác nhau ở các bài khác nhau, gây loãng anchor text và tín hiệu ngữ nghĩa cho Google). Bổ sung dần khi viết bài mới — không cần đầy đủ ngay từ đầu.

## Thuật ngữ kỹ thuật trồng trọt

| Thuật ngữ chuẩn dùng trong bài | Không dùng thay thế tùy tiện | Ghi chú |
|---|---|---|
| Giá thể | "chất trồng", "nền trồng" (chỉ dùng khi nói chung về đất+giá thể) | Xem `content/wiki/gia-the-la-gi.json` |
| Hoai mục / ủ hoai | "phân hủy", "mục" | Dùng đúng cho phân hữu cơ đã xử lý an toàn |
| GACP-WHO | "chuẩn quốc tế", "chuẩn organic" | Tên chuẩn chính thức, không diễn giải sai thành hữu cơ/organic |
| GMP / GMP-WHO | "tiêu chuẩn sản xuất", "nhà máy chuẩn" | Thực hành tốt sản xuất thuốc (áp dụng cho nhà máy dược phẩm) |
| Hợp tác xã (HTX) | — | Viết tắt HTX chỉ dùng sau khi đã viết đầy đủ 1 lần trong bài |
| Sơ chế | "chế biến", "chế biến thô" | Hoạt động làm sạch, cắt thái, làm khô ban đầu sau thu hoạch ở nông hộ/vùng trồng |
| Thu hái | "thu hoạch", "gặt hái" | Dùng chuẩn theo GACP đối với hoạt động thu thập dược liệu |
| Hoạt chất | "chất bổ", "chất chữa bệnh" | Các hợp chất hữu cơ có hoạt tính sinh học tự nhiên trong dược liệu |

## Thuật ngữ pSEO / vận hành nội dung (dùng nội bộ, không xuất hiện trong bài)

| Thuật ngữ | Nghĩa |
|---|---|
| Silo | Chuỗi liên kết 1 chiều wiki → hub → money theo PRD §8.3 |
| Money page | Trang `content/cay/` hoặc `content/vung/` — trang có mục tiêu chuyển đổi/link landing |
| Hub | Trang `content/wiki-hub/` — kỹ thuật trồng theo từng cây |
| YMYL gate | Cổng review y khoa bắt buộc cho nội dung sức khỏe/công dụng trước khi publish (`content/_drafts/wiki-yte/README.md`) |
| pSEO | Programmatic SEO — Sản xuất nội dung theo cấu trúc dữ liệu kết hợp mẫu trang (template) |
| PBN-style | Phong cách mạng lưới blog cá nhân độc lập nhằm bảo đảm tính khách quan cho người đọc, không đại diện trực tiếp cho hãng thu mua |

## Cách thêm mục mới

Khi `/drafting` hoặc `/seo-optimize` gặp thuật ngữ có nhiều cách gọi trong nguồn tham khảo, chọn 1 cách gọi chuẩn, thêm vào bảng trên, rồi dùng nhất quán trong bài đang viết.

## 7. Từ bị cấm dùng (Forbidden Terms)

| Từ bị cấm | Thay bằng | Lý do |
|---|---|---|
| "chắc chắn hiệu quả" / "đảm bảo 100%" | Không đề cập | Hứa hẹn không kiểm chứng được |
| "thần dược" / "chữa bách bệnh" | Không đề cập | YMYL — pack duoc-lieu-vn §1 |
| "chất chữa bệnh" / "chất bổ" | "hoạt chất" | Thuật ngữ chuẩn |
