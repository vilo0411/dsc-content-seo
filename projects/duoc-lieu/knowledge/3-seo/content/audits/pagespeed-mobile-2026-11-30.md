# PageSpeed — duoc-lieu · 2026-11-30
Strategy: mobile · Lighthouse local (lab, không có CrUX) · 3 lượt/URL, lấy trung vị · script `scripts/pagespeed.py`

## https://duoclieu.nguyenvietloc.com/
**Điểm 71** (các lượt: 70, 71, 74)
- Lab: LCP 10,4 s ❌ · TBT 91 ms · CLS 0 · FCP 1,1 s · SI 4,5 s ❌
- Việc nên sửa (tiết kiệm ước tính):
  - Reduce unused JavaScript (1470 ms · 304 KB · Est savings of 304 KiB) — https://www.googletagmanager.com/gtm.js?id=GTM-PNKJQHNP, https://www.googletagmanager.com/gtag/js?id=G-83WW3N1HYH&cx=c&gtm=4e68j0h1, https://www.googletagmanager.com/gtm.js?id=GTM-PNKJQHNP
  - Properly size images (630 ms · 1262 KB · Est savings of 1,262 KiB) — https://images.unsplash.com/photo-1599940824399-b87987ceb72a?q=80&w=1200&auto=format&fit=crop, https://duoclieu.nguyenvietloc.com/images/cay/ba-kich.webp, https://images.unsplash.com/photo-1523348837708-15d4a09cfac2?q=80&w=1600&auto=format&fit=crop
  - Largest Contentful Paint element (10,420 ms)
  - Eliminate render-blocking resources (Est savings of 0 ms) — https://duoclieu.nguyenvietloc.com/assets/index-H99UVTz8.css

## https://duoclieu.nguyenvietloc.com/kien-thuc
**Điểm 78** (các lượt: 78, 78, 81)
- Lab: LCP 5,0 s ❌ · TBT 50 ms · CLS 0 · FCP 1,7 s · SI 2,3 s
- Việc nên sửa (tiết kiệm ước tính):
  - Eliminate render-blocking resources (334 ms · Est savings of 330 ms) — https://duoclieu.nguyenvietloc.com/assets/index-H99UVTz8.css
  - Initial server response time was short (216 ms · Root document took 320 ms) — https://duoclieu.nguyenvietloc.com/kien-thuc
  - Reduce unused JavaScript (200 ms · 429 KB · Est savings of 429 KiB) — https://www.googletagmanager.com/gtag/js?id=G-83WW3N1HYH&cx=c&gtm=4e6bh1, https://www.googletagmanager.com/gtm.js?id=GTM-PNKJQHNP, https://www.googletagmanager.com/gtag/js?id=G-83WW3N1HYH&cx=c&gtm=4e68j0h1
  - Largest Contentful Paint element (5,620 ms)

## https://duoclieu.nguyenvietloc.com/kien-thuc/ky-thuat-trong-atiso
**Điểm 78** (các lượt: 78, 75, 78)
- Lab: LCP 5,9 s ❌ · TBT 50 ms · CLS 0 · FCP 1,5 s · SI 2,7 s
- Việc nên sửa (tiết kiệm ước tính):
  - Properly size images (410 ms · 84 KB · Est savings of 84 KiB) — https://duoclieu.nguyenvietloc.com/images/cay/atiso.webp
  - Reduce unused JavaScript (230 ms · 425 KB · Est savings of 425 KiB) — https://www.googletagmanager.com/gtag/js?id=G-83WW3N1HYH&cx=c&gtm=4e6bh1, https://www.googletagmanager.com/gtm.js?id=GTM-PNKJQHNP, https://www.googletagmanager.com/gtag/js?id=G-83WW3N1HYH&cx=c&gtm=4e68j0h1
  - Eliminate render-blocking resources (182 ms · Est savings of 180 ms) — https://duoclieu.nguyenvietloc.com/assets/index-H99UVTz8.css
  - Largest Contentful Paint element (5,930 ms)

## https://duoclieu.nguyenvietloc.com/kien-thuc/ky-thuat-trong-ba-kich
**Điểm 75** (các lượt: 78, 75, 74)
- Lab: LCP 6,9 s ❌ · TBT 126 ms · CLS 0 · FCP 1,3 s · SI 1,7 s
- Việc nên sửa (tiết kiệm ước tính):
  - Properly size images (1340 ms · 242 KB · Est savings of 242 KiB) — https://duoclieu.nguyenvietloc.com/images/cay/ba-kich.webp
  - Reduce unused JavaScript (380 ms · 301 KB · Est savings of 301 KiB) — https://www.googletagmanager.com/gtm.js?id=GTM-PNKJQHNP, https://www.googletagmanager.com/gtag/js?id=G-83WW3N1HYH&cx=c&gtm=4e68j0h1, https://www.googletagmanager.com/gtm.js?id=GTM-PNKJQHNP
  - Eliminate render-blocking resources (160 ms · Est savings of 160 ms) — https://duoclieu.nguyenvietloc.com/assets/index-H99UVTz8.css
  - Largest Contentful Paint element (6,940 ms)
