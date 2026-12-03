# Feedback demo DSC — bàn giao cho phiên tiếp theo

Ngày: 02/12/2026. User tạm dừng vì có việc; **chưa nhận xét bộ MP4 V03 cuối**.

## V05 (03/12/2026) — kịch bản mới ĐÃ DUYỆT, đọc trước tiên
- Nguồn kịch bản duy nhất: [SCRIPTS_V05.md](SCRIPTS_V05.md) (V05.2). Thay toàn bộ lời đọc/chữ V04. A01 bị bỏ → 5 concept (A06, A04, A11, A05, A02).
- Cách gọi chốt: "đầu tư mô phỏng" (không "tiền mô phỏng"); phần Trao đổi luôn có "chuyên viên phân tích" + "cập nhật thị trường liên tục".
- Style visual A06 V04 đã duyệt; giọng Leda, nhạc Mixkit đã chọn ở V04 — không hỏi lại.
- Việc tiếp: script_v05.json → TTS Leda → beat_fit → dựng cảnh hook mới (A06 lướt video; A04 ghi chú "Để mai" ×3) → review-v05.html → duyệt → xuất MP4 A06+A04 (3 bản mỗi concept, V002). Sau đó ảnh 4:5 + board A11/A05/A02, sửa ảnh A04 (bỏ badge "An toàn, nhanh chóng"), contact sheet.

- **03/12 đã làm (chờ duyệt):** `src/script_v05.json` (nguồn lời V05.2) → `voice_v05.py` (Leda/punchy, 1 take/câu, QA tạo lại 2 câu đọc "đê ét xê") → `beat_fit.py <c> 158 --ver v05` (A06 7/7, A04 6/6 câu đúng phách; CTA A06 lệch phách mạnh) → `a06v5_vid.html` / `a04v5_vid.html` (dựng mới, không vá V04) → `render_v05.py <c>` → `finish_v05.py preview <c>` → `review-v05.html` (A06 28,3 s, A04 26,0 s, −14 LUFS). Kiểm khung: `frames_v05.py <name>`.
- Sau khi duyệt: `render_v05.py <c> nocap` → `finish_v05.py export <c>` (SOUND + MUSIC V05). Bản B-roll V05 chưa làm.

- **V05.3 (03/12, feedback user):** bỏ nhãn đọc "Học:/Tập:/Trao đổi:" (A06 l3–l5 bắt đầu bằng động từ, nhãn hiện lớn trên hình); nút Mua đổi tại chỗ → "Đầu tư mô phỏng ✓" (không chừa chỗ trống); "dễ hơn" to + glow; CTA A04 lệch tâm do `place()` + scale (đừng scale khối chữ căn giữa). **Mỗi kịch bản 4 format: ảnh, VID SOUND, VID MUSIC, VO-BROLL.** Đã xuất 6 MP4 V05 (A06 26,8 s, A04 26,0 s, −14 LUFS) + `review-v05.html` (`build_review_v05.py`). B-roll: `broll_v05.py <c>` → `render_v05.py <c> broll`. Ảnh A06/A04 user OK.
- **03/12: user DUYỆT bộ V05.3 A06 + A04 (cả 4 format).** Không sửa thêm trừ khi user yêu cầu.
- Tiếp theo: chờ nhận xét bộ V05.3 → ảnh 4:5 + board A11/A05/A02 (rồi 3 format video cho từng cái).

## V04 (02/12/2026, tối) — duyệt từng phần trước khi ghép

