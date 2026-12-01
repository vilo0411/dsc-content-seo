# Đối chiếu LumReels với workspace marketing

Đã đọc mã nguồn commit `f92512c32b3240f5f80c4d4622222471e6d4df3b`, package version 0.1.0. Đây là snapshot được tích hợp, không tự cập nhật theo main.

## Kiến trúc upstream

`generator/` quản lý job, prompt, Claude API/headless, rewrite và audio job. `engine/` chứa runtime VideoScene, thư viện/font offline, lint, preview, HyperFrames render và DSP/audio. `templates/` chứa catalog/guidance mô tả phong cách; không phải tập video template đã render. `mcp/`, CLI và REST gọi chung job manager. `edit/` là pipeline thử nghiệm riêng cho footage.

Cảnh dùng `VideoScene.define({duration, fps, width, height, render(t)})`. Runtime nối hàm seek với timeline GSAP để HyperFrames gọi đúng khung hình. DOM/SVG/Canvas/WebGL có thể dùng chung; cảnh không được phụ thuộc khung trước, Math.random hoặc đồng hồ thật. Preview lấy 16 khung. Renderer xuất H.264 1080×1920, mặc định 30fps; job API hiện từ chối aspect khác 9:16. Khả năng video dài trong upstream chưa được coi là khả năng đã nghiệm thu của module này.

Âm thanh gồm nhạc/SFX tổng hợp và TTS; engine hỗ trợ mix/normalize và thay audio mà giữ hình. Điều này phù hợp nhu cầu đổi giọng, nhạc hoặc A/B thông điệp. Chế độ agent ngoài cho phép dùng Codex hoặc agent khác viết cảnh, không phụ thuộc khóa Claude API.

## Những phần được dùng và phần không đưa vào

| Hạng mục | Quyết định |
|---|---|
| Runtime, preview, renderer | Dùng engine trực tiếp qua Node bridge |
| Audio mix/DSP, nhạc/SFX | Dùng; giọng nằm sau provider interface riêng |
| Guidance phong cách | Tham khảo bố cục/chuyển động; brand project ưu tiên |
| Generator job manager | Không dùng: lưu jobs/ chung, không có project isolation |
| Prompt gốc | Không dùng: có quy tắc giữ palette/font mẫu và tự điền slot thiếu |
| Web UI, scheduler, xuất Drive | Chưa tích hợp; dashboard workspace sở hữu review |
| API/Claude headless auto | Chưa tích hợp; agent hiện tại tạo nội dung |
| Edit footage | Ngoài phạm vi v1 |

## Các vấn đề tích hợp đã xử lý

1. `availableFonts()` chỉ đọc engine/fonts/fonts.json. Font brand như Plus Jakarta Sans sẽ bị lint từ chối. Bản vá bổ sung manifest project theo process environment, giữ danh mục engine gốc.
2. `render()` bắt lỗi mix rồi copy silent video sang đầu ra và vẫn trả ok:true. Adapter dựng silent chủ động và yêu cầu mix thành công, sau đó kiểm audio stream/loudness.
3. `buildMix()` chỉ cảnh báo khi lời chồng đoạn/cuối video. Module đo từng đoạn TTS trước khi dựng và chặn đoạn vượt thời lượng.
4. `runJob()` tự preview/render sau sinh cảnh; không có hai gate marketing. Workspace quản lý gate riêng bằng hash, dùng engine ở cấp thấp hơn job manager.
5. `npm start` chạy update script. Module không dùng npm start; pin checkout/package-lock và gọi engine trực tiếp.
6. `lintScene` kiểm tĩnh qua regex, không chứng minh mọi hành vi JS hoặc chất lượng hình. Module bổ sung kiểm DOM tại thời điểm cảnh/caption, font QA và kiểm seek lùi; vẫn cần kiểm bằng mắt/nghe.

## Giới hạn và đường mở rộng

V1 chưa có web app đa người dùng, xác thực duyệt, scheduler, kho footage/AI avatar hoặc auto publish. Google TTS cần xác định Cloud TTS/Gemini/model/voice trước khi triển khai, không thể suy ra chỉ từ thông tin “API key Google”. Chỉnh footage có dependency Python/model/GPU riêng nên phải nghiên cứu và thử riêng trên Apple Silicon.

Nguồn: [README](https://github.com/lumtekvn/lumreels/blob/f92512c32b3240f5f80c4d4622222471e6d4df3b/README.vi.md), [jobs](https://github.com/lumtekvn/lumreels/blob/f92512c32b3240f5f80c4d4622222471e6d4df3b/generator/jobs.mjs), [prompt](https://github.com/lumtekvn/lumreels/blob/f92512c32b3240f5f80c4d4622222471e6d4df3b/generator/prompt.mjs), [render](https://github.com/lumtekvn/lumreels/blob/f92512c32b3240f5f80c4d4622222471e6d4df3b/engine/render.mjs), [audio](https://github.com/lumtekvn/lumreels/blob/f92512c32b3240f5f80c4d4622222471e6d4df3b/engine/audio/mix.mjs), [license](https://github.com/lumtekvn/lumreels/blob/f92512c32b3240f5f80c4d4622222471e6d4df3b/LICENSE).
