# Marketing workspace: HTML Reader và Studio

## Hai chế độ

| Chế độ | Cách mở | Dùng để |
|---|---|---|
| HTML Reader | Mở `projects/<project>/knowledge/0-dashboard/studio-html/index.html` bằng Chrome/Edge | Xem ở công ty: đọc tài liệu, báo cáo MCP, kế hoạch, internal link map và topical coverage. Không cần Python, server, MCP hoặc máy render. |
| Studio | `python3 scripts/marketing_studio.py --port 4310` → `http://127.0.0.1:4310` | Làm việc ở nhà: tạo/sửa bản nháp, QA, duyệt, chạy agent/render, quản lý kế hoạch và thùng rác. |

Studio → **HTML cho công ty → Xuất bản HTML mới** tạo một file tự chứa và `marketing-html.zip`. Tải/copy HTML hoặc giải nén ZIP rồi mở `index.html` trên máy công ty. Bản xuất chứa tài liệu, dữ liệu và thumbnail tại thời điểm xuất; không chứa MP4, thông tin đăng nhập hay kết nối API. Các nút ghi dữ liệu được ẩn; bản HTML không ghi ngược workspace và không tự cập nhật. Bản xuất có dữ liệu marketing nội bộ nên được gitignore cùng cache báo cáo.

## Viết bài SEO và tạo video

- **Bài viết SEO → Bài SEO mới**: nhập từ khóa, đối tượng và yêu cầu bổ sung → xem lại → **Bắt đầu nghiên cứu & lên dàn ý**. Studio lưu yêu cầu và chạy agent khi máy có Codex CLI. Nếu thiếu CLI, lưu yêu cầu rồi copy sang agent.
- **Video Studio → Video mới**: nhập chủ đề, nền tảng, thời lượng và yêu cầu → xem lại → **Bắt đầu viết kịch bản**. Lượt đầu dừng ở gate kịch bản.
- Sau khi bắt đầu, trang của nội dung hiển thị quy trình, trạng thái đang chạy/chờ, kết quả và **Bước tiếp theo**. Đầu ra xuất hiện ngay trên trang sau khi tác vụ hoàn tất; không cần chuyển sang Công việc agent để tìm file.
- SEO: mở và duyệt dàn ý tại trang bài → **Viết bản nháp & QA** → mở bản nháp để chỉnh/QA/duyệt → hoàn tất. Duyệt outline chưa tự gọi lượt viết draft; nút tiếp tục xuất hiện ngay sau khi duyệt thành công.
- `qa_gate.py` nhận file trong `1-outlines` bằng bộ kiểm `outline_lint`, thống nhất với nút QA và duyệt dàn ý trong Studio. Các tầng lint/slop/fact dành cho bản nháp tiếp tục áp dụng đầy đủ khi có draft; không kiểm dàn ý theo cấu trúc bài hoàn chỉnh.
- Video: kiểm tra/duyệt kịch bản → chuẩn bị giọng và đầu vào → giao agent dựng cảnh → render MP4 → QA và duyệt video. Kịch bản có bản đọc theo cảnh; MP4 xem ngay tại trang video. Gate thực tế vẫn được kiểm ở engine.
- **Thông báo** trên thanh đầu trang giữ tối đa 40 tác vụ gần nhất theo project, đánh dấu chưa đọc trên trình duyệt và có nút mở kết quả/bước tiếp theo. Đây là thông báo trong Studio. Có thể rời trang nội dung khi tác vụ chạy; cần giữ server Studio hoạt động.
- QA chưa đạt, lỗi tác vụ, bị dừng và mất kết nối có trạng thái riêng. Hoàn tất một lượt agent không đồng nghĩa bài/video đã được duyệt.
- Agent ghi `outputs.json` cạnh `result.md` với `seo_slug` hoặc `video_job_id` thực tế để nối công việc về đúng bài/video. Kết quả cũ được nối khi có đường dẫn đầu ra chính xác; nếu chưa xác định được, Studio hiển thị kết quả lượt làm và cho bổ sung yêu cầu.
- Nếu nghiên cứu thiếu cấu hình DataForSEO, Studio dừng trước khi gọi agent/API và hiện **Nghiên cứu đang chờ kết nối Google**. Bấm **Kết nối DataForSEO** để nhập API login/password trong Studio; sau khi lưu, bấm **Tiếp tục nghiên cứu** trên cùng yêu cầu. Chưa lưu cấu hình thì không tạo thêm lượt agent chỉ để gặp lại lỗi thiếu kết nối.
- Kết nối lưu riêng tại `projects/<p>/cache/studio/connections.json` với quyền `0600`; worker nạp vào môi trường khi chạy. Có thể dùng biến môi trường hoặc `.env` ở root; cấu hình riêng project được ưu tiên. API chỉ trả trạng thái có/thiếu cấu hình; không trả lại login/password. Lưu cấu hình không xác thực tài khoản hoặc gọi API trả phí.
- Agent chạy trong `workspace-write` với `sandbox_workspace_write.network_access=true` để nghiên cứu SERP và đọc nguồn công khai; quyền ghi vẫn giới hạn trong workspace. Không thay chính sách phê duyệt hoặc bỏ sandbox. Nếu CLI không được dùng MCP, phiên có connector có thể lưu cache/payload đúng property rồi tham chiếu bằng `research-context.md` cạnh brief.
- Trên Python.org macOS, nếu thiếu CA mặc định và đã cài `certifi`, worker dùng bộ CA của `certifi` qua `SSL_CERT_FILE`. Giữ nguyên `SSL_CERT_FILE`/`SSL_CERT_DIR` do người dùng cấu hình; không tắt xác thực chứng chỉ HTTPS. Lỗi DNS trong agent cần so với môi trường Studio vì sandbox không có mạng cũng có thể báo lỗi phân giải tên miền.
- Agent phải ghi `outcome` trong `outputs.json`: `state` là `blocked`, `waiting_review` hoặc `completed`, kèm `message` và `code`. `blocked` giữ trạng thái chờ bổ sung, hiển thị kết quả/câu hỏi trên trang bài kể cả khi slug đã có trong registry. Kết quả cũ có YAML `Status: Chờ bổ sung dữ liệu` cũng được nhận diện; tiến trình thoát thành công chưa đồng nghĩa nghiên cứu thành công.

