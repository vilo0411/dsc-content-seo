# Feedback demo DSC — bàn giao cho phiên tiếp theo

Ngày: 02/12/2026. User tạm dừng vì có việc; **chưa nhận xét bộ MP4 V03 cuối**.

## Đọc trước khi tiếp tục

- Bản xem hiện hành trên máy: [review-final-v03.html](review-final-v03.html).
- Chi tiết kỹ thuật và lịch sử: [DSC_DEMO_HANDOFF.md](DSC_DEMO_HANDOFF.md).
- Chỉ tiếp tục demo A06/A04 và A06 B-roll đang làm. Không tự triển khai các concept còn lại hoặc chạy quảng cáo.
- Đừng hỏi lại lựa chọn giọng hay visual A06: user đã chốt bên dưới.

## Feedback nguyên ý của user

1. **Giọng và nhạc V02:** “giọng ko upbeat, nghe ko cảm thấy exciting, muốn mở tài khoản gì cả. ko có nhấn nhá, hơi máy móc. có thể do cả background music nữa”.
   - Yêu cầu: giọng có sức sống, nhấn nhá, tạo hứng thú và động lực mở tài khoản; nhạc phải hỗ trợ cảm xúc này.
   - Không giải quyết bằng cách chỉ tăng tốc giọng đều đều.
2. **Visual số 3 A06:** “visual ko ổn, ko phân cấp. Nếu muốn nhấn số 3 thì phải làm nổi bật chủ thể lên”.
   - Đã sửa thành số 3 lớn ở giữa khung, chữ dẫn nhỏ hơn, người/nền lùi xuống.
   - User xác nhận: **“A06 · Số 3 là chủ thể thì oke.”** Giữ hướng này.
3. **Từ đếm:** “Text một, hai, ba chỉ cần đọc thôi, ko cần trong script đâu”.
   - Theo cách hiểu đã trình và triển khai: giữ Một/Hai/Ba trong lời đọc, bỏ khỏi phụ đề/chữ hiển thị; cũng bỏ số thứ tự trên thẻ.
   - Không bỏ số 3 chủ thể của A06 vì đó là visual user đã duyệt riêng.
4. **A04 ban đầu:** “phần gỡ cả 3 muốn nhấn thì phải làm nổi bật hơn (về màu, kích thước,...) hiện tại nhìn bị chìm với background”.
   - Lần sửa đầu dùng mảng Lime lớn với “GỠ CẢ 3”; user **bác**: “A04 · Gỡ cả 3 thì xấu, và gỡ cả 3 nghe như gỡ nợ”.
   - Không dùng lại câu “Gỡ cả 3” trong chữ hoặc lời đọc; không quay lại mảng xanh lớn bị bác.

## Những gì đã chốt

- **Giọng A — Laomedeia**, mẫu Gemini TTS có chỉ dẫn diễn xuất. User chọn “A”. Không dùng mẫu B — Zephyr.
- **Visual số 3 A06:** đã duyệt như mô tả trên; áp cả vào bản B-roll.
- **A04 mới:** agent đề xuất **“Bắt đầu dễ hơn cùng DSC”**, chữ Mint nhấn “dễ hơn”, bố cục chữ thoáng trên nền tối, bỏ số 3/mảng Lime lớn ở câu chuyển. User trả lời **“ok làm đi”** để thực hiện.
- Chấp thuận làm tiếp/câu và hướng visual không đồng nghĩa user đã duyệt bộ MP4 cuối.

## Kết quả đã xuất

| Bản | File | Thời lượng |
|---|---|---|
| A06 motion | `DSC_DEMO_G1_A06_VID_9x16_SOUND_V03.mp4` | 31s |
| A04 motion | `DSC_DEMO_G2_A04_VID_9x16_SOUND_V03.mp4` | 29,13s |
| A06 B-roll | `DSC_DEMO_G1_A06_VO-BROLL_9x16_V03.mp4` | 31s |

- Giọng Laomedeia; nhạc mới major-key 122 BPM; đã căn lại cảnh/SFX theo lời đọc mới.
- Đã kiểm transcript narration bằng Vertex Gemini, xem khung hình mẫu và giải mã toàn bộ ba MP4. Không tuyên bố đã nghe thủ công toàn bộ; phụ đề từng từ vẫn là thời gian ước lượng.
- User **chưa nhận xét** mức hứng thú/nhấn nhá và nhạc của MP4 V03. Đừng ghi chúng là đã được user duyệt.
- Giữ V01/V02 để đối chiếu; chưa publish hay chạy quảng cáo.

## Lưu ý kỹ thuật để tránh lặp lỗi

- **Dùng** `src/audio/vo_a06_finalv3/` và `src/audio/vo_a04_finalv3/` (narration cuối và timeline).
- **Không dùng** `src/audio/vo_a06v3/`: đây là bản thử lỗi nhịp dài 61,5s, chưa đạt và không dùng trong MP4.
- TTS từng có take dài/lặp bất thường; `final_voice_v03.py` giới hạn thời lượng, tối đa hai take/câu và cache câu đạt. Có thể gặp HTTP 429; chờ hạn mức hồi lại rồi chỉ làm câu còn thiếu.
- `prepare_v03.py` sinh HTML từ bản nguồn; nếu sửa HTML sinh ra mà không sửa script, chạy lại sẽ mất thay đổi.
- `finish_v03.py prepare` căn SFX/B-roll theo timeline cuối. Không ghép lời mới với timeline cũ.
- Code/tài liệu được đưa lên Git. Video render, clip stock và file tạm nặng giữ local; xem `README.md` để dựng lại.

## Bước tiếp theo

Chờ user quay lại nhận xét **bộ V03** từ trang xem chung. Tiếp nhận feedback mới dựa trên các quyết định đã chốt; chỉ sửa đúng phạm vi cần sửa. Claim A04 như “Miễn phí mở tài khoản” / “An toàn, nhanh chóng” vẫn giữ trạng thái cần xác nhận trước chạy thật theo handoff, không tự đánh dấu verified.
