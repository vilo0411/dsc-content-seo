# DSC creative demo — Handoff (đợt 1: duyệt style A06 + A04)

**Phiên tiếp theo đọc trước:** [FEEDBACK_NEXT_SESSION.md](FEEDBACK_NEXT_SESSION.md). User tạm dừng sau khi xuất V03, chưa nhận xét MP4 V03 cuối.

## V03 — Hoàn tất sau khi user duyệt giọng A và A04 mới

- Trang bàn giao hiện hành: `review-final-v03.html`.
- `DSC_DEMO_G1_A06_VID_9x16_SOUND_V03.mp4`: 31s; `src/a06v3_vid.html`.
- `DSC_DEMO_G2_A04_VID_9x16_SOUND_V03.mp4`: 29,13s; `src/a04v3_vid.html`.
- `DSC_DEMO_G1_A06_VO-BROLL_9x16_V03.mp4`: 31s; `src/a06x3_vid.html` + `broll_finalv3.json`.
- Giọng Laomedeia, Gemini 2.5 Flash TTS; lời đọc cuối nằm ở `src/audio/vo_a06_finalv3/` và `vo_a04_finalv3/`. Bản thử 61,5s ở `vo_a06v3/` KHÔNG dùng.
- A06: số 3 là chủ thể giữa khung theo mẫu user duyệt; áp cả vào B-roll. A04: “Bắt đầu dễ hơn cùng DSC”, không còn câu “Gỡ cả 3” hoặc mảng Lime lớn. User đã cho phép làm tiếp.
- Từ Một/Hai/Ba chỉ đọc, không hiện trong caption; bỏ nhãn số thứ tự khỏi thẻ. Nhạc major-key 122 BPM do code tạo (`music_v03.py`), duck dưới giọng; SFX căn lại theo timeline cuối.
- QA: kiểm transcript toàn bộ narration qua Vertex Gemini 3 Flash; không phát hiện thừa/thiếu câu hay phát âm sai. Các câu lặp trong A04 là câu hỏi được nhắc lại đúng kịch bản. Đây là QA bằng model hỗ trợ, không phải xác nhận đã nghe thủ công. Đã xem khung số 3, thẻ học, câu chuyển A04 và CTA; giải mã toàn bộ MP4 bằng FFmpeg. Phụ đề từ vẫn dùng mốc ước lượng.
- Không thay V01/V02; chưa publish/chạy quảng cáo. Giữ ghi chú claim A04 cần xác nhận trước chạy thật từ brief/handoff.
- Dựng lại: `final_voice_v03.py` (cache câu đạt) → `prepare_v03.py` → `finish_v03.py prepare` → `build_broll.py src/broll_finalv3.json _preview/broll_v03_base.mp4` → `render_v03.py a06|a04|broll` → `finish_v03.py a06|a04|broll` (chạy từ repo, thêm tiền tố `demo/` cho đường dẫn đầu vào B-roll).


## Feedback V03 (02/12/2026)

### Phản hồi tiếp theo
- User chọn giọng A — Laomedeia; chấp nhận visual số 3 A06.
- User bác visual A04 “Gỡ cả 3” và câu này vì liên tưởng gỡ nợ. Đã thay preview thành “Bắt đầu dễ hơn cùng DSC!”, chữ Mint lớn trên nền tối, bỏ số 3 và mảng Lime đặc. Đã kiểm khung và chỉnh khoảng cách dấu tiếng Việt. Chờ duyệt câu/visual mới A04.
- `synth_v03.py` đã tạo lời đọc thử đầy đủ A06 trong `audio/vo_a06v3/`, nhưng tổng 61,5s là bất thường, chưa đạt QA, chưa dùng render. Giữ timeline A06 preview từ V02 để không làm hỏng bố cục đã duyệt. Không coi đây là narration đã chốt. Cần kiểm nghe/transcript hoặc tạo lại lời đọc phù hợp nhịp mẫu giọng A.
- `voice_samples/v03_a04_transition.wav` là audio thử chưa kiểm nghe; không đưa vào trang duyệt. `render_v03.py` mới là script chuẩn bị, chưa chạy và không được dùng với timeline 61,5s chưa QA.

