# Domain Video

Module tạo video từ nội dung trong project, dùng LumReels như engine cục bộ. Không cần server web, API Claude hoặc scheduler. Agent sở hữu kịch bản và cảnh; CLI sở hữu gate, phiên bản, render và kiểm chứng. Đánh giá upstream: [lumreels-review.md](lumreels-review.md).

## Cài và kiểm môi trường

```bash
python3 scripts/video.py setup
python3 scripts/video.py doctor
```

Setup clone engine vào `scratch/video-runtime/lumreels`, checkout commit trong engine.json, cài npm theo package-lock upstream và venv Edge TTS theo requirements.txt. Cần Node ≥22, FFmpeg/ffprobe, Chrome và Python có venv/pip. Không cài vào Python hệ thống. Thư mục scratch gitignored.

Cấu hình tùy chọn: `MKT_VIDEO_ENGINE` = checkout engine khác (vẫn phải đúng commit); `MKT_VIDEO_PYTHON` = Python có edge-tts; `CHROME_PATH` = Chrome executable. Project qua `MKT_PROJECT` hoặc .active-project như các script khác. Không có biến API key nào cần thiết.

Bản vá `project-fonts-v1` chỉ mở rộng availableFonts bằng manifest project, không đổi palette/font dùng chung. Setup không tự cập nhật engine. Nâng phiên bản phải sửa engine.json, đối chiếu bản vá, chạy test và smoke test trước khi dùng lại.

## Job và phiên bản

- Độc lập: `projects/<p>/knowledge/4-channels/video/VID-YYMMDD-slug/`.
- Campaign: `projects/<p>/knowledge/6-campaigns/CMP-*/video/VID-YYMMDD-slug/`.
- `job.json`: project, campaign, nguồn/hash, title, duration, style, TTS, version, trạng thái, bộ đếm QA và xác nhận duyệt.
- `v1/`: brief.md, script.json, storyboard.md, review.html; sau prepare có brand.json, prepared.json, font-manifest.json, PROMPT.md, scene/index.html và asset cục bộ. Agent được sửa cảnh trước duyệt MP4.
- Kết quả: preview.jpg, silent.mp4/cache, out.mp4, render.json, qa-script.json, qa-video.json, inspect.json, log thao tác. `approved/` chứa xác nhận và MP4 đã duyệt; `delivery/` là bản bàn giao nội bộ.

Approval gắn hash input/output, không chỉ tên file. Đổi script cần duyệt lại script; đổi scene/asset cần render và QA lại; bản video đã duyệt chỉ sửa bằng revise. CLI khóa theo job, phục hồi lock khi PID đã chết. Không chỉnh file job/approval bằng tay.

## Schema kịch bản

```json
{
  "title": "Tiêu đề",
  "cta_url": "<host><primary_cta_path>",
  "scenes": [
    {
      "duration": 8,
      "heading": "Ý chính",
      "text": "Chữ trên màn hình",
      "narration": "Lời đọc được duyệt.",
      "sources": ["knowledge/1-brand/profile.md"]
    }
  ]
}
```

Tổng duration khớp brief (15–90 giây); mỗi cảnh ≥2 giây. Heading/narration không trống. Text/narration có số phải khai nguồn; URL chỉ own_domains/whitelist, file chỉ trong project. Máy kiểm được nguồn tồn tại/được phép, không chứng minh nguồn hỗ trợ claim: agent và người duyệt phải đối chiếu.

Style `explainer`, `list`, `product` tạo starter có thể chỉnh. Token lấy từ brand; brand không có vai trò màu DSC thì dùng thứ tự palette của project. Kiểm bằng mắt trước khi sử dụng cho brand mới. Không bật theme mùa vụ trong bản đầu.

## Quy trình duyệt creative 4 bước (user chốt 03/12/2026)
Không làm liền tới output rồi mới cho xem. Mỗi bước chờ user OK mới sang bước sau; góp ý ghi theo mã cảnh (`A11-C3`) và chỉ sửa đúng cảnh đó.
1. **Whiteboard lo-fi** (kịch bản + phác thảo): storyboard JSON (`concepts[].scenes[]`: lời đọc, chữ trên hình, khung `boxes`, chuyển động, footage) → `python3 scripts/video_whiteboard.py <storyboard.json>` → HTML mở offline. JSON là nguồn duy nhất, agent nào cũng sửa được. Góp ý: ô đỏ dưới mỗi cảnh → nút "Tải góp ý" ra `wb_comments_<ver>.json`.
2. **Khung hình + giọng** (gửi cùng lúc): board 1 khung tĩnh/cảnh render từ chính HTML sẽ xuất video + ảnh 4:5; bảng chọn footage B-roll; file nghe giọng + nhạc + phụ đề (TTS + beat fit).
3. **Animatic**: render nhanh độ phân giải thấp có tiếng, kiểm nhịp chuyển cảnh.
4. **Xuất cuối**: mỗi concept 4 format — ảnh 4:5, video voice, video chỉ nhạc (không phụ đề), B-roll + voice.
Lời đọc không đọc nhãn mục ("Học:", "Tập:"); nhãn chỉ hiện trên hình. Phần tử xuất hiện sau phải biến đổi tại chỗ, không chừa chỗ trống.