Feedback V03: nhạc “hơi trầm so với nhạc 1 video quảng cáo”; giọng “hơi chậm, điệu”; DSC phải đọc nhanh là **Đi-ét-si**. Lần xem trước đầu tiên tái dùng take V03 nên vẫn đọc “đê ét xê”, và user đã chỉ ra lỗi này. User yêu cầu thêm:
- “Bắt đầu cùng DSC — bắt đầu cái gì, nói rõ ra” → đổi thành “Bắt đầu đầu tư chứng khoán cùng DSC…” (A06) và “Bắt đầu đầu tư chứng khoán dễ hơn cùng DSC!” (A04). Nguồn duy nhất ở `src/script_v04.json`; chữ trên hình được áp qua `finish_v04.py prepare`. Đã kiểm khung hình.
- Nhạc: “khá ổn, tải thêm vài mẫu tôi duyệt trước khi ghép”. Đã có 8 bản Mixkit (`assets/music/`, `credits.json`, đoạn cắt ở `_preview/music/`) và M0 là bản code `music_v04.py`. **Chờ user chọn.**
- Giọng: “cho tôi duyệt trước”. `voice_v04.py audition` tạo 5 mẫu (Laomedeia ×2 kiểu đọc, Kore, Aoede, Leda), chữ gửi TTS là “Đi-ét-si”. **Bị chặn vì máy này chưa có GCP_SA_KEY.** Sau khi user chọn mới chạy `voice_v04.py tts <Voice> <style>`.
- Trang duyệt: `review-v04.html`, mở qua `python3 -m http.server 8765` trong `demo/`. Nhạc V04 đo bằng `analyze_music.py`: V03 có độ sáng 453 Hz và nằm dưới giọng ~38 dB khi đang đọc. Mix V04 trong `finish_v04.py` đặt nhạc dưới giọng ~12 dB.
- File `audio/vo_*_v04/l?.wav` hiện tại là take V03 tăng tốc, **không dùng** (sai câu 2, sai cách đọc DSC). Lệnh `tts` sẽ ghi đè.
- Sau khi duyệt cả ba: `voice_v04.py tts` → `music_v04.py` hoặc nhạc Mixkit đã chọn → `finish_v04.py prepare` → `finish_v04.py preview` (xem đồng bộ) → `build_broll.py src/broll_v04.json _preview/broll_v04_base.mp4` → `render_v04.py a06|a04|broll` → `finish_v04.py a06|a04|broll`. Hiện `finish_v04.py` lấy nhạc từ `voice_samples/v04_bed_*.wav`; nếu chọn Mixkit thì phải đổi nguồn nhạc.

### V04 — cập nhật sau khi user chọn nhạc (02/12/2026)
- User thích 3 bài: **Happy Times (158)**, **I Can Hear Your Heartbeat (1000)**, **Turn This Up a Little Louder! (1048)**. Yêu cầu kèm theo: “cần xem kịch bản có khớp với beat hay không”.
- Đã có GCP_SA_KEY trên máy này. Lệnh `voice_v04.py audition` tạo 5 mẫu: Laomedeia tự nhiên/dứt khoát, Kore, Aoede, Leda. Tốc độ ép bằng `speakingRate` (1,2–1,25), prompt ngắn (prompt dài từng bị đọc thành tiếng). Mỗi take được kiểm bằng `review_take.py` (Vertex Gemini), tạo lại khi thừa/thiếu chữ hoặc DSC đọc sai. **Chờ user chọn giọng.**
- Lời đọc đầy đủ hiện là **bản nháp Laomedeia tự nhiên**, chỉ để kiểm beat. A06 17,8 s, A04 19,4 s. Câu 2 và CTA đọc rất nhanh (6,3–6,9 âm tiết/giây), cần nghe lại khi chốt giọng.
- `beat_fit.py <concept> <track>` dò beat bằng numpy (tempo đo được 120,01 / 124,99 / 119,99 BPM). Mọi câu bắt đầu đúng phách, CTA vào phách mạnh, đoạn nhạc được chọn sao cho phải chờ ít nhất. Kết quả ghi ra `timeline_mk<id>.json` và `beatfit_mk<id>.json`. Bài 1048 đạt CTA vừa trúng phách mạnh vừa trúng chỗ nhạc lên ở cả hai video.
- Trang `review-v04.html` sinh bằng `build_review_v04.py 1048 158 1000`: có mẫu giọng, bảng khớp beat và player hình + tiếng có dải beat.
- Xuất sau khi chốt: `voice_v04.py tts <Voice> <style>` (xóa `audio/vo_*_v04/*_raw.wav` trước) → `beat_fit.py a06|a04 <id>` → `finish_v04.py prepare <id>` → `build_broll.py src/broll_v04_mk<id>.json _preview/broll_v04_base.mp4` → `render_v04.py a06|a04|broll <id>` → `finish_v04.py a06|a04|broll <id>`.

