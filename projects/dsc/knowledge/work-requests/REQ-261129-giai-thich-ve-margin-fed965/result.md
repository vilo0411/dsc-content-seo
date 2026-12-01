---
Created: 2026-11-29
Updated: 2026-11-29
Status: Chờ duyệt kịch bản
Project: dsc
---

# Kết quả: Giải thích về margin

Đã soạn kịch bản video TikTok dọc khoảng 45 giây, 5 cảnh, hướng tới nhà đầu tư mới (P2, đề xuất biên tập). Nội dung: khoản vay có lãi → sức mua → đòn bẩy hai chiều → Call Margin → đọc thêm tại DSC.

## File đã tạo

Job: `knowledge/4-channels/video/VID-261129-giai-thich-ve-margin/`.

- [Bản review Gate 1](../../4-channels/video/VID-261129-giai-thich-ve-margin/v1/review.html)
- [Brief và hướng hình từng cảnh](../../4-channels/video/VID-261129-giai-thich-ve-margin/v1/brief.md)
- [Kịch bản JSON](../../4-channels/video/VID-261129-giai-thich-ve-margin/v1/script.json)
- [Storyboard](../../4-channels/video/VID-261129-giai-thich-ve-margin/v1/storyboard.md)
- [Báo cáo QA kịch bản](../../4-channels/video/VID-261129-giai-thich-ve-margin/v1/qa-script.json)
- `job.json` và log do CLI quản lý trong thư mục job.

## QA

- `video.py doctor`: PASS dependency, brand kit và engine pin; chưa thử dịch vụ giọng đọc.
- `video.py qa VID-261129-giai-thich-ve-margin --stage script`: PASS, 0 lỗi, vòng 2/2. Vòng đầu yêu cầu ghi trực tiếp từ rủi ro; đã bổ sung nhãn rủi ro đòn bẩy ở cảnh 3 rồi kiểm lại.
- Rà thủ công nội dung: định nghĩa, lãi vay, tác động hai chiều và Call Margin có căn cứ tại [bài DSC](https://www.dsc.com.vn/kien-thuc/margin-la-gi). Đã kiểm nguồn web và bản nội bộ, không dùng phí/lãi suất/thời gian eKYC đang needs_confirmation.
- Chưa có MP4, TTS hoặc QA hình/âm thanh. Thời lượng từng cảnh mới là dự kiến; phải đo lời đọc sau Gate 1.
- HyperFrames usage trả `status: unknown` (`usage_request_failed`); chưa xác định được hạn mức, chưa render. Giữ engine pin theo workflow video của workspace.

## Bước chờ duyệt

**Gate 1: cần user duyệt kịch bản và hướng hình trong review/brief**, gồm đề xuất P2, thời lượng 45 giây và giọng Edge Nam Minh. CTA lời đọc dẫn tìm hiểu thêm; URL chuyển đổi của job giữ trang mở tài khoản theo cấu hình project, không kèm hứa hẹn sản phẩm.

Lệnh xác nhận qua chat: `/video approve VID-261129-giai-thich-ve-margin --stage script`.

Sau khi có xác nhận đúng bản này mới prepare/TTS/render → QA máy + xem/nghe thủ công → trình Gate 2 duyệt MP4 → export nội bộ. Chưa tự duyệt, chưa publish/gửi/đăng/chạy quảng cáo.

Không có câu hỏi bắt buộc về fact để tiếp tục ở gate hiện tại. Dashboard cuối lượt: `knowledge/0-dashboard/index.html`.
