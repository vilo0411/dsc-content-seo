"""A06 student version (Notion doodle) — review page, round 5 (colour only: expert video cards + conflicting advice, new closing line).

  python3 src/build_step1n.py      (after: render_a06n.py bw|color + render_a06n.py mix bw|color)
-> step1n/a06n_<bw|color>[_music].mp4, step1n/frames_<bw|color>.jpg, step1n/review-step1n.html
"""
import io
import json
import shutil
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
import render
from render import launch, open_page

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / 'step1n'
TIMES = [1.3, 2.6, 4.75, 6.4, 10.6, 14.2, 16.2, 20.6, 24.0, 28.6]


def sheet(theme):
    render.QUERY = 'theme=color' if theme == 'color' else ''
    with sync_playwright() as p:
        b = launch(p)
        page = open_page(b, 'a06nv5_vid', 1080, 1920)
        shots = []
        for t in TIMES:
            page.evaluate('window.renderAt', t)
            shots.append(Image.open(io.BytesIO(page.screenshot(type='jpeg', quality=85))).resize((270, 480)))
        b.close()
    s = Image.new('RGB', (270 * 5, 480 * 2), '#fff')
    for i, im in enumerate(shots):
        s.paste(im, ((i % 5) * 270, (i // 5) * 480))
    s.save(OUT / f'frames_{theme}.jpg', quality=85)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for th in ('color',):   # user 03/12 round 5: colour version only
        sheet(th)
        for suf in ('',):   # user 03/12: this format = voice cut only
            v = SRC.parent / f'_preview/a06n_{th}{suf}_review.mp4'
            if v.exists():
                shutil.copy(v, OUT / f'a06n_{th}{suf}.mp4')
    col = lambda th, title: f'''<div class="col"><h2>{title}</h2><video controls src="a06n_{th}.mp4"></video><img src="frames_{th}.jpg"></div>'''
    (OUT / 'review-step1n.html').write_text(f'''<!doctype html><html lang="vi"><meta charset="utf-8"><title>A06 sinh viên · vòng 5</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;margin:32px;color:#272D2B;max-width:1500px}} .row{{display:flex;gap:40px;align-items:flex-start}}
.col{{flex:1}} video{{width:360px;border-radius:14px;border:1px solid #ddd;display:block}} .col img{{width:100%;margin-top:14px;border:1px solid #ddd;border-radius:10px}}
td,th{{border-bottom:1px solid #e3e9e6;padding:6px 10px;text-align:left;vertical-align:top}} table{{border-collapse:collapse;margin:10px 0 24px}}</style>
<h1>G1/A06 · bản sinh viên (Notion doodle) · vòng 5</h1>
<p><b>Vòng 5:</b> hook có 6 thẻ video của “thầy / chuyên gia / KOL / livestream / khóa học” (avatar AI có đạo cụ nghề, nhãn vai trò, tiêu đề, lượt xem) và 3 cặp lời khuyên trái chiều bật ra (Lướt sóng ↔ Nắm giữ dài hạn, PTKT ↔ PTCB, Vào ngay ↔ Chờ đã). Badge “Đã xem” chuyển xuống dưới, dấu “?” không còn đè. Câu chốt mới: “Học có thầy, tập có sân, hỏi có hội!”. Chỉ bản màu có giọng, 29,9 s.</p>
<p><b>Vòng 4:</b> nhân vật vẽ lại bằng AI (Gemini Image) theo từng tư thế, tay vẽ liền trong cùng bức, không còn tay SVG đè lên. Mỗi nhân vật có 1 ảnh chuẩn làm tham chiếu để giữ đồng nhất; bản màu tô từ chính bản đen trắng. Video đổi tư thế theo câu (nhún nhẹ khi đổi), nhún theo nhịp ở đoạn vui.
Giữ từ vòng 3: câu 2 “Mở tài khoản chứng khoán DSC, bạn có ngay một chỗ để học, tập và trao đổi.”, không karaoke, nhạc nền nhỏ, SFX theo hành động. Chỉ xuất bản có giọng.</p>
<table><tr><th>Nhân vật</th><th>Vai</th></tr>
<tr><td>Mai</td><td>Sinh viên chính, có mặt suốt video</td></tr>
<tr><td>Lan (đeo kính)</td><td>Chuyên viên phân tích DSC: đứng giảng ở cảnh Học, gửi tin ở cảnh Trao đổi</td></tr>
<tr><td>Nam</td><td>Bạn của Mai: cùng nhóm chat, cổ vũ ở cảnh "Hết cảnh tự mò"</td></tr>
<tr><td>12 gương mặt</td><td>Người nói trong các thumbnail video ở hook</td></tr></table>
<p><b>Tư thế Mai:</b> lướt điện thoại mắt xoáy → chỉ tay bấm “Mở tài khoản” → giơ 2 tay vui → chống cằm nghe giảng → tay ôm má lo, tay kia ngập ngừng → giơ ngón cái nhẹ nhõm → đọc chat → giơ 2 tay → chỉ lên CTA. Lan: chỉ tay giảng, gõ điện thoại, vẫy tay. Nam: đứng, giơ ngón cái, giơ 2 tay.
<b>Hiệu ứng:</b> thumbnail bay ra từ điện thoại, sao chóng mặt quanh đầu, giọt mồ hôi, bong bóng Học / Tập / Trao đổi bung ra từ điện thoại → quay lại có tick xanh, đường nhịp tim khi "sợ mất tiền", gợn sóng khi chạm nút, nét vẽ tay rung nhẹ (line boil), confetti, nút CTA nảy.</p>
<div class="row">{col('color', 'Bản màu (có giọng)')}</div>
<p>Nhân vật không tên trên hình, không làm mascot. Không mã cổ phiếu, không giá. Claim Forum/Zalo + chuyên viên phân tích vẫn chờ DSC xác nhận. License nhạc Mixkit vẫn mở.</p>
</html>''', encoding='utf-8')
    print(OUT / 'review-step1n.html')