### V04 — giọng Leda và nhạc theo cảnh (02/12/2026, tối)
- User chọn **V5 · Leda (punchy)**, yêu cầu “ngắt nghỉ hợp lý: Một nghỉ chút rồi nói”. `voice_v04.py` có `shape_pauses`: nghỉ 0,38 s sau từ đếm, 0,24–0,36 s cuối câu, dấu phẩy giữ nguyên. Thẻ [short pause] của Gemini không có tác dụng. Lời đọc đầy đủ hiện là Leda (A06 19,8 s, A04 19,0 s); `review_take.py` đã bắt và tạo lại 4 câu đọc “đê ét xê”.
- User hỏi quảng cáo có dùng nhiều nhạc theo cảnh không, và đã tìm hiểu. Kết luận: một nhạc chính, đoạn vấn đề thì thưa/căng, câu giải pháp thì drop. `beat_fit.py --drop` đặt câu 2 vào phách mạnh, ưu tiên chỗ bài tự lên. `finish_v04.py preview <id>_drop muffle|tense`: muffle = nhạc bị lọc trầm dưới câu 1; tense = tiếng đồng hồ + nhịp tim (Mixkit SFX). Cả hai có riser + impact ở điểm drop.
- Trang `review-v04.html` (`build_review_v04.py 1048 158 1000`) có 18 bản: 3 bài × 3 kiểu × 2 video. Bài 1048 có drop trúng chỗ nhạc lên ở cả A06 và A04. **Chờ user chọn bài và kiểu.**
- FFmpeg 8 thỉnh thoảng treo khi mix chỉ có tiếng; đã khắc phục bằng `-t` + `-nostdin` + timeout và chạy lại.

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

### V04 vòng 3 (02/12) — sửa theo 6 quảng cáo tham khảo
- Feedback: list dính nhau; nén→drop lệch, loạn, nhạc lớn.
- Đo mẫu (`assets/ref_analysis/*.json`): 3,3–3,6 âm tiết/s, nghỉ 0,4–0,7 s, 5/6 dùng 1 vòng nhạc đều 120–128 BPM; Vietcap: drone → upbeat trong khoảng nghỉ + 1 whoosh.
- Đã làm: `voice_v04.py` tách mỗi ý một take (`segments()`), nghỉ chèn bằng code (0,42 s sau Một/Hai/Ba và cuối câu, 0,3 s ở `comma_lists`), speakingRate 0.9, `trim_edges` chỉ cắt mép. `beat_fit.py` gap ≥ 0,45 s, snap lưới nửa phách; `--drop` = nhạc vào trong khoảng nghỉ sau câu 1. `finish_v04.py` bỏ muffle/tense/riser/impact, `clean_sfx()` 7–8 tiếng, `MK_DB=-2`, kiểu `pad` (`music_v04.py pad`).
- Chờ user: chọn bài (1048/1000/158) và kiểu (liền / nền nhẹ → nhạc vào) trên `review-v04.html`.
- Xuất: `preview <id>` hoặc `preview <id>_drop pad`; khi render MP4 dùng cùng track + hook `pad`.

### V04 vòng 4 (02/12) — chốt Happy Times (158), xuất 3 bản
- Feedback: "Hai/Ba" méo, giọng như 2 người ghép (do tách mỗi ý một lượt TTS). Sửa: mỗi câu 1 take, `open_pauses()` chèn nghỉ vào khoảng lặng thật giữa từ (đều ≤ −39 dB, không cắt giữa từ).
- Nhạc: Happy Times (mk_158), kiểu một bài liền; 7/7 câu đúng phách, nghỉ giữa câu 0,5–0,7 s.
- Footage B-roll tải lại từ Mixkit theo ID trong `assets/broll/credits.json` (đã đối chiếu khung hình).
- Sửa icon điện thoại che tiêu đề thẻ "Tài khoản đầu tư mô phỏng" (script_v04.json visual, top −240px).
- Đã xuất (demo/): `DSC_DEMO_G1_A06_VID_9x16_MUSIC_V04.mp4` (chỉ nhạc), `..._SOUND_V04.mp4` (nhạc + giọng), `DSC_DEMO_G1_A06_VO-BROLL_9x16_V04.mp4`; đều 31,7 s, −14 LUFS.
- Lệnh: `finish_v04.py a06 158 novo` = bản chỉ nhạc.
- Vòng 5 (02/12): "Học, tập, hỏi: đủ cả!" đọc liền theo take gốc (`natural: ["l6"]` trong script_v04.json). Bản chỉ nhạc không còn phụ đề karaoke: `render_v04.py a06 158 nocap` → `finish_v04.py a06 158 novo`. Đã xuất lại cả 3 bản (31,5 s). Nghỉ trước CTA 1,24 s (CTA chờ phách mạnh).