- User: giọng thiếu upbeat/nhấn nhá, nhạc chưa tạo hứng thú; số 3 và “Gỡ cả 3” thiếu phân cấp; từ Một/Hai/Ba chỉ đọc, không hiện.
- Preview: `review-v03.html`. Có hai mẫu Gemini 2.5 Flash TTS được chỉ dẫn diễn xuất (Laomedeia / Zephyr), bản dry và có nhạc major-key 122 BPM. Chờ user chọn giọng trước khi thay provider/giọng cho toàn bộ bản dựng.
- Nguồn visual riêng: `src/a06v3_vid.html`, `a04v3_vid.html`, `a06x3_vid.html`, sinh bởi `prepare_v03.py`; captions riêng `dsc-dark-v03.js` dùng captionText, giữ timing theo lời đọc gốc.
- Đã kiểm khung số 3, Gỡ cả 3 và caption không có từ đếm; chỉnh icon thẻ học lên cao sau khi phát hiện chạm chữ.
- Chưa xuất MP4 V03. Bước tiếp: chọn giọng → tạo đầy đủ lời đọc có diễn xuất → căn timeline/SFX/B-roll → render và QA. Không dùng timeline V02 với lời đọc mới.


## Tiếp tục sau Claude — V02 (02/12/2026)

- Trang xem chung: `review-v02.html`.
- `DSC_DEMO_G1_A06_VID_9x16_SOUND_V02.mp4`: 26,57s; nguồn `a06s_vid.html`, timeline `vo_a06s`, SFX `sfx_a06s.json`.
- `DSC_DEMO_G2_A04_VID_9x16_SOUND_V02.mp4`: 23,8s; nguồn `a04s_vid.html`, timeline `vo_a04s`, SFX `sfx_a04s.json`.
- `DSC_DEMO_G1_A06_VO-BROLL_9x16_V02.mp4`: 26,5s; nguồn `a06x2_vid.html`, hình render sẵn `_preview/a06x2_silent.mp4`, timeline `vo_a06s`, SFX `sfx_a06x2.json`.
- Giữ giọng Callirrhoe tốc độ 1,15 từ tài nguyên Claude đã tạo. Không gọi thêm TTS. Giữ nguyên V01.
- Đã render lại hai bản motion bị dở; sửa `mix.py` dùng `afade d=0.15` để tương thích FFmpeg.
- Kiểm tra: H.264 1080×1920, 30fps + AAC; giải mã toàn bộ ba MP4 không lỗi; xem mẫu khung A04, cảnh mô phỏng B-roll và CTA A06. Chưa nghe kiểm định toàn bộ giọng đọc; phụ đề từng từ vẫn là mốc ước lượng.
- Vẫn là demo chưa duyệt chạy. Claim “Miễn phí mở tài khoản” / “An toàn, nhanh chóng” của A04 còn cần xác nhận như ghi chú cũ. Chưa triển khai A11/A05/A01/A02 vì đang chờ duyệt style.


Ngày 02/12/2026 · theo `DSC_Creative_Demo_Brief.md` v1.2 · **DEMO Ý TƯỞNG · CHƯA DUYỆT CHẠY**

Brief yêu cầu duyệt style A06/A04 trước rồi mới làm bộ còn lại, nên đợt này chỉ có A06 và A04. A11/A05/A01/A02 và contact sheet làm sau khi style được duyệt.

## 1. File xuất (bản hiện hành, style brand v1.0 tối)

