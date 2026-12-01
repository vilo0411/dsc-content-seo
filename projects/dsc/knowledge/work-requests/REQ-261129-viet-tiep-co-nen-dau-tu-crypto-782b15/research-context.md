# Dữ liệu bổ sung từ phiên có connector

- Đã gọi SEO Dashboard trực tiếp từ phiên chính và kiểm property `sc-domain:dsc.com.vn` bằng list_properties.
- `research-gsc.json` cạnh file này là payload gốc query_search_analytics: 90 ngày, dimensions page/query, regex `crypto|tiền ảo|tien ao`, 82/82 dòng, không truncated. Đọc meta để lấy kỳ và phạm vi chính xác; đây là nhóm query rộng, không đồng nhất với keyword chính của bài.
- Báo cáo cannibalization toàn property được lưu bằng studio_reports.py đúng project tại `knowledge/raw/gsc/studio-reports/cannibalization.json`. Báo cáo này chỉ trả 100/2479 dòng (truncated), nên không có dòng không chứng minh không trùng lặp. Ưu tiên payload query/page đầy đủ ở trên và registry/nội dung live để xét intent.
- Mạng trong workspace sandbox và bộ CA tin cậy của Python đã được sửa. Không dùng lại kết luận lỗi DNS từ lượt trước. Dùng cache SERP mới nếu có; không gọi API lại khi cache hợp lệ.
- Tiếp tục đúng slug `co-nen-dau-tu-crypto`, không tự tạo bài thay thế. Nếu đủ dữ liệu, tạo outline, chạy lint/QA cần thiết, rồi dừng chờ duyệt Gate 1. Nếu nguồn chưa đủ thì chỉ ra nguồn thiếu cụ thể.

- SERP kết nối thành công: yêu cầu top 10 trả 8 organic hợp lệ, chi phí $0.0020. Cache không có PAA/related nên có SERP_CHECK advisory; không gọi lại --no-cache chỉ để bỏ cảnh báo. Đọc cache và đối chiếu intent, ghi giới hạn thực tế.