## Dữ liệu A02 (user + website, 03/12/2026)
- Biểu phí: https://www.dsc.com.vn/bieu-phi, áp dụng từ 20/08/2025. Cổ phiếu/CCQ/CW niêm yết, Upcom: **0,1%** mọi giá trị nếu TK do khối Tư vấn số quản lý; TK do Môi giới quản lý 0,3% (<100tr/ngày) → 0,25% → 0,2% → 0,15% (>500tr/ngày).
- Phí mở tài khoản: **miễn phí** (user xác nhận; trang chủ "Mở tài khoản miễn phí").
- "Phí duy trì": user nói miễn phí, NHƯNG biểu phí có **phí lưu ký 0,3 đ/cổ phiếu/tháng** (thu theo quy định VSDC) và đóng TK 50.000đ → không viết "không phí duy trì" / "0 đồng" trên A02.
- Chuyên viên phân tích DSC có tham gia Forum/Zalo: **có** (user). Chưa cần tên gọi chính thức.

## A11 tay thật + ⚠️ license (03/12/2026)
- A11: cách 1 (vòng chạm) cho video thường + ảnh; cách 2 (tay thật) cho B-roll. **Stock chốt: Pexels `px_9558186`** (C1 do dự, C5 bấm), dự phòng `px_39142921`. File: `assets/broll/a11_candidates/`, ảnh so sánh `video/storyboard/a11_stock_candidates.jpg`. Cần `pip install opencv-python` để dò 4 góc màn hình xanh; gửi clip mẫu vài giây duyệt ở bước 2.
- ⚠️ **NHẮC USER:** Mixkit free 720p ghi “personal use only” → footage B-roll A06/A04 + nhạc Happy Times + SFX chưa chắc dùng quảng cáo trả phí. Kiểm license hoặc đổi sang Pexels + nhạc khác TRƯỚC KHI CHẠY THẬT. Đã ghi vào brief.md (claim cần duyệt) và ASSETS.md.

## 03/12/2026 — Whiteboard WB-V05-3 A11/A05/A02 ĐÃ DUYỆT (bước 1)
- Lời đọc/chữ/khung theo `video/storyboard/wb_v05_a11_a05_a02.json` (nguồn duy nhất). Câu hỏi mở trên bảng chưa trả lời riêng → dùng phương án nháp trên bảng: A11 đọc "LO, ATO, ATC" thử ở bước 2 (nghe rồi chọn); A05 CTA "Mở tài khoản DSC, tuần đầu đã có sẵn việc để làm!"; A02 phí "từ 0,1% = từ 10.000đ" + dòng điều kiện + link biểu phí, không nhắc phí duy trì.
- Bước 2 (làm tiếp): mỗi concept 1 HTML `src/a11v5_vid.html` / `a05v5_vid.html` / `a02v5_vid.html` (style A06/A04 V05.3) → board khung tĩnh/cảnh (`frames_v05.py`) + ảnh 4:5; `script_v05.json` thêm a11/a05/a02 → `voice_v05.py` (Leda) → `beat_fit.py <c> 158 --ver v05` → file nghe. A11 B-roll: `pip install opencv-python`, ghép màn đặt lệnh vào `px_9558186` (dò 4 góc), gửi clip mẫu vài giây. Trình 1 trang duyệt bước 2, chưa render video full.

## 03/12/2026 — Bước 2 A11/A05/A02 ĐÃ LÀM (chờ duyệt)
- Trang duyệt: `step2/review-step2.html` (`python3 src/build_step2.py [stills audio page]`): ảnh 4:5, board 1 khung/cảnh (mã A11-C1…), giọng + nhạc + SFX (m4a), A11 2 cách đọc LO/ATO/ATC, clip mẫu B-roll tay thật.
- Lời: `src/script_v05.json` a11/a05/a02 (`say` = chữ gửi TTS, `say_alt` = bản đọc thử). A11 l3 TTS cứ tự thêm "tại DSC" → say "Tìm hiểu từng loại lệnh, qua khóa tân thủ miễn phí." (phụ đề giữ nguyên lời whiteboard). Thời lượng: A11 21,9 s · A05 21,2 s · A02 21,0 s, mọi câu vào phách (158).
- Hình: `src/a11v5_vid.html`, `a05v5_vid.html`, `a02v5_vid.html` (style A06/A04 V05.3); ảnh `src/v5_img.html?c=a11|a05|a02`.
- B-roll A11: `src/broll_a11.py` (opencv: dò 4 góc màn xanh px_9558186 + key, ngón tay trên màn; màn minh họa `a11_screen.html` idle/sim). Ngón chạm nút MUA ở ~13,9 s và ~28,8 s; mẫu = 0–4,6 s (do dự) + 27,2–30,8 s (bấm → "Đầu tư mô phỏng ✓"). Khung 9:16 = vuông 1080 giữa + nền mờ.
- Chờ user: chọn cách đọc A/B, góp ý theo mã cảnh → bước 3 animatic (`render_v05.py <c>` + `finish_v05.py preview <c>`; render_v05 cần html `<c>v5_vid`, đã có). ⚠️ license Mixkit vẫn mở.

