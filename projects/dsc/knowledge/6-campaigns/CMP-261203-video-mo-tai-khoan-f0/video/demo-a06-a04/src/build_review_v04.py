"""Build review-v04.html from V04 data: voice auditions, beat-fit previews per chosen track, script changes.

  python3 src/build_review_v04.py 158 1000 1048
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
NAMES = {'158': 'Happy Times', '1000': 'I Can Hear Your Heartbeat', '1048': 'Turn This Up a Little Louder!'}
STYLE_VI = {'natural': 'tự nhiên', 'punchy': 'dứt khoát'}


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


MODES = [('', None, 'Một bài liền'), ('_drop', 'pad', 'Nền nhẹ → nhạc vào')]


def players(tracks):
    cards, reports = [], []
    for t in tracks:
        for drop, hook, mode_vi in MODES:
            for c, label in (('a06', 'A06'), ('a04', 'A04')):
                rep = read(ROOT / f'audio/vo_{c}_v04/beatfit_mk{t}{drop}.json')
                tl = read(ROOT / f'audio/vo_{c}_v04/timeline_mk{t}{drop}.json')
                key = f"{c}_{t}{drop}{'_' + hook if hook else ''}"
                data = {'beats': rep['beats_in_video'], 'downs': rep['downbeats_in_video'], 'end': tl['end'], 'drop': rep.get('enter_t') or 0,
                        'lines': [[l['start'], l['start'] + l['dur']] for l in tl['lines']]}
                html_file = ('a06v4_vid' if c == 'a06' else 'a04v4_vid') + f'_mk{t}{drop}.html'
                cards.append(f'''<article data-track="{t}"><h3>{label} · {mode_vi}</h3><p class="sub">{html.escape(NAMES.get(t, t))} · {tl['end']:.1f} s</p>
  <div class="stage"><iframe loading="lazy" data-src="src/{html_file}?cap=1"></iframe><div class="pulse" id="p-{key}"></div></div>
  <canvas class="strip" id="c-{key}" width="720" height="44"></canvas>
  <div class="ctl"><button data-k="{key}">▶</button><input type="range" id="r-{key}" min="0" max="1" step="0.001" value="0"><span id="t-{key}">0.0s</span></div>
  <audio id="a-{key}" preload="none" src="_preview/{c}_v04_mk{t}{drop}{'_' + hook if hook else ''}_mix.m4a"></audio>
  <script>BEAT["{key}"]={json.dumps(data)};</script></article>''')
                gaps = rep['gaps_s']
                if True:
                    reports.append(f"<tr><td>{html.escape(NAMES.get(t, t))}</td><td>{c.upper()}</td><td>{mode_vi}</td><td>{rep['lines_on_grid']}</td>"
                                   f"<td>{min(gaps):.2f}–{max(gaps):.2f} s</td>"
                                   f"<td>{'✅' if rep['cta_on_downbeat'] else '—'}</td><td>{'✅' if rep['cta_on_section_rise'] else '—'}</td>"
                                   f"<td>{rep['added_wait_s']:.2f} s</td><td>{rep['end_s']:.1f} s</td></tr>")
    return cards, reports


def ref_table():
    from analyze_ref_ads import levels
    rows = []
    for f in sorted((OUT / 'assets/ref_analysis').glob('*.json')):
        d = read(f); m = d['measured']; mu = d.get('music') or {}
        p = m['pauses_s']; p = [x for x in p if x >= .05]
        rows.append(f"<tr><td>{f.stem}</td><td>{'có' if d.get('has_voiceover') else 'không'}</td><td>{m['syllables_per_s_while_talking'] or '—'}</td>"
                    f"<td>{(f'{min(p):.1f}–{max(p):.1f} s') if p else '—'}</td><td>{html.escape(mu.get('genre', ''))}, ~{mu.get('approx_bpm', '')} BPM</td>"
                    f"<td>{'đổi ' + str(len(mu.get('changes') or [])) + ' lần' if mu.get('changes') else 'đều, không đổi'}</td><td>{len(d.get('sfx') or [])}</td></tr>")
    tl = read(ROOT / 'audio/vo_a06_v04/timeline_mk1048.json')
    sp = [{'start': l['start'], 'end': l['start'] + l['dur'], 'text': l['spoken']} for l in tl['lines']]
    me = levels(OUT / '_preview/a06_v04_mk1048_mix.m4a', sp)
    gaps = [g for g in me['pauses_s']]
    rows.append(f"<tr><td><b>DSC A06 bản này</b></td><td>có</td><td><b>{me['syllables_per_s_while_talking']}</b></td><td><b>{min(gaps):.1f}–{max(gaps):.1f} s</b></td>"
                f"<td>Turn This Up, 120 BPM</td><td>đều / 1 lần</td><td>{len(read(ROOT / 'audio/vo_a06_v04/timeline_mk1048.json')['lines']) + 1}</td></tr>")
    return ('<table><tr><th>Video</th><th>Lời đọc</th><th>Âm tiết/giây khi nói</th><th>Nghỉ giữa các ý</th><th>Nhạc</th><th>Nhạc thay đổi</th><th>Số hiệu ứng âm thanh</th></tr>'
            + ''.join(rows) + '</table><p><small>Bản trước của mình: 5,0–5,3 âm tiết/giây, nghỉ 0,07–0,5 s, 14–16 hiệu ứng âm thanh.</small></p>')


def auditions():
    p = OUT / 'voice_samples/v04_auditions.json'
    if not p.exists():
        return '<p>Chưa có mẫu.</p>'
    d = read(p)
    rows = ''.join(f"<tr><td><b>V{i + 1}</b> · {t['voice']}</td><td>{STYLE_VI[t['style']]}</td><td>{t['sps']} âm tiết/s</td>"
                   f"<td>{html.escape(str(t['qa'].get('brand_pronunciation', '')))}</td><td><audio controls preload=\"none\" src=\"{t['file']}\"></audio></td></tr>"
                   for i, t in enumerate(d['takes']))
    return (f'<p>Đoạn đọc: “{html.escape(d["text"])}”</p><table><tr><th>Giọng</th><th>Cách đọc</th><th>Nhịp</th>'
            f'<th>DSC nghe ra (model kiểm)</th><th>Nghe</th></tr>{rows}</table>')


def main(tracks):
    cards, reports = players(tracks)
    page = f'''<!doctype html>
<html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DSC — Duyệt V04: giọng, khớp beat, kịch bản</title>
<style>body{{margin:32px;background:#272D2B;color:#fff;font:16px system-ui;line-height:1.6;max-width:1250px}}h1,h2,h3,a{{color:#8CFFCC}}h3{{margin:.2em 0 0}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #3a5a48;padding:7px;text-align:left}}audio{{width:260px}}small,.sub{{color:#9fc;margin:0}}
.box{{background:#1D4130;border-radius:16px;padding:16px 20px;margin:12px 0}}.warn{{background:#4a3b12;border-left:4px solid #FFD36B;padding:10px 14px;border-radius:8px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(380px,1fr));gap:22px}}article{{background:#1D4130;border-radius:18px;padding:16px}}
.stage{{width:360px;height:640px;overflow:hidden;border-radius:12px;background:#000;position:relative;margin:8px auto}}
.stage iframe{{width:1080px;height:1920px;border:0;transform:scale(.3333);transform-origin:0 0;pointer-events:none}}
.pulse{{position:absolute;right:10px;bottom:10px;width:18px;height:18px;border-radius:50%;background:#2AD03D;opacity:0}}
.strip{{width:100%;height:44px;display:block;background:#15291f;border-radius:6px}}.ctl{{display:flex;gap:10px;align-items:center;margin-top:8px}}
button{{background:linear-gradient(90deg,#61CC6C,#14A46E);color:#fff;border:0;border-radius:99px;padding:8px 18px;font-weight:700;cursor:pointer}}input[type=range]{{flex:1}}
.tabs button{{background:#2d4d3c;margin-right:6px}}.tabs button.on{{background:linear-gradient(90deg,#61CC6C,#14A46E)}}del{{color:#f99}}ins{{color:#8CFFCC;text-decoration:none;font-weight:700}}</style>
<h1>DSC · V04 — chỉnh theo 6 quảng cáo tham khảo</h1>
<p>Đã chốt giọng <b>Leda</b>. Bản này sửa 2 lỗi: <b>câu và các ý trong list dính vào nhau</b>, và <b>đoạn nén → drop lệch, loạn, nhạc lớn</b>. Cần chốt: bài nhạc và kiểu nhạc (mục 2).</p>

<h2>1 · So với quảng cáo tham khảo</h2>
<div class="box"><p>Đo 6 video bạn gửi: Gemini nghe và chia lời đọc theo từng chỗ nghỉ; độ lớn đo bằng FFmpeg. Mốc thời gian chỉ gần đúng.</p>
{ref_table()}
<p><b>Rút ra:</b></p>
<ul><li><b>Nhịp:</b> các mẫu đọc 3,3–3,6 âm tiết/giây khi đang nói. Bản trước của mình 5,0–5,3, nên dính chữ. Bản này hạ còn khoảng 4.</li>
<li><b>List:</b> mỗi ý cách nhau 0,4–0,7 s, kèm một tiếng whoosh hoặc ding đúng lúc thẻ hiện (LPS, KIS, Vietcap). Bản này: nghỉ 0,42 s sau “Một / Hai / Ba”, 0,38–0,5 s cuối câu; giữa các câu ít nhất 0,45 s.</li>
<li><b>Nhạc:</b> 5/6 video dùng <b>một vòng nhạc đều</b> (electronic pop 120–128 BPM, giọng trưởng), không drop, không nén. Chỉ Vietcap chuyển từ nền drone nhẹ sang nhạc upbeat. Chỗ chuyển rơi <b>vào khoảng nghỉ</b>, có một tiếng whoosh, và giọng vào sau khoảng 0,3 s.</li>
<li><b>Hiệu ứng âm thanh:</b> mỗi cảnh một tiếng. Bản trước của mình có 14–16 tiếng cộng riser và impact, nên nghe loạn. Bản này chỉ còn 7–8.</li></ul></div>

<h2>2 · Hai kiểu nhạc, làm theo mẫu</h2>
<ul><li><b>Một bài liền:</b> kiểu LPS, DNSE, KIS. Nhạc đều từ đầu đến cuối; các câu rơi vào lưới nửa phách.</li>
<li><b>Nền nhẹ → nhạc vào:</b> kiểu Vietcap. Dưới câu vấn đề chỉ có nền drone trầm, nhẹ. Nhạc vào ở phách mạnh, trong khoảng nghỉ sau câu 1, kèm một whoosh; giọng câu 2 vào sau nửa phách. Không còn nén, riser hay impact.</li></ul>
<table><tr><th>Bài</th><th>Video</th><th>Kiểu</th><th>Câu vào lưới phách</th><th>Nghỉ giữa câu</th><th>CTA trúng phách mạnh</th><th>CTA trúng chỗ nhạc lên</th><th>Chờ thêm</th><th>Độ dài</th></tr>{''.join(reports)}</table>
<div class="tabs" style="margin:14px 0">{''.join(f'<button data-tab="{t}">{html.escape(NAMES.get(t, t))}</button>' for t in tracks)}</div>
<div class="grid">{''.join(cards)}</div>

<h2>3 · Kịch bản (đã đổi)</h2>
<div class="box"><p><b>A06:</b> <del>Bắt đầu cùng DSC, có đủ ba thứ này.</del> → <ins>Bắt đầu đầu tư chứng khoán cùng DSC, có đủ ba thứ này.</ins><br>
<b>A04:</b> <del>Bắt đầu dễ hơn cùng DSC!</del> → <ins>Bắt đầu đầu tư chứng khoán dễ hơn cùng DSC!</ins></p>
<small>Chữ trên hình và phụ đề đã đổi theo, xem trong các video ở mục 2.</small></div>
<p><small>Nguồn tham khảo: TikTok Creative best practices (ads.tiktok.com/help/article/creative-best-practices); Audio Network, “How to choose music for vertical video”; Benly, “Sound design for video ads”; Soundverse, “AI music for short-form ads”. Tiếng đồng hồ, nhịp tim: Mixkit Sound Effects Free License.</small></p>
<p><small>Nhạc: Mixkit, giấy phép Mixkit Stock Music Free License (<code>assets/music/credits.json</code>). Trước khi chạy quảng cáo trả phí cần pháp chế đối chiếu. DEMO Ý TƯỞNG · CHƯA DUYỆT CHẠY.</small></p>
<script>
const BEAT = window.BEAT;
</script>
<script>
function draw(key, t) {{
  const d = BEAT[key], cv = document.getElementById('c-' + key), g = cv.getContext('2d'), W = cv.width, H = cv.height, x = s => s / d.end * W;
  g.clearRect(0, 0, W, H);
  if (d.drop) {{ g.fillStyle = 'rgba(255,90,90,.18)'; g.fillRect(0, 0, x(d.drop), H); }}
  g.fillStyle = 'rgba(42,208,61,.45)'; d.lines.forEach(([a, b]) => g.fillRect(x(a), 14, x(b) - x(a), 16));
  g.fillStyle = 'rgba(255,255,255,.35)'; d.beats.filter(b => b >= d.drop - .01).forEach(b => g.fillRect(x(b), 6, 1, H - 12));
  g.fillStyle = '#FFD36B'; d.downs.filter(b => b >= d.drop - .01).forEach(b => g.fillRect(x(b) - 1, 0, 3, H));
  g.fillStyle = '#8CFFCC'; d.lines.forEach(([a]) => g.fillRect(x(a) - 1, 10, 2, 24));
  g.fillStyle = '#fff'; g.fillRect(x(t) - 1, 0, 2, H);
  const past = d.beats.filter(b => b <= t && b >= d.drop - .01), near = past.length ? t - past[past.length - 1] : 9;
  const isDown = d.downs.some(b => b >= d.drop - .01 && t >= b && t - b < .12);
  const p = document.getElementById('p-' + key); p.style.opacity = near < .12 ? 1 - near / .12 : 0; p.style.transform = isDown ? 'scale(1.6)' : 'scale(1)';
}}
const audios = {{}};
Object.keys(BEAT).forEach(key => {{
  const a = document.getElementById('a-' + key), r = document.getElementById('r-' + key), lab = document.getElementById('t-' + key);
  const art = a.closest('article'), f = art.querySelector('iframe'), btn = art.querySelector('button[data-k]');
  const render = () => {{ try {{ f.contentWindow.renderAt(a.currentTime); }} catch (e) {{}} draw(key, a.currentTime); r.value = a.currentTime / BEAT[key].end; lab.textContent = a.currentTime.toFixed(1) + 's'; }};
  const loop = () => {{ render(); if (!a.paused) requestAnimationFrame(loop); }};
  btn.onclick = () => {{ Object.values(audios).forEach(o => o !== a && o.pause()); a.paused ? a.play() : a.pause(); }};
  a.onplay = () => {{ btn.textContent = '❚❚'; loop(); }}; a.onpause = a.onended = () => {{ btn.textContent = '▶'; render(); }};
  r.oninput = () => {{ a.currentTime = r.value * BEAT[key].end; render(); }};
  f.onload = render; audios[key] = a; draw(key, 0);
}});
function tab(t) {{
  document.querySelectorAll('.tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === t));
  document.querySelectorAll('article[data-track]').forEach(a => {{
    const on = a.dataset.track === t; a.style.display = on ? '' : 'none';
    const f = a.querySelector('iframe'); if (on && !f.src) f.src = f.dataset.src;
  }});
  Object.values(audios).forEach(o => o.pause());
}}
document.querySelectorAll('.tabs button').forEach(b => b.onclick = () => tab(b.dataset.tab));
tab('{tracks[0]}');
</script></html>'''
    page = page.replace('<h2>1 · So với', '<script>window.BEAT={};</script><h2>1 · So với', 1)
    (OUT / 'review-v04.html').write_text(page, encoding='utf-8')
    print(OUT / 'review-v04.html')


if __name__ == '__main__':
    main(sys.argv[1:] or ['158', '1000', '1048'])
