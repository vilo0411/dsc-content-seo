"""Step 3 of the 4-step review (video/README 'Quy trình duyệt creative 4 bước') for A11 / A05 / A02: animatic = the
voiced video (render_v05.py <c> + finish_v05.py preview <c>) to check scene timing, one page with a cut table per concept.

  python3 src/build_step3.py      # copies _preview/<c>_v05_review.mp4 -> step3/, writes step3/review-step3.html
"""
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / 'step3'
WB = json.loads((ROOT.parents[1] / 'storyboard/wb_v05_a11_a05_a02.json').read_text(encoding='utf-8'))
CONCEPTS = [('a11', 'G1 · A11 — Tập thao tác trước khi dùng tiền thật'), ('a05', 'G2 · A05 — Mở xong, có việc để bắt đầu'),
            ('a02', 'G3 · A02 — Phí rõ ràng, và bạn nhận về gì')]


def section(c, label, wb):
    tl = json.loads((ROOT / f'audio/vo_{c}_v05/timeline_mk158.json').read_text(encoding='utf-8'))
    shutil.copy(ROOT.parent / f'_preview/{c}_v05_review.mp4', OUT / f'{c}_animatic.mp4')
    rows = ''.join(f"<tr><td><b>{wb['id']}-C{i + 1}</b></td><td>{l['start']:.1f}s</td><td>{html.escape(l['text'])}</td>"
                   f"<td>{l['dur']:.1f}s</td></tr>" for i, l in enumerate(tl['lines']))
    return f'''<section><h2>{label}</h2><p class="sub">{tl['end']:.1f} s · Leda · Happy Times (158) · {len(tl['lines'])} cảnh</p>
<div class="row"><video controls playsinline preload="metadata" src="{c}_animatic.mp4"></video>
<table><tr><th>Mã</th><th>Vào</th><th>Lời đọc (= phụ đề)</th><th>Dài</th></tr>{rows}</table></div></section>'''


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    secs = ''.join(section(c, label, wb) for (c, label), wb in zip(CONCEPTS, WB['concepts']))
    doc = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>DSC F0 — Bước 3: animatic (A11 · A05 · A02)</title>
<style>body{{font-family:-apple-system,Segoe UI,sans-serif;background:#1c211f;color:#eef3f0;margin:0;padding:32px}}
h1{{font-size:24px;margin:0 0 6px}} h2{{font-size:19px;margin:0;color:#8CFFCC}} .sub{{color:#a3b0aa;font-size:14px}}
section{{background:#272d2b;border:1px solid #33403b;border-radius:16px;padding:20px;margin-top:24px}}
.row{{display:grid;grid-template-columns:340px 1fr;gap:24px;align-items:start;margin-top:12px}}
video{{width:100%;aspect-ratio:9/16;border-radius:12px;background:#000}}
table{{width:100%;border-collapse:collapse;font-size:13.5px}} td,th{{text-align:left;padding:7px;border-top:1px solid #33403b;vertical-align:top}} th{{color:#a3b0aa}}
ul{{font-size:14px;line-height:1.7}}</style></head><body>
<h1>Video F0 — Bước 3: animatic · A11 / A05 / A02</h1>
<p class="sub">Video có giọng + nhạc + SFX + phụ đề, ghép từ khung hình và giọng đã duyệt ở bước 2. Xem để kiểm <b>nhịp chuyển cảnh</b>; góp ý ghi theo mã cảnh (vd A11-C3).
Sau khi duyệt → bước 4 xuất cuối: ảnh 4:5, video voice, video chỉ nhạc (không phụ đề), B-roll + voice (A11 dùng tay thật Pexels).</p>
{secs}
<section><h2>Lưu ý trước khi chạy thật</h2><ul>
<li>A11: dòng giải thích lệnh LO/ATO/ATC cần pháp chế duyệt. A02: phí “từ 0,1%” kèm điều kiện + link biểu phí, ví dụ 10 triệu cần pháp chế duyệt.</li>
<li>⚠️ License: nhạc Happy Times, SFX và B-roll Mixkit (free 720p) có thể chỉ dùng cá nhân. Phải kiểm hoặc thay trước khi chạy quảng cáo trả phí.</li></ul></section></body></html>'''
    (OUT / 'review-step3.html').write_text(doc, encoding='utf-8')
    print(OUT / 'review-step3.html')