## 03/12/2026 — Bước 2 vòng 2 (feedback user, chờ duyệt)
- Đọc LO/ATO/ATC = "Lờ-ô, A-tê-ô, A-tê-xê" (say trong script_v05.json; bỏ bản thử B).
- Nền: không dùng mãi ribbon. `src/v5_common.js` `applyBg(default)` + `?bg=<tên>`; nền chép từ thư viện brand `knowledge/1-brand/assets/library/bg` vào `assets/bg/` (credits.json). Mặc định A11 bg-em-candles-r · A05 bg-em-mountain-t · A02 bg-em-bokeh-c; review có bảng 7 nền (hook + end card).
- Cảnh cuối: KHÔNG thu nhỏ/dock khối cũ (lệch, xấu) → khối cũ mờ đi, end card tĩnh căn giữa `endCardHTML/endCardAt` ("Mở tài khoản DSC, bạn được" + chip "Mở tài khoản miễn phí" + 3 lợi ích + CTA).
- Lời gắn lợi ích với việc mở tài khoản DSC ("Mở tài khoản DSC, bạn được…", "Được…", CTA "…miễn phí"). Whiteboard nâng WB-V05-4. Thời lượng ~23,1–23,3 s, mọi câu vào phách.

## 03/12/2026 — Bước 2 vòng 3 (feedback user, chờ duyệt)
- Giọng: `one_take: true` trong script_v05.json → `voice_v05.py one_take()` đọc cả kịch bản 1 lượt TTS (hết "2 người ghép"), cắt câu ở khoảng lặng dài nhất gần vị trí dự kiến, `verify()` nghe lại từng câu (đều khớp). `comma: [lid]` = nghỉ 0,3 s ở dấu phẩy liệt kê. Xóa `take_raw.wav` để đọc lại.
- End card v2 (`v5_common.js`): "Mở tài khoản DSC / miễn phí" + 3 icon Học/Tập/Trao đổi + CTA; không hộp, không mô tả dài.
- Headline ngắn, không mũi tên (vd "Hiểu lệnh / mua TỰ TIN").
- Nền: A11 st-hanoi-dusk, A05 bg-em-mountain-t, A02 bg-em-lighttrail-r.
- A05 không bịa "tuần đầu 1 buổi": nói mở TK DSC có sẵn khóa tân thủ / đầu tư mô phỏng / chuyên viên phân tích. A02 bỏ "rõ từng dòng".
- B-roll A11 v2: `a11_screen.html` theo bố cục app DSC Trading thật (sáng); `broll_a11.py` track 2 lượt + làm mượt, blur/grain/glare, khử xanh viền, tap ripple.

