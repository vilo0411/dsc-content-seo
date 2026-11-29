# Industry packs

Rule / dữ liệu **theo ngành**, dùng chung cho mọi project cùng ngành. Bật trong `projects/<p>/project.json` → `"packs": ["finance-vn"]`.

| Pack | Ngành | Nội dung |
|---|---|---|
| `finance-vn/` | Chứng khoán, ngân hàng, fintech VN (YMYL) | compliance quảng cáo tài chính, fact cấu trúc thị trường, script số liệu, term background |

Thứ tự ưu tiên khi 2 nguồn cùng nói về 1 việc: `projects/<p>/` (brand) > pack (ngành) > engine (`.agents/`, chung).

Tạo pack mới: thư mục `.agents/packs/<tên>/` với `README.md` (khi nào bật, agent đọc gì, script nào chỉ dùng cho ngành) + `rules/*.md`. Không đặt tên brand trong pack.
