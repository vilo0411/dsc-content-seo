---
Created: 2026-11-29
Updated: 2026-11-29
Status: Chờ duyệt outline
---

# Kết quả: Có nên đầu tư crypto

Đã tiếp tục đúng slug `co-nen-dau-tu-crypto`, tạo outline và chuyển registry từ **Planned → Outlining**. Đã xử lý vướng mắc thiếu nguồn của lượt trước bằng research-context, payload GSC và cache SERP mới. **Dừng tại Gate 1 chờ duyệt outline; chưa viết draft, chưa tự duyệt hoặc publish.**

## File kết quả

- Outline: [co-nen-dau-tu-crypto.md](../../3-seo/content/1-outlines/co-nen-dau-tu-crypto.md).
- Báo cáo kiểm outline: [outline-lint.txt](outline-lint.txt).
- `outputs.json`: đúng seo_slug trong registry, outcome `waiting_review` thay trạng thái blocked cũ.
- Handoff project DSC đã lưu cho bước duyệt outline.

## Đề xuất để duyệt

Khung **Review**, 1.250 từ dự kiến, 8 H2: điều kiện nên/không nên → cơ hội và mất vốn → tính vốn theo mức chịu lỗ → pháp lý → so với cổ phiếu → DSC → FAQ → kết luận. Không có hướng dẫn chọn sàn hoặc thao tác mua crypto.

Lập trường: Chưa nên chuyển tiền nếu khoản lỗ ảnh hưởng sinh hoạt hoặc chưa kiểm tra được điều kiện giao dịch. Khi đủ điều kiện, tính vốn từ số tiền chịu mất thay vì khuyến nghị một tỷ lệ chung.

Hai phần bổ sung: ngân sách chịu lỗ 2 triệu tương ứng vốn 4 triệu trong kịch bản giảm 50%, nhưng chỉ 2 triệu nếu dự tính mất toàn bộ; khoản đầu tư giảm 50% phải tăng 100% để hòa vốn. Tất cả là mô phỏng, không phải dự báo hoặc tỷ lệ phân bổ khuyến nghị.

## Nguồn và giới hạn

- GSC: `sc-domain:dsc.com.vn`, kỳ **30/08–27/11/2026**, page/query, mọi quốc gia và thiết bị, regex `crypto|tiền ảo|tien ao`, **82/82 dòng, truncated=false**. Không có dòng exact keyword. Tổng của cả nhóm query không gán cho keyword bài này.
- Bài live `cach-dau-tu-tien-ao` chủ yếu hướng dẫn nhưng có một phần nên/không nên. Outline ghi rõ giao nhau và ranh giới; không sửa bài live. Link ngược chỉ đề xuất cho sau publish.
- Báo cáo cannibalization toàn property **100/2.479 dòng, truncated=true**; không lấy việc vắng mặt làm bằng chứng không trùng.
- Cache SERP ngày 29/11/2026: 8 organic, không PAA/related; giữ SERP_CHECK, không mua lượt tìm kiếm mới. Extract thêm các URL còn lại bằng script; chỉ 3 trang có nội dung dùng được, gồm 2 bài đánh giá và 1 bài giải thích thuật ngữ. Median 1.294 từ thiếu tính đại diện top 5; outline công khai giới hạn này. Không khẳng định khoảng trống của các trang chưa đọc được.
- Script gán toplist 9% trong khung HỖN HỢP. Đọc nội dung cho thấy “an toàn nhất” không phải danh sách xếp hạng; đề xuất Review để duyệt, không tự coi lựa chọn này đã được duyệt.
- Đã đọc Nghị quyết 05/2025/NQ-CP trên Cổng Chính phủ, dùng Điều 7 cho điều kiện giao dịch. Không suy đoán đơn vị đã được cấp phép hoặc khuyến nghị sàn. Khi drafting cần kiểm lại tình trạng văn bản và thông tin cấp phép.
- Không dùng số phí/thời gian eKYC đang `needs_confirmation` trong brand-facts để quảng bá.

## QA

- **outline_lint: PASS**, 0 CRITICAL, 0 MAJOR, 1 MINOR; entities 100%, 2 Information_Gain, 3 EAV, 3 internal links nội dung.
- **⚠️ Remaining issues:** Cảnh báo MINOR `FMT-mismatch` về Review so với nhãn toplist 9%; cần người duyệt xem lựa chọn khung cùng giới hạn nghiên cứu.
- Đã chạy `qa_gate.py` trên outline theo AGENTS: **FAIL tầng A**, score 73, coverage 78, trust 90. Công cụ áp kiểm draft nên báo thiếu Title/Meta trong YAML, link ở thân bài, FAQ dạng draft và ảnh; đồng thời báo câu dài, ngoặc kép trong ghi chú nghiên cứu. Không sửa outline thành draft để làm qua gate, không báo QA PASS, không chạy QA độc lập sau FAIL. Báo cáo này không phải kiểm chất lượng một draft đã viết.
- Chưa có draft nên chưa có slop score hoặc QA draft đạt để trình duyệt Gate 2. Các kiểm đó phải thực hiện sau khi outline được duyệt và viết draft.

## Bước chờ duyệt

**Duyệt outline trong Studio**, nhất là khung Review, ranh giới với bài hướng dẫn tiền ảo và giới hạn SERP. Chỉ sau khi registry là `Outline-Approved` mới được drafting, kiểm nguồn mới và chạy đầy đủ QA. Không còn câu hỏi thiếu đầu vào bắt buộc ở lượt này.

Dashboard DSC được dựng cuối lượt bằng `python3 scripts/build_content_index.py --project dsc --no-portfolio` để hiển thị outline ở mục Chờ duyệt; không dựng project khác.

## QA cập nhật sau khi sửa phân loại giai đoạn

Lệnh `qa_gate.py` đã được sửa để dùng `outline_lint` cho file trong `1-outlines`, thống nhất với cổng duyệt outline của Studio. Đã chạy lại trên đúng file: **PASS**, CRITICAL 0, MAJOR 0, MINOR 1 (khung Review trong SERP hỗn hợp). Kết quả FAIL trước đó do áp bộ kiểm draft lên outline đã được thay bằng kết quả kiểm outline phù hợp. Các tầng QA dành cho draft vẫn bắt buộc khi viết draft.

Dàn ý dừng ở Gate 1 chờ user duyệt; chưa có draft và chưa publish.