## 03/12/2026 — B-roll A11 vòng 4 (user: vuốt mà màn không cuộn, khung rung)
- Các phần khác user OK. `broll_a11.py`: `quad_fit` (fit 4 cạnh vùng xanh, bỏ điểm ngón che, tự seed lại khi trôi) + loại khung spike + làm mượt → rung TB 0,7 px. `fingertip` dò đầu ngón trỏ (blob vào từ cạnh trái màn); `track` tính cuộn: ngón kéo (dx<22, 1,5<dy<45 px/khung) → body cuộn 1:1. Màn 3 lớp `a11_screen.html?part=body|chrome`. Kéo xuống trong clip: 5,2–6,6 s · 16,2–18,2 s · 26,0–26,8 s; bấm nút ~28,7 s. Mẫu mặc định: `4.6 7.2 -1 25.6 29.8 28.72`.
- Vòng 5 (user: vuốt lên lỗi/rung ở ~4 s, "Đặt lệnh" bị lẹm): `scroll_track` cuộn 1:1 cả 2 chiều + quán tính (tau .25 s, trần 1400 px/s) + nảy mép; khung đứng yên khi ngón tiếp cận/nhấc ở cú bấm (press −0,3…+0,5 s). `quad_fit` giữ cạnh cũ khi cạnh bị che; làm mượt σ 2,2. UI thu theo hệ số grow (1,13 × 1,03) → không lẹm. Body 3600 px. Mẫu: `25.6 28.2 -1 13.1 14.6 13.78`.
- 03/12 10:05: user DUYỆT bước 2 (cả B-roll vòng 5). Bước tiếp: bước 3 animatic A11/A05/A02 (`render_v05.py <c>` + `finish_v05.py preview <c>`), B-roll A11 ghép vào cảnh dùng `broll_a11.py` (mẫu `25.6 28.2 -1 13.1 14.6 13.78`). Nhắc license Mixkit + pháp chế khi trình.

## 03/12/2026 — Bước 3 animatic A11/A05/A02 ĐÃ LÀM (chờ duyệt)
- `render_v05.py <c>` + `finish_v05.py preview <c>` → `_preview/<c>_v05_review.mp4`; trang `step3/review-step3.html` (`python3 src/build_step3.py`, chép mp4 thành `step3/<c>_animatic.mp4`). A11 21,9 s · A05 25,9 s · A02 22,4 s, −14,1…−14,3 LUFS, peak ≈ −3 dBFS.
- SFX: `finish_v05.clean_sfx` chưa có CARDS riêng cho a11/a05/a02 (rơi vào nhánh a04: pop ở l3, l4) — giống bản nghe bước 2 đã duyệt.
- Sau khi duyệt → bước 4: thêm NAMES a11/a05/a02 trong finish_v05.py; `render_v05.py <c> nocap`; B-roll A11 base từ `broll_a11.py` (mẫu `25.6 28.2 -1 13.1 14.6 13.78`) → `render_v05.py a11 broll`; B-roll A05/A02 cần chọn footage (`broll_v05.py`). Nhắc license Mixkit + pháp chế.
- 03/12: user DUYỆT bước 3 → bước 4 xuất cuối. B-roll A11 full: `broll_a11.py base` (hook 0–7 s do dự · l3–l4 cuộn 16,2 s+ · l5–l6 bấm 13,78 s, giữ "Đầu tư mô phỏng ✓" tới end card). A05/A02: footage Mixkit chọn trong `broll_v05.py` PLAN (chưa qua duyệt riêng). Ảnh 4:5 = ảnh bước 2 đã duyệt.
- 03/12 ĐÃ XUẤT bước 4: `DSC_DEMO_G1_A11_*`, `DSC_DEMO_G2_A05_*`, `DSC_DEMO_G3_A02_*` (IMG_V05.png + VID SOUND/MUSIC + VO-BROLL V05), trang `review-v05-f0.html` (`build_review_v05.py f0`). 9 MP4 H.264 1080×1920/30, −14,0…−14,3 LUFS. Sửa `build_broll.py`: thư mục tạm riêng theo file xuất (trước đây chạy song song a05+a02 làm hỏng base). Chờ user xem bộ cuối; license Mixkit + pháp chế vẫn mở.
- 03/12 sửa B-roll G1 (user: dải tối trên/dưới; khung bị kéo lộ xanh; nền trắng + card trắng khó đọc): `to_vertical` xoay clip 90° ngược chiều kim đồng hồ → 9:16 kín khung (không nền mờ), `GRADE .72`; `quad_fit` có chốt `leak()` (lệch > 600 điểm xanh → dùng quad thô); bỏ nguồn 0–0,4 s và 5–7,5 s; đoạn: hook 18,3 s · l3 0,6 s · l4 7,6 s · l5–l6 12,9 s (bấm 13,78). `a11v5_vid.html` brdim giữa .3 → .5. Đã xuất lại `DSC_DEMO_G1_A11_VO-BROLL_9x16_V05.mp4`.
- 03/12: user "tạm thế" — B-roll A11 còn rung phần đầu khung điện thoại (header), chưa tự nhiên → việc mở. Đã đưa 5 concept × 4 format vào plan leader: `~/Documents/ads-crawl/build_fb_plan.py` mục `06A · Demo creative` (khối `media`), media chép vào `ads-crawl/projects/chung-khoan/ke-hoach-facebook-ads/demo/` (98 MB, video link tương đối, không nhúng). Plan v1.1, chưa commit repo ads-crawl.