## Từ dữ liệu đến công việc

**Nguồn dữ liệu → Kế hoạch tiếp theo → Xem bằng chứng → Tạo công việc → Sản xuất → QA → Review → Bàn giao.**

- GSC pages: so kỳ trước để tìm trang mất clicks, CTR thấp và trang gần top.
- MCP reports: content decay, opportunities, cannibalization, topic clusters, SEO findings. Giữ nguyên payload, property, kỳ dữ liệu và giới hạn trả về.
- Snapshot + taxonomy: trang thiếu link vào, thiếu hub/pillar; ghép GSC để ưu tiên trang có traffic.
- Kế hoạch mặc định gợi ý tối đa 12 việc/tuần, mỗi trang một việc, bỏ các bài đang xử lý và tín hiệu cũ. Có thể mở tất cả tín hiệu, sửa tên/ưu tiên/ngày dự kiến/ghi chú và chuyển trạng thái. Tạo công việc từ cùng một tín hiệu không nhân bản request.
- Điểm 0–100 là quy tắc ưu tiên nội bộ, không phải điểm authority của Google, dự báo tăng traffic hay cam kết kết quả. Không tự gộp, redirect hoặc xóa URL từ cảnh báo MCP. Trước khi tối ưu vẫn phải kiểm SERP/intent và giữ các gate hiện có.

Studio đọc cache theo project, chưa có kết nối MCP trực tiếp. Nút đồng bộ lưu brief để agent có connector thực hiện. Nếu agent đang chạy không có MCP, phải báo chưa đồng bộ; không coi cache cũ là kết quả mới.

Lưu output thô từ MCP:

