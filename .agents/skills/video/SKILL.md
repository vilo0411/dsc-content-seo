---
name: video
description: Tạo video marketing dọc từ bài SEO, brief hoặc kịch bản theo brand project bằng LumReels; quản lý storyboard, giọng Việt, render, QA và hai gate duyệt. Không chỉnh clip quay hoặc tự đăng video.
model: sonnet
---

# Video marketing

Module dùng agent hiện tại viết kịch bản/cảnh và engine LumReels đã pin để render. Không cần Claude API. Bản đầu 15–90 giây, 1080×1920, 30fps, giọng Edge TTS miễn phí qua mạng; Google TTS bằng API key chưa triển khai.

Nếu Edge liên tục NoAudioReceived: có thể chọn `--tts-provider gtts` khi tạo job. Đây là giọng Google Translate miễn phí, không phải Google Cloud/Gemini bằng API key. Không tự đổi giọng/provider của job đang duyệt; ghi rõ provider và nghe lại MP4.

## Context

Đọc project active và project.json theo AGENTS.md; dùng `python3` nếu không có `python`.
Nạp context project, profile, brand.json, DESIGN.md, anti-ai-rules-blacklist, glossary, source-whitelist, rule compliance của các pack bật. Persona qua persona.py khi có đối tượng cụ thể. Không dùng font/màu của mẫu LumReels thay brand kit.

**Bài học từ feedback (đọc 1 lần/session, bắt buộc):** `.agents/domains/video/learnings.md` — nhịp giọng 3,3–4 âm tiết/s, nghỉ giữa ý, 1 câu = 1 take, nhạc sáng một bài liền, SFX 1/cảnh, phân cấp chủ thể, bộ xuất 3 bản. Giá trị riêng brand (cách đọc tên brand, câu cấm) ở `projects/<p>/context.md` mục Video.

Tham chiếu kỹ thuật và schema: [.agents/domains/video/README.md](../../domains/video/README.md). Chỉ đọc phần đang cần.

## Điều phối

1. `python3 scripts/video.py doctor`. Nếu thiếu engine/TTS: `python3 scripts/video.py setup`. Setup dùng git checkout đã pin và môi trường TTS riêng; không đọc API key.
2. Có bài/brief trong project: `video.py new <slug> --title "…" --source <file> [--duration 30] [--style explainer|list|product] [--campaign <CMP-id>]`. Nếu user chỉ đưa chủ đề, soạn brief có nguồn vào thư mục kênh video của project trước, ghi activity log. Không tạo bài SEO để làm đầu vào giả.
3. Viết `script.json` và hoàn thiện `brief.md` trong phiên bản mới. Hook → ý chính → CTA; mỗi cảnh có heading, text, narration, duration và sources. Không thêm số liệu hoặc claim để lấp ô. Nguồn số là URL whitelist hoặc file trong project, có bằng chứng tại nguồn đó.
4. `video.py qa <id> --stage script` → dựng dashboard + HTML Reader qua `python3 scripts/build_content_index.py --html` → trình ≤25 dòng và link review. Review HTML có storyboard. Dừng Gate 1.
5. Chỉ khi user duyệt đúng kịch bản: `video.py approve <id> --stage script --reviewer "<người duyệt>" --note "<tham chiếu xác nhận user>"`. Không coi user yêu cầu tạo video là duyệt nội dung chưa xem.
6. `video.py prepare <id>` tạo TTS, thời lượng thực, brand assets và starter. Đọc PROMPT.md để chỉnh cảnh theo nội dung. Starter có ba bố cục; có thể chỉnh HTML/SVG nhưng mọi khung phải là hàm thuần của t. Caption là từng đoạn narration, không tuyên bố phụ đề từng từ.
7. `video.py preview <id>` → xem ảnh; `video.py render <id>` → `video.py qa <id> --stage video`. Kiểm bằng mắt/nghe MP4, nội dung/fact, logo, màu, phát âm và CTA. Không chấp nhận chỉ dựa vào exit code renderer.
7b. **Cửa duyệt từng phần (trước khi render bản cuối).** Giọng: cho user nghe 3–5 giọng cùng một câu có tên brand. Nhạc: 3–8 bài ngắn đã khớp beat với lời. Sau đó cho nghe bản ghép audio trên trang HTML có hình chạy theo tiếng. User chọn xong mới render MP4 (learnings V001). Bộ xuất mặc định: nhạc + giọng, chỉ nhạc (không karaoke), B-roll nếu có footage (V002).
8. Máy PASS và review thủ công xong → build dashboard → trình Gate 2, chưa export. Tối đa hai vòng sửa–QA mỗi stage/version; hết lượt báo `⚠️ Remaining issues`. Không tự revise chỉ để đặt lại giới hạn QA.
9. User duyệt MP4: `video.py approve <id> --stage video --reviewer "…" --note "Đã xem/nghe và kiểm …; user xác nhận …"`, rồi `video.py export <id>` để bàn giao nội bộ. Không publish/gửi nền tảng. Ghi log tự động qua CLI; cuối lượt build dashboard.

## Sửa và khôi phục

- User yêu cầu sửa: `video.py revise <id> --note "<yêu cầu>"` tạo phiên bản mới, giữ phiên bản cũ; trở lại Gate 1. Không chỉnh bản đã duyệt.
- File kịch bản đã đổi sau duyệt: CLI chặn prepare/render; QA và duyệt lại. Không ghi hash duyệt thủ công.
- TTS lỗi hoặc lời dài hơn cảnh: báo lỗi, rút gọn lời/tăng thời lượng và trình duyệt lại. Không thay giọng bằng im lặng hoặc cắt mất lời.
- Engine lỗi: xem `<version>/<action>.log`, sửa nguyên nhân rồi chạy lại; cùng input không tính lại vòng QA. Không nâng HyperFrames độc lập khỏi engine lock.
- `/approve` hiện tại vẫn dành cho SEO. Với video dùng `/video approve <id> --stage script|video`.