## 03/12/2026 — A06 bản sinh viên "Notion doodle" · bước 1 (chờ duyệt)
- User muốn thêm 1 version A06 tươi trẻ cho sinh viên, nhân vật cartoon/Notion. Chốt: style **Notion Doodle** (nền trắng chấm, nét mực đen, Lime làm bút highlight); **giữ nguyên lời V05.2 + giọng Leda + timeline a06 V05** (`audio/vo_a06_v05/timeline_mk158.js`); nguồn nhân vật: miễn rẻ, đẹp, nhanh.
- Trang: `src/a06nv5_vid.html` (`?char=a|b|c` chỉ đổi nhân vật ở hook). Cấu trúc: hook nhân vật lớn + thẻ video bay ra từ điện thoại → nhân vật thu vào góc phải trên ("peek") cho mọi cảnh sau → checklist "Bắt đầu đầu tư" trống → thẻ Học/Tập/Trao đổi → checklist tick đủ 3 → CTA. V05.3 gốc không đổi.
- Nhân vật A: DiceBear Notionists (CC0, Zoish), seed Mai, 7 tư thế ở `assets/characters/notionists/` + avatar chuyên viên `analyst.svg`; `assets/characters/credits.json`. C: `src/gen_img_vertex.py` (Gemini 2.5 Flash Image qua Vertex, GCP_SA_KEY) → `assets/characters/ai/hook_c1.png`. Logo nền sáng: `assets/real/logo-dsc-lime.svg` (Lime theo `logo-for-light-bg.png`).
- Trang duyệt: `step1n/review-step1n.html` (`python3 src/build_step1n.py`). Đề xuất: A làm chính.
- Sau khi duyệt: render bằng `render_v05.py` cần tên `<c>v5_vid` + `audio/vo_<c>_v05` → dùng c=`a06n` thì trỏ timeline a06 (copy hoặc sửa script); mix nhạc/voice theo `finish_v05.py` (thêm NAMES a06n). Xuất IMG 4:5 + VID SOUND + VID MUSIC, tên `DSC_DEMO_G1_A06S_*_V01`. Không có B-roll.
- **Vòng 2 (03/12, user):** chốt nguồn A (Notionists). Yêu cầu: nhiều nhân vật hơn, bớt "board", thêm cử động/biểu cảm/hiệu ứng, thêm 1 bản màu.
  - `src/notion_rig.py` tách SVG Notionists thành lớp (base·body·hair·lips·beard·nose·eyes·glasses·brows·gesture), cache `assets/characters/rig/`, sinh `src/chars_rig.js`. Cast: mai (sinh viên), nam (bạn), lan (chuyên viên, đeo kính) + 12 mặt cho thumbnail.
  - `src/notion_puppet.js`: `puppet()` + `pose()` (đầu xoay quanh cổ, nhún, chớp mắt, đổi lips/brows/eyes/gesture, nhép miệng `talk()`), `boil()` nét rung tay; màu `PZ_COLOR` (da + áo theo palette).
  - `src/a06nv5_vid.html` v2 (v1 lưu `_preview/a06nv5_vid_v1.html`), `?theme=color`. Render: `render_a06n.py bw|color [nocap]` → `render_a06n.py mix bw|color [music]`. Trang `step1n/review-step1n.html` (`build_step1n.py`): 2 MP4 có giọng 26,4 s, −13,8 LUFS.