| File | Concept | Quy cách | Nguồn dựng |
|---|---|---|---|
| `DSC_DEMO_G1_A06_IMG_V05.png` | G1/A06 ảnh (đã duyệt) | 1080×1350 | `src/a06_v5_img.html` |
| `DSC_DEMO_G1_A06_VID_9x16_V01.mp4` | G1/A06 video | 24s · 1080×1920 · H.264 · 30fps · không tiếng | `src/a06_vid.html` |
| `DSC_DEMO_G1_A06_BOARD_V01.png` | G1/A06 storyboard | 4 khung cắt từ video (1,6 / 8,5 / 12,8 / 22,5s) | `src/board.html` + `board_a06.json` |
| `DSC_DEMO_G2_A04_IMG_V07.png` | G2/A04 ảnh | 1080×1350 | `src/a04_v7_img.html` |
| `DSC_DEMO_G2_A04_VID_9x16_V01.mp4` | G2/A04 video | 24s · 1080×1920 · H.264 · 30fps · không tiếng | `src/a04_vid.html` |
| `DSC_DEMO_G2_A04_BOARD_V01.png` | G2/A04 storyboard | 4 khung cắt từ video (2,9 / 8 / 17 / 22,5s) | `src/board.html` + `board_a04.json` |

Các bản cũ (style viền dày V01–V04, bản ảnh "real") đã xóa theo yêu cầu ngày 02/12/2026.

## 2. File dựng (`demo/src/`): chữ là HTML thật; nền và icon 3D do Codex tạo, ảnh người lấy từ Unsplash
- `a06_v5_img.html`, `a04_v7_img.html`: ảnh tĩnh. `a06_vid.html`, `a04_vid.html`: video, hàm `renderAt(t)` cho từng khung nên lần render nào cũng ra cùng kết quả.
- `dsc-dark.css` + `dsc-dark.js`: token và thành phần brand v1.0 tối. `lib.js`: các hàm timeline (kf, place, pop…). `board.html` + `board_a06.json`, `board_a04.json`: storyboard.
- `render.py`: dùng Playwright với Edge có sẵn trên máy rồi ghép bằng ffmpeg (không cài thêm gói).
  - `python demo/src/render.py img a06_img a04_img` → `demo/_preview/`
  - `python demo/src/render.py video a06_vid --out DSC_DEMO_G1_A06_VID_9x16_V01.mp4`
  - `python demo/src/render.py board a06_vid --times 2.2,8.5,18,22.5 --out … --meta board_a06.json`
- Sửa chữ: sửa thẳng trong file HTML, chữ là chữ HTML thật (Plus Jakarta Sans, đúng dấu tiếng Việt).

## 3. Tài nguyên & bản quyền
| Tài nguyên | Nguồn | Ghi chú |
|---|---|---|
| Font Plus Jakarta Sans | `projects/dsc/knowledge/1-brand/assets/fonts/` | OFL, bản sao + license ở `demo/src/fonts/` |
| Logo DSC | `assets/logos/logo-for-light-bg.png` (93×33px) | **File gốc nhỏ, phóng to sẽ hơi mờ** → cần SVG/PNG lớn trước khi chạy thật |
| Nhân vật, icon, UI | Vẽ bằng code trong `lib.js` | Không dùng ảnh/người mẫu/logo đối thủ, không dùng stock |
| Màu | Chỉ palette brand.json v1.0 + tông phụ `derived` | Màu da nhân vật `#F1C7A1/#E2AF86` là màu minh họa, nằm ngoài palette |
| Nhạc / voice | Không dùng | Video chỉ có motion + chữ, xem không cần bật tiếng |
| Biểu tượng Zalo | Không dùng logo Zalo | Chỉ ghi chữ "Zalo" trong chip trung tính |

