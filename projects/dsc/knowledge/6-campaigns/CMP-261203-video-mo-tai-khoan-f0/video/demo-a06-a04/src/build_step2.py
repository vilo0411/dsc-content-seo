"""Step 2 of the 4-step review (video/README 'Quy trình duyệt creative 4 bước') for A11 / A05 / A02 (WB-V05-3):
one still per scene from the very HTML that will render the video + 4:5 image + voice/music mix + A11 B-roll sample,
on one page: step2/review-step2.html (open via `python3 -m http.server` in demo-a06-a04/ or directly as a file).

  python3 src/build_step2.py [stills] [audio] [page]     # default: all three
Needs: voice_v05.py <c> + beat_fit.py <c> 158 --ver v05 done; broll_a11.py sample for the B-roll clip.
"""
import html
import io
import json
import shutil
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from render import launch, open_page

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / 'step2'
WB = json.loads((ROOT.parents[1] / 'storyboard/wb_v05_a11_a05_a02.json').read_text(encoding='utf-8'))
BGS = ['bg-em-candles-r', 'bg-em-lighttrail-r', 'bg-em-mountain-t', 'bg-em-bokeh-c', 'bg-em-podium-t', 'st-hanoi-dusk', 'ribbon']
DEF_BG = {'a11': 'st-hanoi-dusk', 'a05': 'bg-em-mountain-t', 'a02': 'bg-em-lighttrail-r'}
CONCEPTS = [('a11', 'G1 · A11 — Tập thao tác trước khi dùng tiền thật'), ('a05', 'G2 · A05 — Mở xong, có việc để bắt đầu'),
            ('a02', 'G3 · A02 — Phí rõ ràng, và bạn nhận về gì')]


def tl(c):
    return json.loads((ROOT / f'audio/vo_{c}_v05/timeline_mk158.json').read_text(encoding='utf-8'))


def stills():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = launch(p)
        for c, _ in CONCEPTS:
            page = open_page(b, f'{c}v5_vid', 1080, 1920)
            lines = tl(c)['lines']
            for i, l in enumerate(lines):
                t = l['start'] + l['dur'] * (.95 if i == 0 else .8)   # scene state once its animation has landed
                page.evaluate('window.renderAt', t)
                Image.open(io.BytesIO(page.screenshot(type='png'))).convert('RGB').resize((540, 960)).save(OUT / f'{c}_C{i + 1}.jpg', quality=86)
            pg = b.new_page(viewport={'width': 1080, 'height': 1350})
            pg.goto((ROOT / 'v5_img.html').as_uri() + f'?c={c}')
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
            pg.screenshot(path=str(OUT / f'{c}_img_4x5.png'))
            for bg in BGS:   # background options: hook frame + end card per library background
                for tag, tt in (('hook', lines[0]['start'] + lines[0]['dur'] * .95), ('end', tl(c)['end'] - .1)):
                    page.goto((ROOT / f'{c}v5_vid.html').as_uri() + f'?bg={bg}'); page.evaluate('document.fonts.ready'); page.wait_for_timeout(150)
                    page.evaluate('window.renderAt', tt)
                    Image.open(io.BytesIO(page.screenshot(type='png'))).convert('RGB').resize((270, 480)).save(OUT / f'{c}_bg_{bg}_{tag}.jpg', quality=82)
            print(c, 'stills ok', flush=True)
        b.close()


def audio():
    import finish_v05  # noqa: F401  (patches finish_v04 to the V05 timeline + SFX)
    import finish_v04 as v4
    OUT.mkdir(exist_ok=True)
    for c, _ in CONCEPTS:
        v4.mix(c, '158', None, OUT / f'{c}_voice_music.m4a')
    src = ROOT.parent / '_preview/a11_broll_sample.mp4'
    if src.exists():
        shutil.copy(src, OUT / 'a11_broll_sample.mp4')


def page():
    secs = []
    for (c, label), wb in zip(CONCEPTS, WB['concepts']):
        t = tl(c)
        cards = ''
        for i, (l, sc) in enumerate(zip(t['lines'], wb['scenes'])):
            cards += f'''<figure><img src="{c}_C{i + 1}.jpg"><figcaption><b>{wb['id']}-C{i + 1}</b> · {l['start']:.1f}s<br>{html.escape(l['text'])}
              <span class="m">{html.escape(sc['motion'])}</span></figcaption></figure>'''
        extra = ''
        if c == 'a11':
            extra = '''<div class="row2"><div><h3>Clip mẫu B-roll tay thật (Pexels px_9558186)</h3><video controls playsinline src="a11_broll_sample.mp4"></video>
              <p class="sub">Vòng 5 (03/12): cuộn theo quỹ đạo đầu ngón cả 2 chiều (vuốt lên/xuống), ngón đặt trên màn thì nội dung đi 1:1 theo ngón, nhấc ngón thì trôi tiếp có quán tính rồi dừng, chạm mép danh sách thì nảy lại như app thật. Khung màn làm mượt thêm (rung TB ~0,2–0,3 px), giữ cạnh cũ khi ngón che. Giao diện thu vào vùng an toàn nên “Đặt lệnh” không bị lẹm. Đoạn 1: 25,6–28,2 s (kéo xuống chậm rồi vuốt lên nhanh). Đoạn 2: 13,1–14,6 s (vuốt lên, bấm nút ở 13,78 s).</p></div></div>'''
        secs.append(f'''<section><h2>{label}</h2>
          <p class="sub">{t['end']:.1f} s · Leda · Happy Times (158) · {len(t['lines'])} câu vào phách</p>
          <div class="top"><figure class="img"><img src="{c}_img_4x5.png"><figcaption>Ảnh 4:5</figcaption></figure>
          <div><h3>Giọng + nhạc + SFX (chưa có hình)</h3><audio controls src="{c}_voice_music.m4a"></audio>
          <table>{''.join(f"<tr><td>{l['start']:.1f}s</td><td>{html.escape(l['text'])}</td><td>{l['dur']:.1f}s · {l['sps']} âm tiết/s</td></tr>" for l in t['lines'])}</table></div></div>
          <h3>Board khung tĩnh / cảnh (render từ chính HTML sẽ xuất video)</h3><div class="grid">{cards}</div>{extra}
          <h3>Chọn nền (thư viện brand đã duyệt) · đang dùng: <b>{DEF_BG[c]}</b></h3><div class="bgs">{''.join(f'<figure class="{'on' if bg == DEF_BG[c] else ''}"><div class="two"><img src="{c}_bg_{bg}_hook.jpg"><img src="{c}_bg_{bg}_end.jpg"></div><figcaption>{bg}</figcaption></figure>' for bg in BGS)}</div></section>''')
    doc = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>DSC F0 — Bước 2: khung hình + giọng (A11 · A05 · A02)</title>
