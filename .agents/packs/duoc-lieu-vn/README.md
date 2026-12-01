# Pack: duoc-lieu-vn — dược liệu, nông nghiệp dược liệu Việt Nam (YMYL một phần)

Bật cho project có `"packs": ["duoc-lieu-vn"]` (vd `projects/duoc-lieu/`). Rule riêng của 1 site (giọng tác giả, silo, schema JSON) nằm ở `projects/<p>/rules/`, không ở đây.

## Agent đọc khi
| File | Mở khi |
|---|---|
| `rules/compliance-duoc-lieu.md` | Mọi bài / copy có nhắc công dụng, sức khỏe, thuốc BVTV, giá thu mua; bước QA trước `/approve` |
| README này §Thuật ngữ | Viết / sửa bất kỳ bài nào trong ngành |

## Thuật ngữ chuẩn ngành
GACP-WHO (không gọi "chuẩn organic") · GMP / GMP-WHO · Sơ chế (không "chế biến") · Thu hái (không "thu hoạch" khi nói về dược liệu) · Hoạt chất (không "chất bổ" / "chất chữa bệnh") · Dược liệu khô / tươi ghi rõ khi nêu giá · HTX viết đủ "hợp tác xã" lần đầu.

## Fact cấu trúc không hết hạn (dùng khi mất nguồn — AGENTS.md §2 rule 2)
Tên khoa học theo POWO / GBIF (không tự dịch) · chuẩn thực hành tốt trồng trọt và thu hái cây thuốc: GACP-WHO (Bộ Y tế áp dụng theo Thông tư 19/2019/TT-BYT) · giá thu mua luôn kèm đơn vị (VNĐ/kg, khô/tươi), vùng và mốc tháng — không có nguồn thì không nêu số.

## Nguồn ưu tiên
Dược điển Việt Nam · Viện Dược liệu (Bộ Y tế) · Bộ NN&PTNT / Trung tâm Khuyến nông · POWO (Kew), GBIF, Wikidata cho định danh loài · Cục Bảo vệ thực vật cho danh mục thuốc BVTV được phép.