## 4. Placeholder & điểm cần xác nhận
1. **Link DSC Forum / Zalo chính thức:** chưa có, nên không gắn link/QR, không ghi số thành viên, badge chuyên gia hay cam kết phản hồi.
2. **Screenshot thật** của khóa tân thủ, Demo, Forum và luồng đăng ký: chưa có. Mọi panel đều gắn nhãn "Giao diện minh họa". Luồng đăng ký "Điền thông tin cơ bản → Nhận mã OTP → Đăng ký thành công" theo brief mục A01, cần DSC đối chiếu với form thật.
3. **Logo** bản độ phân giải cao (xem mục 3).
4. **Câu điều kiện dưới CTA** do agent đề xuất, cần pháp chế/sản phẩm duyệt:
   - A06: "Mở tài khoản chứng khoán tại DSC. Giao dịch thật sau khi hoàn tất xác thực theo quy định." (video: "Đăng ký trực tuyến. …")
   - A04: "Mở tài khoản chứng khoán tại DSC. Xác thực và giao dịch là bước tiếp theo, theo điều kiện thực tế."
5. **"Livestream công khai"** trong thẻ Học lấy từ brief mục 3. Cần xác nhận tên gọi chính thức của khóa tân thủ.
6. **CTA:** nút trên ảnh ghi "Mở tài khoản DSC" và dòng ngay dưới ghi rõ "tài khoản chứng khoán". Nút trong video ghi đầy đủ "Mở tài khoản chứng khoán DSC".
7. **`build_fb_plan_summary.py`:** không tìm thấy trong repo, nên **chưa** gắn media vào các ô `demo-A06-*` / `demo-A04-*` của `DSC_Facebook_Ads_Plan_Summary.html`. Sẽ làm khi có script hoặc khi được phép sửa thẳng file HTML.

## 5. Tự kiểm theo tiêu chí duyệt (mục 9 brief)
1. Frame đầu (t=0) của cả hai video đã có headline tình huống và nhân vật. A06 có bong bóng "Học ở đâu?", A04 có ô đang gõ câu hỏi. Không mở bằng logo hay cảnh app trôi.
2. Lời giải đầu tiên: A06 lật thẻ Học ở 3,2s; A04 gạch dòng "Để mai" và hiện câu "Bắt đầu từ bước đầu tiên" ở 3,3–4,4s.
3. A06 có đủ Học (khóa tân thủ) / Tập (Demo, nhãn TIỀN MÔ PHỎNG) / Trao đổi (DSC Forum + Zalo). Không có DSC One hay app giao dịch.
4. Nhãn "Tiền mô phỏng" luôn hiện trên panel Demo. Không có số lãi/lỗ, mã cổ phiếu, mức phí hay ưu đãi. Chat chỉ là các vạch xám trung tính, không dựng testimonial.
5. A04 không hứa tốc độ mở tài khoản hay giao dịch ngay. Xác thực được ghi là bước "Tiếp theo · theo điều kiện".

## 6. Bước tiếp theo
- Duyệt style (màu nền sáng + lưới, viền Gunmetal + bóng phẳng, nhân vật flat, nhịp thẻ). Duyệt xong thì dựng A11/A05/A01/A02 (ảnh + board) cùng style và contact sheet G1/G2/G3.

## 7. Cập nhật style (02/12/2026, chiều)
- **Style chốt: brand v1.0 tối** (`src/dsc-dark.css`): nền Gunmetal với dải kính xanh `bg-dk-ribbon-edge`, chữ trắng nhấn Lime/Mint, thẻ kính mờ, icon 3D kính xanh `mo-ic3d-*` (Codex tạo, đã đưa vào thư viện brand), CTA gradient primary. Bỏ hẳn style viền dày/giấy kẻ ô của V01.
- **G1/A06 đã duyệt:** `DSC_DEMO_G1_A06_IMG_V05.png` (nguồn `src/a06_v5_img.html`).
- **G2/A04 bản mới nhất:** `DSC_DEMO_G2_A04_IMG_V06.png` (nguồn `src/a04_v6_img.html`): bỏ icon lịch và sub, chỉ còn một nút CTA, form đăng ký thật trong tay cầm điện thoại, 3 badge.
- **Căn cứ của từng badge A04:**
  - "Đăng ký online": form thật trên dsc.com.vn/mo-tai-khoan.
  - "Hotline hỗ trợ khi cần": hotline 024 38803 456 in trên trang form.
  - "Miễn phí mở tài khoản": **cần DSC xác nhận**, vì brand-facts chưa có fact này ở trạng thái verified.
  - Không dùng "nhanh chóng" (brief cấm hứa tốc độ) và "tư vấn đầu tư miễn phí" (brief cấm hứa 1:1; "Tư vấn số" đã bị loại khỏi phạm vi sản phẩm).
