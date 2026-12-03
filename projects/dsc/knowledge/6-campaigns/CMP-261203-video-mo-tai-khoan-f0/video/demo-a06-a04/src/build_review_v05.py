"""Build review-v05.html: per concept the 4 formats (image, VO video, music-only video, VO + B-roll) + script/beat table.
  python3 src/build_review_v05.py          # A06 + A04 -> review-v05.html
  python3 src/build_review_v05.py f0       # A11 + A05 + A02 (step 4 final) -> review-v05-f0.html"""
import html
import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
C = [('a06', 'G1 · A06 — bộ đồ nghề', 'DSC_DEMO_G1_A06_IMG_V05.png', 'DSC_DEMO_G1_A06'),
     ('a04', 'G2 · A04 — ngại tài khoản đầu tiên', 'DSC_DEMO_G2_A04_IMG_V07.png', 'DSC_DEMO_G2_A04')]
F0 = [('a11', 'G1 · A11 — tập thao tác trước khi dùng tiền thật', 'DSC_DEMO_G1_A11_IMG_V05.png', 'DSC_DEMO_G1_A11'),
      ('a05', 'G2 · A05 — mở xong, có việc để bắt đầu', 'DSC_DEMO_G2_A05_IMG_V05.png', 'DSC_DEMO_G2_A05'),
      ('a02', 'G3 · A02 — phí rõ ràng, và bạn nhận về gì', 'DSC_DEMO_G3_A02_IMG_V05.png', 'DSC_DEMO_G3_A02')]


def section(c, label, img, base):
    folder = f"ads/{base.removeprefix('DSC_DEMO_')}/"  # finals live in ads/<G?_A??>/
    img, base = folder + img, folder + base
    tl = json.loads((ROOT / f'audio/vo_{c}_v05/timeline_mk158.json').read_text(encoding='utf-8'))
    bf = json.loads((ROOT / f'audio/vo_{c}_v05/beatfit_mk158.json').read_text(encoding='utf-8'))
    rows = ''.join(f"<tr><td>{l['start']:.1f}s</td><td>{html.escape(l['text'])}</td><td>{l['dur']:.1f}s · {l['sps']}</td></tr>" for l in tl['lines'])
    fmts = [('Ảnh 4:5', f'<img src="{img}">'),
            ('Video có voice', f'<video controls playsinline preload="metadata" src="{base}_VID_9x16_SOUND_V05.mp4"></video>'),
            ('Video chỉ nhạc', f'<video controls playsinline preload="metadata" src="{base}_VID_9x16_MUSIC_V05.mp4"></video>'),
            ('B-roll + voice', f'<video controls playsinline preload="metadata" src="{base}_VO-BROLL_9x16_V05.mp4"></video>')]
    grid = ''.join(f'<figure>{m}<figcaption>{n}</figcaption></figure>' for n, m in fmts)
    return f'''<section><h2>{label}</h2><p class="sub">{tl['end']:.1f} s · Leda · Happy Times (158) · {bf['lines_on_grid']} câu vào phách · nghỉ {min(bf['gaps_s'])}–{max(bf['gaps_s'])} s</p>
<div class="grid">{grid}</div><table><tr><th>Vào</th><th>Lời đọc (= phụ đề)</th><th>Dài · âm tiết/s</th></tr>{rows}</table></section>'''


IS_F0 = sys.argv[1:] == ['f0']
page = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>DSC demo V05 — 4 format A06 + A04</title>
<style>body{{font-family:-apple-system,Segoe UI,sans-serif;background:#1c211f;color:#eef3f0;margin:0;padding:32px}}
h1{{font-size:24px;margin:0 0 6px}} .sub{{color:#a3b0aa;font-size:14px}} section{{background:#272d2b;border:1px solid #33403b;border-radius:16px;padding:20px;margin-top:24px}}
h2{{font-size:18px;margin:0;color:#8CFFCC}} .grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:14px 0}}
figure{{margin:0}} figure img,figure video{{width:100%;border-radius:12px;background:#000;display:block}} figure video{{aspect-ratio:9/16}}
figcaption{{text-align:center;font-size:13px;color:#a3b0aa;margin-top:6px}}
table{{width:100%;border-collapse:collapse;font-size:13px}} td,th{{text-align:left;padding:6px;border-top:1px solid #33403b;vertical-align:top}} th{{color:#a3b0aa}}
ul{{font-size:14px;line-height:1.6}}</style></head><body>
<h1>Demo V05.3 — 4 format mỗi kịch bản</h1>
<p class="sub">Sửa theo feedback 03/12: bỏ nhãn đọc “Học:/Tập:/Trao đổi:” (nhãn chỉ hiện lớn trên hình); nút Mua đổi tại chỗ thành “Đầu tư mô phỏng ✓” (hết khoảng trống); “dễ hơn” to + phát sáng, nhấn đúng chữ; cảnh CTA A04 căn giữa.</p>
{''.join(section(*x) for x in C)}
<section><h2>Lưu ý</h2><ul>
<li>A06 câu Học / Trao đổi đọc nhanh hơn (4,4–4,7 âm tiết/s) vì câu dài thêm; báo nếu cần chậm lại.</li>
<li>⚠️ Claim cần DSC xác nhận trước khi chạy: Forum/Zalo cập nhật “liên tục” trong phiên; chuyên viên phân tích DSC có tham gia Forum/Zalo.</li>
<li>B-roll: footage Mixkit (assets/broll/credits.json), cảnh đổi theo từng câu.</li></ul></section></body></html>'''
if IS_F0:
    page = f'''{page.split('<h1>')[0].replace('4 format A06 + A04', 'bước 4 xuất cuối A11 + A05 + A02')}<h1>Video F0 — Bước 4: xuất cuối · A11 / A05 / A02</h1>
<p class="sub">Mỗi kịch bản 4 format: ảnh 4:5, video có voice, video chỉ nhạc (không phụ đề), B-roll + voice. Hình và giọng = animatic bước 3 đã duyệt.</p>
{''.join(section(*x) for x in F0)}
<section><h2>Lưu ý</h2><ul>
<li>B-roll A11: tay thật Pexels px_9558186 (Pexels License) ghép màn đặt lệnh minh họa; do dự ở đầu, bấm Mua ở câu “Hiểu lệnh rồi…”.</li>
<li>B-roll A05 / A02: footage Mixkit cùng bộ với A06 / A04, chưa duyệt riêng; đổi cảnh nào thì báo mã cảnh.</li>
<li>Cần pháp chế duyệt: giải thích lệnh LO/ATO/ATC (A11); phí “từ 0,1%” + ví dụ 10 triệu (A02); claim “cập nhật thị trường liên tục”, chuyên viên phân tích tham gia Forum/Zalo.</li>
<li>⚠️ License: nhạc Happy Times, SFX, B-roll Mixkit (free 720p) có thể chỉ dùng cá nhân. Kiểm hoặc thay trước khi chạy quảng cáo trả phí.</li></ul></section></body></html>'''
name = 'review-v05-f0.html' if IS_F0 else 'review-v05.html'
(OUT / name).write_text(page, encoding='utf-8')
print(OUT / name)