- **Vòng 3 (03/12, user):** "thêm SFX, nhạc nhỏ lại; trước Học/Tập/Trao đổi phải nói rõ làm gì mới được; bỏ karaoke; tay nhìn như cắt cánh tay ghép vào doodle". Đã ghi `revision_log.py` slug `video-a06-sinh-vien`.
  - Lời: `script_v05.json` concept **a06n** = a06 V05.2 + l2 mới "Mở tài khoản chứng khoán DSC, bạn có ngay một chỗ để học, tập và trao đổi." (chỉ TTS lại l2, các câu khác chép take a06). `beat_fit.py a06n 158 --ver v05` → 7/7 vào phách, 28,4 s. Trang dùng `audio/vo_a06n_v05/timeline_mk158.js`.
  - Hình l2: Mai bấm "Mở tài khoản" trên điện thoại (`#ph2`) → bong bóng Học/Tập/Trao đổi bung ra; l6 quay lại có tick; l7 nằm trên CTA.
  - Tay: bỏ lớp gesture Notionists; `notion_puppet.js` vẽ ống tay (polyline vai→khuỷu→cổ tay, màu áo + viền mực) + bàn tay doodle (open/point/fist/thumb/phone), preset `ARM` (phone, point, wave, thumb, cheek, chin, present, tap, reach, reach2), `armAt()` nội suy 0,25 s.
  - Không caption. Âm thanh `render_a06n.py`: nhạc `MK_DB -9` (V05 là −2; đo ~12–15 dB dưới giọng cả lúc nghỉ), ~30 SFX theo hành động (`sfx()`; mốc khớp `window.cues()` trong trang). 4 file: `_preview/a06n_<bw|color>[_music]_review.mp4`, −13,6 / −14,1 LUFS.
- **Vòng 4 (03/12, user):** "xấu quá, còn xấu hơn bản trước. doodle tạo ảnh có tay được mà, sao phải vẽ svg đè lên" + "format này chỉ làm 1 định dạng có giọng thôi để render nhanh".
  - Nhân vật = ảnh AI: `src/gen_poses.py` (Gemini 2.5 Flash Image qua `gen_img_vertex.py`, có retry 429; chạy 1 luồng). `--master` tạo ảnh chuẩn mỗi nhân vật từ Notionists (`assets/characters/ai/ref/`), các tư thế tham chiếu ảnh chuẩn → đồng nhất. Tách nền `cut_white` (lưu ý `.copy()` sau `Image.fromarray`, không thì floodfill không chạy). `--color` tô màu chính bản B/W rồi `align()` về đúng khung B/W.
  - 13 tư thế: mai_scroll/tap/cheer/think/worry/thumb/phone/point, lan_teach/phone/wave, nam_thumb/cheer (+ *_master). Thư mục `assets/characters/ai/poses/` (*_c.png = bản màu).
  - Trang `a06nv5_vid.html` v4 (v3 lưu `_preview/a06nv5_vid_v3.html`): `FIG()` + `figPose()` đổi ảnh theo mốc, nhún khi đổi, bob/nghiêng, nhún theo phách khi vui; Mai scale 1.55 (gốc 50% 74%), Lan/Nam 1.1 (50% 86%). Thumbnail hook bay phía sau nhân vật.
  - Chỉ xuất bản có giọng: `render_a06n.py bw|color` + `mix bw|color`; trang `step1n/review-step1n.html`.
- **Vòng 5 (03/12, user):** "oke hơn rồi"; chốt: (1) dời dấu ? khỏi badge, (2) câu chốt D "Học có thầy, tập có sân, hỏi có hội!", (3) hook A+B+C. **Từ giờ chỉ làm bản MÀU, chỉ bản có giọng.** User muốn được xem giải pháp trước khi làm khi đổi lời/ý.
  - l6 thu lại (script_v05 a06n), beat_fit 7/7, video 29,9 s (CTA vào phách mạnh).
  - Hook: 6 thẻ `VIDS` (avatar AI `gen_poses.py --experts` → `ex_thay/cg1/kol/live/khoa/cg2.png`, nhãn vai trò, tiêu đề, lượt xem), 3 cặp bong bóng trái chiều `ADV`, badge "Đã xem" xuống y 1620. SFX tương ứng trong `render_a06n.sfx()`.
- **03/12: user DUYỆT vòng 5 ("ok") → đã xuất bản cuối** vào `ads/G1_A06/`: `DSC_DEMO_G1_A06S_VID_9x16_SOUND_V01.mp4` (màu, có giọng, 29,9 s, −13,7 LUFS; từ `_preview/a06n_color_review.mp4`) + `DSC_DEMO_G1_A06S_IMG_V01.png` (1080×1350, `src/a06n_img.html` → `render.py img a06n_img`). Không có bản MUSIC / B-roll theo yêu cầu user.
  - Còn mở: claim "có ngay" sau mở TK, "Học có thầy" (khóa tân thủ có người giảng), Forum/Zalo + chuyên viên phân tích → chờ DSC xác nhận; license Mixkit (nhạc + SFX); nhân vật AI → cân nhắc nhãn "có sử dụng AI" khi chạy thật.
