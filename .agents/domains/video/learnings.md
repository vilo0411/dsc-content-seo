# Learnings — Video (mọi project)

> Rule học từ feedback user khi làm video quảng cáo dọc. Chỉ ghi điều user sửa ≥ 2 lần hoặc có số đo. Viết trung tính, không tên brand; giá trị riêng brand (cách đọc tên, câu bị cấm) nằm trong `projects/<p>/context.md` mục Video.
> Đọc file này ở bước Context của `/video` và khi dựng video ngoài LumReels (toolchain tham chiếu: `projects/dsc/knowledge/6-campaigns/CMP-261203-video-mo-tai-khoan-f0/video/demo-a06-a04/`).
> Nguồn: revision-log (scope video), 5 vòng sửa demo DSC 01–03/12/2026, đo 6 quảng cáo chứng khoán tham khảo (`assets/ref_analysis/*.json` của toolchain trên).

## Quy trình duyệt

- **V001** Duyệt từng phần trước khi render MP4: kịch bản → giọng (nghe thử 3–5 giọng, cùng câu có tên brand) → nhạc (3–8 bài ngắn) → bản ghép audio trên trang HTML có hình chạy theo tiếng → mới xuất MP4. User: “sửa, duyệt trên html trước rồi mới xuất video. Chứ xuất rồi sửa hơi lâu”.
- **V002** Bộ xuất mặc định cho 1 concept: (1) nhạc + giọng, (2) chỉ nhạc, (3) B-roll. Bản chỉ nhạc bỏ phụ đề karaoke (chữ trên thẻ vẫn giữ). User yêu cầu 3 bản, rồi “phần chỉ có nhạc nền thì bỏ karaoke”.
- **V003** QA = số đo + model nghe + người nghe. Model (Gemini) nghe transcript thì tốt nhưng chấm “dính/nhanh” không ổn định giữa các lần → đối chiếu bằng số đo (âm tiết/giây, độ dài khoảng lặng bằng silencedetect). Không báo “đã nghe” khi chỉ có máy kiểm.

## Giọng đọc

- **V010** Nhịp: 3,3–4 âm tiết/giây khi đang nói (6 quảng cáo mẫu đo 3,3–3,6). Bản 5,0–5,3 bị chê “dính”; bản đều đều chậm bị chê “máy móc, điệu”. Cần sức sống và nhấn nhá, không giải quyết bằng cách tăng tốc đều. Gemini TTS: prompt phong cách ngắn (prompt dài bị đọc thành tiếng), chỉnh tốc độ bằng `speakingRate` (~0,9 với Leda).
- **V011** Ngắt nghỉ list: nghỉ ~0,4 s sau từ đếm (“Một… Hai…”) và giữa các ý, 0,45–0,7 s giữa các câu. Thẻ `[short pause]` và “...” của TTS không tạo nghỉ → chèn bằng code. User: “1 nghỉ đọc nội dung 1, nghỉ 2 nghỉ đọc nội dung 2… nhiều chỗ cứ dính vào nhau”.
- **V012** Một câu = một lần đọc (take). Không ghép nhiều take cho một câu: âm sắc lệch (“như 2 giọng đọc khác nhau ghép vào”), từ đơn lẻ (“Hai”, “Ba”) đọc méo. Nghỉ chèn vào khoảng lặng có sẵn giữa hai từ (≤ −35 dB so với đỉnh), không cắt giữa từ.
- **V013** Khẩu hiệu ngắn/điệp từ (“Học, tập, hỏi: đủ cả!”) để TTS đọc liền một hơi; chia nhịp từng từ nghe gượng.
- **V014** Tên brand/viết tắt: text gửi TTS viết theo cách đọc (khai ở `context.md` của project), chữ hiển thị giữ nguyên. Kiểm transcript từng take, sai cách đọc thì tạo lại. Không tái dùng take cũ khi đổi cách đọc.

## Nhạc và âm thanh

- **V020** Nhạc nền quảng cáo: sáng, giọng trưởng, 120–128 BPM, nhiều năng lượng ở dải trung–cao (bản trầm nhiều bass bị chê “hơi trầm so với nhạc quảng cáo”). 5/6 mẫu dùng **một bài chạy liền**; user chọn kiểu này.
- **V021** Khớp beat: câu vào lưới nửa phách, CTA ưu tiên phách mạnh nhưng không chờ quá ~2 phách. Đổi nhạc (nếu có) chỉ trong khoảng nghỉ, kèm 1 whoosh; không riser/impact trùng lúc giọng vào. Kiểu “nén → drop” bị chê “không mượt, lệch, loạn”.
- **V022** Mix: nhạc dưới giọng ~12 dB khi đang nói; SFX 1 tiếng/cảnh (whoosh khi thẻ hiện, ding ở CTA), tổng ~7–8 tiếng/30 s. Bản 14–16 SFX bị chê “loạn, nhạc lớn”. Loudness cuối −14 LUFS.

## Hình và chữ

- **V030** Phân cấp: mỗi cảnh một chủ thể nổi bằng kích thước + màu nhấn, phần còn lại lùi (xem `.agents/core/creative/README.md` §0b). User: “visual ko ổn, ko phân cấp. Nếu muốn nhấn số 3 thì phải làm nổi bật chủ thể lên”; “nhìn bị chìm với background”.
- **V031** Từ đếm chỉ đọc, không hiện trong phụ đề/thẻ (“Text một, hai, ba chỉ cần đọc thôi”).
- **V032** Câu chuyển/CTA nêu rõ hành động (“Bắt đầu **đầu tư chứng khoán** cùng …”), không để động từ trơn (“bắt đầu cái gì, nói rõ ra”). Đọc lại câu nhấn xem có liên tưởng xấu không (ví dụ ngành tài chính: “gỡ” → gỡ nợ).
- **V033** Kiểm khung hình ở giữa mỗi cảnh sau khi render: icon/đồ hoạ không che chữ, chữ không tràn. Lỗi icon che tiêu đề thẻ chỉ thấy khi xem khung, máy không báo.
- (03/12/2026, A11) B-roll màn xanh từ clip ngang: đừng đặt khung vuông giữa nền mờ (user thấy dải tối) — xoay/cắt cho kín 9:16. Mỗi khung kiểm số điểm xanh nằm ngoài khung ghép (lộ xanh khi ngón vuốt hoặc khởi động dò lạnh), rồi chỉ dùng đoạn nguồn sạch. Footage sáng dưới card/chữ trắng → hạ sáng footage + lớp phủ tối ≥ .5.