```sh
MKT_PROJECT=<slug> python3 scripts/dashboard_cache.py save pages --file scratch/pages.json
MKT_PROJECT=<slug> python3 scripts/studio_reports.py save decay --file scratch/decay.json
MKT_PROJECT=<slug> python3 scripts/studio_reports.py save opportunities --file scratch/opportunities.json
MKT_PROJECT=<slug> python3 scripts/studio_reports.py save cannibalization --file scratch/cannibalization.json
MKT_PROJECT=<slug> python3 scripts/studio_reports.py save clusters --file scratch/clusters.json
MKT_PROJECT=<slug> python3 scripts/studio_reports.py save findings --file scratch/findings.json
```

Cả hai script từ chối property khác `project.json.gsc_property`. Tổng KPI dùng `meta.totals` của MCP. Trang ngoài tập chi tiết bị giới hạn hiển thị **Chưa có**, không gán 0 clicks. GSC đo hiệu quả tìm kiếm; link vào/ra lấy từ snapshot đúng host và `content_path`. Các báo cáo toàn property được ghi rõ phạm vi; quy tắc tạo việc theo trang chỉ dùng URL thuộc vùng nội dung của project. Báo cáo cũ không tạo thêm tín hiệu mới.

## Bản đồ và topical coverage

- **Bản đồ nội dung:** tổng thể pillar/hub hoặc chọn từng nhóm để xem các bài; kéo, phóng to/thu nhỏ, tìm kiếm, bấm nút để xem anchor/link vào-ra; chuyển giữa link thực tế và link cần có. Cạnh nét đứt là thiếu link bắt buộc theo taxonomy.
- **Topical coverage:** từng nhóm có số trang kỳ vọng/đã có trong snapshot, số thiếu link cha và số trang có dữ liệu GSC. Các ô cho biết đã có, thiếu link cha hoặc chưa có trong snapshot. Chưa có trong snapshot không đồng nghĩa chưa tồn tại: kiểm registry và crawl trước khi viết mới.
- **Internal Link:** bảng lọc, gợi ý link đích, backfill, dựng audit/topical map, xem và verify plan sửa CMS thủ công.

## Biên tập, duyệt và CRUD

- Bản thủ công mới: **Social & nội dung → Bản nháp thủ công**, chọn social/email/landing/ads. Bài SEO mới vẫn qua brief/outline để giữ gate.
- Editor: đọc và sửa văn bản ngay trên trang nội dung hoặc trong cửa sổ biên tập. Dàn ý/bản nháp SEO hỗ trợ bôi đen nhận xét theo đoạn. Lưu giữ hash chống ghi đè và backup; sửa SEO ghi revision log trước khi ghi file. Kiểm tra nội dung tự chạy sau khi lưu; lỗi vẫn giữ bản sửa và chặn nút duyệt trên bản chưa đạt.
- Review: xem đúng phiên bản, yêu cầu sửa có người review/ghi chú hoặc duyệt qua engine. Outline/draft, creative và video giữ QA và gate riêng. Không đổi trạng thái bài thành đã duyệt bằng một nút trạng thái thông thường.
- Campaign: tạo, sửa brief, đưa cả thư mục chiến dịch vào thùng rác và khôi phục; cần đóng công việc/xử lý lịch chưa đăng trước khi lưu trữ.
- Công việc: tạo, sửa brief/trạng thái, chạy agent, mở kết quả, xóa/khôi phục. Phải dừng agent trước khi sửa/xóa công việc đang chạy.
- Kênh và lịch: tạo/sửa/xóa/khôi phục, có hash chống ghi đè. Kênh đang có lịch/công việc cần xử lý các tham chiếu trước khi xóa. Đánh dấu đã đăng thủ công cần URL thực tế.
- Bản đang làm: đưa vào thùng rác và khôi phục. Khôi phục từ chối ghi đè nếu đã có dữ liệu mới ở đường dẫn cũ.
- Bài trong registry: có thể ẩn khỏi danh sách Studio rồi khôi phục; không xóa trang website hoặc sửa kiến trúc site.
- Video: 5 bước có điều kiện thực tế; script JSON chưa duyệt có thể sửa trong editor. Bản đã duyệt cần tạo phiên bản mới. Các nút prepare/render/duyệt bị khóa khi chưa đủ đầu vào; engine tiếp tục kiểm hash và QA.
- Creative: sửa JSON của thiết kế chưa duyệt, giữ nguyên source/version/lịch sử duyệt; render để QA. Bản đã duyệt không bị ghi đè.