<style>body{{font-family:-apple-system,Segoe UI,sans-serif;background:#1c211f;color:#eef3f0;margin:0;padding:32px}}
h1{{font-size:24px;margin:0 0 6px}} h2{{font-size:19px;margin:0;color:#8CFFCC}} h3{{font-size:15px;margin:18px 0 8px;color:#C8D3CE}}
.sub{{color:#a3b0aa;font-size:14px}} section{{background:#272d2b;border:1px solid #33403b;border-radius:16px;padding:20px;margin-top:24px}}
.top{{display:grid;grid-template-columns:320px 1fr;gap:24px;align-items:start;margin-top:12px}} .img img{{width:100%;border-radius:10px}}
.grid{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}} figure{{margin:0}} figure img{{width:100%;border-radius:10px;display:block}}
figcaption{{font-size:12.5px;color:#C8D3CE;margin-top:6px;line-height:1.45}} figcaption .m{{display:block;color:#7f8c86;margin-top:4px}}
audio{{width:100%}} table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}} td{{padding:6px;border-top:1px solid #33403b;vertical-align:top}}
.bgs{{display:grid;grid-template-columns:repeat(7,1fr);gap:10px}} .two{{display:grid;grid-template-columns:1fr 1fr;gap:3px}} .bgs figure{{padding:4px;border-radius:10px}} .bgs figure.on{{outline:2px solid #2AD03D}}
.row2{{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:10px}} video{{width:100%;max-width:340px;border-radius:12px;background:#000}}
ul{{font-size:14px;line-height:1.7}}</style></head><body>
<h1>Video F0 — Bước 2 (vòng 3): khung hình + giọng · A11 / A05 / A02</h1>
<p class="sub">Vòng 3 theo góp ý 03/12: (1) giọng đọc <b>1 lượt cho cả video</b> rồi cắt theo khoảng lặng (hết cảm giác 2 người), dấu phẩy trong “Lờ-ô, A-tê-ô, A-tê-xê” và “học, tập và trao đổi” có nghỉ; mỗi câu đã được máy nghe lại, khớp chữ; (2) end card chỉ còn 1 tiêu đề + 3 icon + CTA; (3) headline ngắn, bỏ mũi tên; (4) B-roll làm lại theo cách editor ghép màn xanh; (5) nền G1 st-hanoi-dusk, G3 bg-em-lighttrail-r; (6) A05 bỏ “tuần đầu học một buổi”, nói đúng: mở tài khoản DSC có sẵn nơi học – thực hành – trao đổi; (7) A02 bỏ “rõ từng dòng”.</p>
{''.join(secs)}
<section><h2>Cần chốt / lưu ý</h2><ul>
<li>A11: dòng giải thích lệnh (LO = lệnh giới hạn, ATO/ATC = khớp tại giá mở/đóng cửa) cần pháp chế duyệt trước khi chạy.</li>
<li>A02: phí “từ 0,1% = từ 10.000đ” kèm dòng điều kiện và link biểu phí, không nhắc phí duy trì (biểu phí có phí lưu ký). Ví dụ 10 triệu và cách nói “bạn nhận về” cần pháp chế duyệt.</li>
<li>“Mở tài khoản miễn phí” dùng theo xác nhận của anh/chị (03/12) + trang chủ DSC. Nền thư viện: 5 nền AI-gen (codex) + 1 ảnh Unsplash, đều trạng thái active trong thư viện brand.</li>
<li>⚠️ License: nhạc Happy Times, SFX và B-roll Mixkit (bản free 720p) có thể chỉ dùng cá nhân. Phải kiểm hoặc thay trước khi chạy quảng cáo trả phí. Clip A11 tay thật là Pexels (Pexels License).</li></ul></section></body></html>'''
    (OUT / 'review-step2.html').write_text(doc, encoding='utf-8')
    print(OUT / 'review-step2.html')


if __name__ == '__main__':
    steps = sys.argv[1:] or ['stills', 'audio', 'page']
    for s in steps:
        globals()[s]()