## Render, TTS và QA

`prepare` chỉ chạy sau Gate 1: tạo từng đoạn TTS, đo duration bằng ffprobe, cache theo provider/voice/language/text rồi chép vào asset phiên bản. Lời dài hơn cảnh trừ 0,3 giây thì dừng. Caption hiển thị từng đoạn trọn lời, chưa có căn từng từ.

Giao diện `video_tts.synthesize(text, cache, provider, voice, language)` trả file, duration, text và metadata. Mặc định edge với Nam Minh; lỗi NoAudioReceived thử tối đa ba lần rồi dừng. Có thể tạo job bằng `--tts-provider gtts` để dùng giọng Google Translate miễn phí khi Edge không ổn định. Hai provider có cache riêng, không tự đổi provider/giọng giữa chừng. Cả hai gửi lời qua mạng; lỗi không tạo file im lặng. Google Cloud/Gemini chưa nối vào `video.py`; đã dùng được ngoài CLI qua toolchain tham chiếu `projects/dsc/knowledge/6-campaigns/CMP-261203-video-mo-tai-khoan-f0/video/demo-a06-a04/src/` (`voice_v04.py`: Gemini 2.5 Flash TTS bằng service account `GCP_SA_KEY` trong `.env`, kiểm transcript từng take bằng `review_take.py`; `beat_fit.py`: khớp câu với phách nhạc; `finish_v04.py`: mix, ducking, bản chỉ nhạc). Bài học: `learnings.md`. Khi bổ sung phải giữ đầu ra này và cache tách provider/model/voice/settings. Tham khảo [gTTS](https://gtts.readthedocs.io/en/v2.5.4/module.html), [Edge NoAudioReceived](https://github.com/rany2/edge-tts/issues/512).

Bridge dựng hình riêng bằng engine render, giữ silent.mp4 theo hash input hình. Trộn lại nhạc/giọng dùng lại video im lặng nếu hình không đổi. Nhạc/SFX tổng hợp qua LumReels, giọng riêng được duck nhạc và chuẩn hóa hai lượt. Không dùng fallback trả video im lặng của upstream.

QA video kiểm H.264/1080×1920/30fps, lệch duration ≤0,1s, audio stream, −14 LUFS ±1,5 và peak ≤−1dBTP. Kiểm scene bằng Chrome tại mốc cảnh/caption: font/glyph/fallback, logo, text/caption đúng script, màu brand, vùng an toàn trái 80/phải 180/trên 180/dưới 300px, chữ ≥28px, seek lùi tất định. Preview 16 khung để người xem thêm. DOM/SVG là đường ưu tiên; chữ trong Canvas/WebGL chưa được kiểm đầy đủ nên không dùng để chứa nội dung chính trong v1.

HyperFrames 0.9.102 có false positive `gsap_timeline_registered_before_async_build` khi quét runtime LumReels: Array.from() sau document.fonts.ready bị nhận nhầm thành GSAP .from(). Adapter lưu finding dưới advisory khi cảnh không tự gán __timelines; tween runtime thực tế tạo đồng bộ trước đăng ký. Các lỗi lint khác vẫn chặn QA; kiểm seek lùi bổ sung xác nhận khung không đổi.

CLI không có cơ chế xác thực người dùng: --reviewer/--note là dấu vết xác nhận do agent ghi theo chỉ thị chat, không phải chữ ký số. Luôn xem/nghe video để kiểm fact, chất lượng hình, phát âm, quyền asset. Mỗi stage tối đa hai input khác nhau được QA; chạy lại input không đổi trả báo cáo cũ. Hết lượt chỉ revise khi user điều chỉnh brief/yêu cầu sửa.

## Kiểm thử

```bash
python3 -m unittest discover -s tests -p test_video.py
python3 scripts/video_smoke.py --live-tts
# Khi Edge lỗi dịch vụ:
python3 scripts/video_smoke.py --live-tts --tts-provider gtts
```

Smoke gửi lời mẫu tới Edge và render demo DSC theo project active vào scratch/video-smoke/<project>. Không tạo job, không duyệt hoặc publish. Video mẫu này dành kiểm tích hợp của project tài chính; project ngành khác nên cung cấp fixture phù hợp thay vì chạy mẫu chứng khoán. Xem smoke-result.json, preview.jpg, out.mp4, inspect.json. Chạy lại render cùng scene kiểm cache; không cần chạy TTS mới khi text/voice không đổi.

Giấy phép engine và dependency giữ theo upstream; export kèm LICENSE/THIRD_PARTY_NOTICES. Không phân phối code hoặc font mà thiếu notices tương ứng. Kho engine và venv không commit; media/cache sinh ra được gitignore để repo không phình lớn.