Bản Final, thư mục approved và delivery chỉ đọc. Thùng rác là nội bộ project, không có nút xóa vĩnh viễn. Studio không publish CMS, gửi email, đăng social hay chạy Ads.

## Nhận xét theo đoạn và kiểm tra tự động

1. Mở dàn ý/bản nháp SEO, bôi đen câu hoặc đoạn văn → **Nhận xét đoạn này** → nhập yêu cầu và **Lưu nhận xét**. Đoạn được đánh dấu, nhận xét nằm bên cạnh; tải lại trang vẫn giữ được.
2. Có thể thêm nhiều nhận xét hoặc **Góp ý toàn bài**, rồi bấm **Gửi N nhận xét để sửa**. Đây là thao tác chủ động gọi agent; chỉ lưu nhận xét chưa gọi agent hay sửa nội dung bài.
3. Agent sửa đúng tài liệu, giữ gate, ghi revision log và tự kiểm tra bản sửa. Studio trả lại bản mới và giữ nhận xét ở trạng thái **Đã có bản sửa · Bạn kiểm tra lại**. Người review xem rồi đánh dấu **Đã xử lý**; agent không tự đóng nhận xét.
4. Mỗi nhận xét gắn với hash của file, đoạn trích và vị trí chọn. Khi file đổi, nhận xét hiện **Bản trước** và không tự gắn sang câu khác. Nhận xét chưa gửi thuộc bản cũ cần bôi đen đoạn mới và **Gắn vào đoạn đang chọn** trước khi gửi lại. Hủy lượt sửa sẽ mở lại nhận xét.
5. Chỉnh trực tiếp bằng **Sửa văn bản → Lưu thay đổi**; không bắt buộc nhập một ghi chú sửa đổi riêng. Nội dung đang gõ được giữ khi tác vụ nền cập nhật. Nếu gõ tiếp trong lúc lưu, Studio báo phần mới chưa lưu và không ghi đè phần đang gõ.

Trong luồng SEO, người dùng không phải chạy QA riêng. Studio tự kiểm tra sau lượt agent tạo/sửa nội dung, sau khi lưu văn bản, và khi mở bản chưa có kết quả kiểm tra phù hợp. Giao diện chỉ hiện **Đang tự kiểm tra**, **Đã kiểm tra**, hoặc **Cần xử lý**; chi tiết kỹ thuật nằm trong mục mở rộng. Kết quả kiểm tra tự động hỗ trợ người duyệt, không thay việc đọc và xác minh nội dung. Cổng duyệt phía engine vẫn kiểm tra phiên bản thực tế.

Nhận xét lưu tại `knowledge/studio/annotations.json`; mỗi lượt gửi tạo một work request với `feedback.json`. Kết quả kiểm tra tự động lưu trong `cache/studio/quality/`, gắn với đường dẫn/hash/kênh và được dùng lại tối đa một giờ. Bản HTML xuất mang theo nhận xét để đọc; không thêm nhận xét hoặc gọi agent từ HTML.

## Theo project

Mở Studio ưu tiên project active. Đổi project trong UI đổi brand, registry, taxonomy, snapshot, property, cache, kế hoạch và thùng rác; không thay `.active-project` hoặc link `knowledge` của terminal. Worker chạy riêng với `MKT_PROJECT`. Project thiếu brand kit cần hoàn thiện trước khi sản xuất thiết kế. Thêm project bằng `scripts/project.py new`, sau đó tạo công việc Hồ sơ thương hiệu để chạy `/setup`.

