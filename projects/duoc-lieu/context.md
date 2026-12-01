# Marketing Context — Thư Viện Dược Liệu

> Cấu hình máy đọc: `projects/duoc-lieu/project.json`. Pack ngành: `.agents/packs/duoc-lieu-vn/` (compliance công dụng / thuốc BVTV / giá thu mua).

## Site & cách xuất bản
- **Site:** https://duoclieu.nguyenvietloc.com — blog SEO cá nhân (pSEO, phong cách PBN), tác giả duy nhất **Nguyễn Viết Lộc** (xưng "tôi").
- **Repo site:** `~/Documents/thu-mua-duoc-lieu` (React + Vite, deploy GitHub Pages khi push `main`). Repo chỉ chứa code, chức năng và bài đã publish (`content/wiki/*.json`, `content/wiki-hub/*.json`).
- **Viết / duyệt ở workspace này**, chuyển 2 chiều bằng `python scripts/site_sync.py` (`status` · `push <id>` sau `/approve` · `pull <id>` khi có người sửa ở site · `diff <id>`). Không commit / deploy repo site — user tự chọn file và push.
- **Chỉ đọc, không đụng:** `content/cay/`, `content/vung/` (money page giá thu mua — dữ liệu sản phẩm, sửa ở repo site), `content/site.json`, `content/partners.json`, `content/_drafts/wiki-yte/` (cổng YMYL, chờ review y khoa).

## Kiến trúc nội dung (silo, 1 chiều)
Wiki chung `/kien-thuc/<id>` → Hub theo cây `/kien-thuc/ky-thuat-trong-<cay>` → Money cây `/thu-mua-duoc-lieu/<cay>`. Link nội bộ dạng tương đối `/kien-thuc/...`. Chi tiết: `knowledge/1-brand/profile.md`, `knowledge/1-brand/PRD-nguyenvietloc-duoclieu.md` §8.3.

## Người đọc
P1 hộ trồng nhỏ lẻ ("bà con") · P2 hợp tác xã / trang trại · P3 đầu mối thu gom — `knowledge/1-brand/personas.md`.

## Đầu ra / chuyển đổi
Không bán hàng trực tiếp. Chuyển đổi = người đọc vào money page cây / liên hệ (`/lien-he`) / landing đối tác thu mua (liên kết ba bên VIETMEC — không viết như kênh chính thức của đối tác). CTA không bắt buộc ở mọi bài (`project.json` → `lint.require_cta: false`).

## Rule riêng project (đọc khi viết / sửa bài)
| File | Khi |
|---|---|
| `projects/duoc-lieu/rules/seo-content-anti-ai.md` | Giọng tác giả, ranh giới chủ đề (chỉ dược liệu), YMYL |
| `projects/duoc-lieu/rules/seo-formatting-markdown.md` | Format Final ↔ JSON (heading / marker phải đúng từng ký tự) |
| `projects/duoc-lieu/rules/seo-formatting-json.md` | Giới hạn độ dài title / seoTitle / excerpt, cú pháp link trong JSON |
| `projects/duoc-lieu/rules/file-naming-standards.md` · `workflow-integrity.md` | Đặt tên id, gate không được bỏ |
| `knowledge/3-seo/strategy/rules-summary.md` | Bản tóm tắt hard constraints (bài không YMYL, không đổi cấu trúc) |

Bài học cũ của project (trước khi chuyển sang workspace): `projects/duoc-lieu/memory/learning-loop.md`, `memory/DECISIONS.md`. `/learn` mới ghi vào `memory/instincts-archive.md`.

## Đo lường
GSC qua SEO Dashboard MCP — property `gsc_property` trong `project.json` (kiểm lại đúng tên property trên dashboard trước lần đo đầu).
