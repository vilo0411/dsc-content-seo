---
Created: 2026-11-29
Updated: 2026-11-29
Status: Chờ duyệt kịch bản
Author: Chứng khoán DSC
---

# Margin là gì? Hiểu khoản vay trước khi dùng

- Yêu cầu gốc: knowledge/work-requests/REQ-261129-giai-thich-ve-margin-fed965/brief.md.
- Mục tiêu: giải thích khái niệm margin; người xem hiểu đây là khoản vay có lãi, có rủi ro đòn bẩy và Call Margin.
- Nền tảng: TikTok, video dọc 1080×1920, 30fps, dự kiến 45 giây.
- Persona đề xuất: P2, nhà đầu tư mới. Đây là lựa chọn biên tập để duyệt, chưa phải thông tin user xác nhận.
- Phong cách: explainer, sơ đồ chữ đơn giản; không dựng người thật hoặc ảnh lãi/lỗ giả lập.
- CTA lời đọc: đọc thêm về margin tại DSC. Link bài kiến thức dùng trong mô tả: https://www.dsc.com.vn/kien-thuc/margin-la-gi.
- CTA URL của job theo cấu hình project: https://www.dsc.com.vn/mo-tai-khoan. Không hứa thời gian mở tài khoản, phí hoặc lãi suất.
- TTS dự kiến: Edge, vi-VN-NamMinhNeural; chưa tạo audio, chưa kiểm phát âm hoặc thời lượng lời thực.
- Theme mùa vụ: không. Font Plus Jakarta Sans; màu và logo từ knowledge/1-brand/brand.json và DESIGN.md.

## Hướng hình để duyệt

| Cảnh | Thời gian | Hình dự kiến |
|---|---|---|
| Sức mua tăng từ đâu? | 0–6s | Câu hỏi lớn, nhấn chữ khoản vay trên nền Gunmetal. |
| Vay thêm để mua cổ phiếu | 6–15s | Hai khối vốn tự có và tiền vay ghép thành sức mua; không gán tỷ lệ số. |
| Đòn bẩy hai chiều | 15–24s | Hai nhãn tăng lãi / tăng lỗ hiển thị cân bằng; rủi ro dùng màu neutral, không đỏ. |
| Call Margin | 24–37s | Nhãn Call Margin chuyển sang hai lựa chọn nộp thêm tiền / bán bớt cổ phiếu. |
| Đọc thêm | 37–45s | Logo DSC, CTA đọc thêm và dòng miễn trừ dễ đọc. |

Chữ chính tối thiểu 28px; tránh vùng TikTok che nội dung (trái 80, phải 180, trên 180, dưới 300px). Phụ đề từng đoạn lời đọc, chưa căn từng từ.

## Bằng chứng và rà soát nội dung

Nguồn chính: [Margin là gì? — Chứng khoán DSC](https://www.dsc.com.vn/kien-thuc/margin-la-gi), đối chiếu qua công cụ web ngày 2026-11-29.
- Mục Margin là gì?: vay tiền từ công ty chứng khoán, kết hợp vốn tự có với khoản vay; khoản vay có tính lãi.
- Mục ví dụ minh họa: đòn bẩy làm tăng cả lãi và lỗ; kịch bản chỉ giữ nguyên lý, không chép ví dụ số.
- Mục thuật ngữ: Call Margin là yêu cầu nộp thêm tiền hoặc bán bớt cổ phiếu khi tỷ lệ ký quỹ dưới ngưỡng duy trì.
- Đối chiếu thêm bản nội bộ knowledge/3-seo/content/3-finalized/Final-margin-la-gi.md, chỉ dùng định nghĩa và rủi ro; không kế thừa ngưỡng hay claim sản phẩm trong bài.
- Đã kiểm brand-facts.json: margin_rate, trading_fee, ekyc_time đang needs_confirmation; không sử dụng các số này.
- Không khuyến nghị mã, không hứa hiệu quả, không nêu ngưỡng ký quỹ hay điều khoản hiện hành chưa xác minh.

## Gate

Chờ user duyệt kịch bản, hướng hình, thời lượng và giọng đọc tại Gate 1. Sau duyệt mới prepare/TTS/render, kiểm hình và nghe MP4; Gate 2 duyệt video trước export nội bộ.