- **Ghi công ảnh người:** Unsplash, Alex Suprun (A06) và Chris Yang (A04, chưa dùng trong V06). Chi tiết ở `assets/people/credits.json`.
- **G2/A04 V07** (`src/a04_v7_img.html`): 3 badge nằm đè lên vùng điện thoại. Badge "Hotline hỗ trợ khi cần" đổi thành **"An toàn, nhanh chóng"** theo yêu cầu của người duyệt. ⚠️ Brief v1.2 ghi "không hứa tốc độ mở", nên cần pháp chế xác nhận câu này trước khi chạy thật.

## 8. Bản có âm thanh (02/12/2026, tối)
| File | Nội dung |
|---|---|
| `DSC_DEMO_G1_A06_VID_9x16_SOUND_V01.mp4` | A06 24s: lời đọc + nhạc nền + SFX + phụ đề karaoke |
| `DSC_DEMO_G2_A04_VID_9x16_SOUND_V01.mp4` | A04 24s: như trên |
| `DSC_DEMO_G1_A06_VO-BROLL_9x16_V01.mp4` | A06 mở rộng 35s: voice-over + B-roll stock + motion graphics, không có người dẫn |

- **Giọng đọc:** Google Cloud TTS, giọng `vi-VN-Chirp3-HD-Leda` (nữ), tốc độ 1.05–1.08. Gọi API bằng service account `GCP_SA_KEY` trong `.env`. Lời thoại ở `src/vo_a06.json`, `src/vo_a04.json`, `src/vo_a06x.json`. Tạo lại bằng `python demo/src/vo.py <file.json> [--voice …]`.
- **Nhạc nền và SFX:** tổng hợp bằng code (`src/audio_gen.py`), không dùng sample hay nhạc bên thứ ba, nên không vướng bản quyền. Nhạc nền tự hạ âm lượng khi có lời đọc (sidechain). Mix chuẩn hóa -14 LUFS, đỉnh -1,5 dBTP (`src/mix.py`). Mốc SFX ở `src/sfx_*.json`.
- **Phụ đề karaoke:** nằm trong dải riêng phía trên vùng giao diện của nền tảng, mép dưới ở y = 1560. Ở bản có tiếng, CTA và điện thoại được dời lên để phụ đề không che nội dung (render với `--query cap=1`). Thời điểm sáng từng từ là ước lượng theo số ký tự, vì giọng Chirp3 không trả mốc thời gian từng từ.
- **B-roll:** 7 clip lấy từ Mixkit (Mixkit Stock Video Free License, được dùng thương mại, không bắt buộc ghi công), danh sách ở `assets/broll/credits.json`. Đã cắt khung 9:16, chỉnh màu ngả xanh, làm mờ cảnh chat có chữ tiếng nước ngoài. Cảnh điện thoại phông xanh được ghép giao diện tiền mô phỏng minh họa, không chữ. Dựng lại bằng `src/build_broll.py src/broll_a06x.json` rồi `render.py overlay a06x_vid --base …`.
- **Cần lưu ý:**
  - Người trong B-roll là người nước ngoài, vì Mixkit gần như không có cảnh người Việt. Khi chạy thật nên quay riêng hoặc dùng stock trả phí có người Việt.
  - Thông tin "Livestream 4 buổi, 20h–21h, miễn phí" lấy từ trang khóa tân thủ ngày 02/12/2026; cần cập nhật nếu lịch học thay đổi.