```text
studio/                              Giao diện chung và các tương tác
scripts/marketing_studio.py          HTTP local, task queue, project isolation
scripts/studio_worker.py             Engine adapter theo project
scripts/studio_data.py               Cấu hình kênh, lịch, brief
scripts/studio_insights.py           Snapshot và GSC theo project
scripts/studio_strategy.py           Tín hiệu → kế hoạch, topical coverage
scripts/studio_workflow.py           CRUD, review, thùng rác
scripts/studio_reports.py            Import báo cáo MCP
scripts/studio_export.py             Xuất HTML tự chứa + ZIP
projects/<project>/knowledge/
  studio/                            Kế hoạch, feedback review
  work-requests/REQ-*/                Brief, metadata, kết quả agent
  0-dashboard/studio-html/            Bản HTML và ZIP để mang đi
  raw/gsc/studio-reports/             Payload MCP, gitignored
  3-seo/, 4-channels/, 6-campaigns/   File sản xuất hiện có
projects/<project>/cache/studio/      Task logs, backup, thùng rác
```

## Kiểm tra

```sh
python3 -m unittest discover -s tests
node --check studio/app.js
node --check studio/advanced.js
node --check studio/editor.js
node --check studio/production.js
node --test tests/studio_production.test.cjs
```

Kiểm thử agent không gọi LLM hay dịch vụ trả phí. Luồng agent thật cần Codex CLI đã đăng nhập; khi chưa có, dùng copy brief. HTML xuất được kiểm thử mở bằng `file://` khi offline; các thao tác CRUD được kiểm thử trên project fixture riêng.

## Duyệt ở máy không có Studio (máy công ty)

- **Outline có tóm tắt trực quan** (Studio và bản HTML): keyword, intent, persona, độ dài, khung SERP; khung **Thesis**; **bản đồ H2** với số từ, Information Gain và EAV gắn đúng H2 (bấm để nhảy tới H2); entity dùng/bỏ, FAQ/PAA, internal link, sản phẩm, giọng viết, cờ chống văn AI. Có cảnh báo khi tổng số từ các H2 lệch > 15% mục tiêu, thiếu Thesis/IG hoặc IG/EAV không khớp H2. Phần nghiên cứu (mục 1–4, 6–7) được thu gọn; mục Cấu trúc mở sẵn, mỗi H2 là một thẻ. Tóm tắt dựng từ YAML của bản đã lưu; file khác có YAML hiện thẻ "Thông tin đầu file".
- **Xuất lại khi tới gate:** `python3 scripts/build_content_index.py --html` (hoặc `python3 scripts/studio_export.py [--project <slug>]`). Ảnh thuộc việc đang chờ duyệt (outline/draft, chiến dịch/creative chờ duyệt, video chưa duyệt) được nhúng ở 1200px, tối đa 40 MB; ảnh khác giữ thumbnail.
- **Nhận xét trên bản HTML:** bôi đen → nhận xét (lưu trên trình duyệt đó) → **Tải file nhận xét (.json)** → mang về máy có Studio: `python3 scripts/studio_annotations.py import <file>`. Nhận xét giữ hash của bản đã xuất: file đã đổi thì hiện **Bản trước** để gắn lại, không tự chuyển sang câu khác. File của project khác bị từ chối; nhập lại cùng file không tạo trùng. Bản HTML không duyệt hay đổi gate.
- **Ảnh & tool trong outline:** khối `Visual_Plan` / `Tool_Plan` (mẫu trong `.agents/skills/outlining/references/brief-template.md`) hiện thành thẻ: phác thảo bố cục từng ảnh theo component của image-design-system (bìa, các bước, stat, bar, so sánh 2 kịch bản, thanh chia phần, bảng, ảnh chụp app), chữ trên ảnh, alt, nguồn, tên file; tool có ô nhập chạy thử được (cả trên bản HTML) cùng phương án thay thế khi CMS không nhúng được. Phác thảo cố ý chỉ xám + 1 màu nhấn, không phải thiết kế cuối. Ảnh có số chưa nằm trong outline bị đánh dấu (`outline_lint` VIS-number).
