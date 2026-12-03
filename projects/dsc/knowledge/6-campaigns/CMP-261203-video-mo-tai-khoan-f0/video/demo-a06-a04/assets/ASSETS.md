# Kho asset cho creative demo DSC (02/12/2026)

## 1. Ref dùng asset gì, DSC học gì

| Ref | Asset trong ref | DSC dùng / thay bằng | Không lấy |
|---|---|---|---|
| C02 LPS | Bàn tay thật cầm điện thoại, màn hình là app; thẻ kính nổi phóng to lần lượt; hạt sáng; nền trời bokeh | Tay cầm điện thoại màn hình trống, ghép screenshot thật của DSC; thẻ kính dựng bằng CSS; icon 3D trong thẻ | Hộp quà, đồng xu, màu vàng cam, chữ "tặng" |
| C04 KBSV | Người mẫu trẻ thật; điện thoại cầm tay có app; badge hình vé; chữ viết tay + nét gạch chú thích; nền giấy kẻ ô | Ảnh người thật từ Unsplash; badge và nét viết tay vẽ bằng SVG/CSS; nền lưới (đã có) | Người mẫu và tên KB Bestie, mức phí/lãi |
| C07 HDS | Nhân vật minh họa đang bối rối; dấu hỏi 3D; số 3D; vụ nổ chữ kiểu comic; người chỉ tay | Dấu hỏi 3D (đã đổi màu xanh), emoji 3D mặt suy nghĩ/bối rối/nhún vai, ngón tay chỉ | Tiền rơi, đồng xu, màu đỏ |
| C03 Shinhan | Vật thể kim loại 3D làm hero; đèn spotlight; icon quà dạng nét | Thứ bậc chữ; icon dạng nét | 0%, trọn đời, 1:1, hạn mức |

## 2. Asset đã có

| Thư mục | Nội dung | Nguồn / giấy phép |
|---|---|---|
| `real/` | Ảnh chụp màn hình thật bản mobile + desktop: Thực tập số, DSC Forum (trang chủ, cộng đồng, giới thiệu), khóa tân thủ, DSC One (VI/EN), form mở tài khoản; ảnh cắt sẵn `cut_form_dangky.png`, `cut_forum_banner.png`, `cut_forum_nav.png`; favicon các site; ảnh bìa khóa tân thủ; logo DSC Forum 960px; logo DSC dạng SVG (`logo-dsc-a.svg`) | Website của DSC (`pages.json`) |
| `people/` | `a06_person.jpg` (nam, tay ôm đầu, suy nghĩ), `a04_person.jpg` (nữ cầm điện thoại, ngập ngừng), `alt_man_phone.jpg`, `alt_woman_phone.jpg` | Unsplash License, xem `credits.json`. Unsplash không bảo đảm có giấy đồng ý của người trong ảnh: đủ cho demo, trước khi chạy thật cần pháp chế duyệt hoặc chụp ảnh riêng |
| `broll/a11_candidates/` | 8 clip tay + điện thoại màn hình xanh cho A11 (bản B-roll). **Chốt 03/12: `px_9558186`** (ngón trỏ do dự → chạm) cho C1 + C5; dự phòng `px_39142921`. Ghép màn hình đặt lệnh minh họa bằng dò 4 góc (OpenCV) | Pexels License (free, thương mại, không cần ghi nguồn) — `credits.json` |
| ⚠️ Mixkit (`broll/*.mp4` cũ, `music/`, SFX) | Footage B-roll A06/A04, nhạc Happy Times, SFX | **Chưa chắc dùng thương mại được:** trang clip ghi free 720p = personal use (Restricted License). Kiểm license / thay Pexels trước khi chạy thật (ghi 03/12/2026) |
| `icons3d/` | 42 icon 3D (dấu hỏi xanh/trắng, mặt suy nghĩ/bối rối/nhún vai, mũ tốt nghiệp, sách, máy quay, điện thoại, laptop, bong bóng chat, nhóm người, ghi chú, sổ, bút, kính lúp, thẻ CCCD, lịch, đồng hồ cát, check, các kiểu tay chỉ/like/vẫy) | Microsoft Fluent Emoji, MIT (`LICENSE-fluentui-emoji.txt`). Không dùng `bar-chart` (có cột đỏ) và `question-red` |
| Thư viện brand `projects/dsc/knowledge/1-brand/assets/library/motif/` | `mo-hand-phone-blank` (hai tay cầm điện thoại, ngón cái trước màn hình), `mo-hands-phone-typing` (hai tay đang gõ), `mo-finger-hover` (ngón tay dừng, cho A11). Đều do Codex tạo theo style `photo`, nền đã tách, màn hình xanh #00FF00 | Ảnh AI tạo cho DSC |
| `composite/` | Ghép sẵn screenshot thật vào điện thoại cầm tay: form đăng ký, khóa tân thủ, DSC One, DSC Forum. Ghép lại bằng `python demo/src/screen_fill.py <motif> <screenshot> <out> [--top 0..1]`; ngón tay vẫn nằm trên màn hình | Ghép từ các asset trên |

## 3. Còn thiếu
- **DSC Demo** (`demo.dsc.com.vn` chuyển sang `demo.hvsvn.com`): trang đang lỗi, tạm bỏ qua. Thẻ "Tập" dùng panel minh họa kèm câu có thật trên trang khóa học: "thực hành trên tài khoản ảo, không phát sinh phí và không rủi ro vốn".
- **Nội dung DSC Forum khi đăng nhập**: chưa đăng nhập thì tường và cộng đồng trống, nên chỉ dùng logo, thanh menu và banner giới thiệu.
- **Link nhóm Zalo**: lấy được từ sidebar Forum (`zalo.me/g/amdcirhubmabvpgo54tw`). Cần DSC xác nhận đây là nhóm chính thức để đưa vào quảng cáo. Không đưa mã QR lên ảnh.

## 4. Prompt dự phòng cho Antigravity (dùng khi Codex hết quota)
Quy ước chung: nền magenta đặc #FF00FF để tách nền; màn hình xanh lá đặc #00FF00 để ghép screenshot; không có chữ, logo, màu đỏ hay mặt người (trừ prompt chân dung).

1. **Tay cầm điện thoại:** "Photorealistic young Southeast Asian hand holding a modern black smartphone perfectly upright, front view, screen completely flat solid bright green #00FF00, no interface, no reflections, light beige knit sleeve, no face. Isolated on flat solid magenta #FF00FF background, no shadow. No text, no logo."
2. **Ngón tay dừng trước nút:** "Photorealistic young Southeast Asian hand, index finger extended hovering hesitantly just above a touchscreen, three-quarter side view, light beige knit sleeve, no phone, no face. Flat solid magenta #FF00FF background. No text."
3. **Hai tay gõ điện thoại:** "Photorealistic two hands holding a black smartphone in portrait, thumbs about to type, over-the-shoulder view, screen solid #00FF00, beige knit sleeves, no face. Flat solid magenta #FF00FF background. No text."
4. **Chân dung F0 (khi không dùng stock):** "Photorealistic portrait of a Vietnamese person aged 24–28, casual neat clothes, sitting at a minimal bright desk at home, looking at a smartphone with a slightly puzzled, curious expression, soft daylight, shallow depth of field, clean white and light green tones, vertical 4:5, no text, no logos, no red."
