"""Prepare isolated V03 visual and audio review assets without changing V02."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
(ROOT.parent / '_preview').mkdir(exist_ok=True)

for src, dst in [('a06s_vid', 'a06v3_vid'), ('a04s_vid', 'a04v3_vid'), ('a06x2_vid', 'a06x3_vid')]:
    html = (ROOT / f'{src}.html').read_text(encoding='utf-8')
    # Keep spoken counters in the timeline; hide them in captions only.
    html = html.replace('captionsInit();', '''VO.lines.forEach(line => {
  line.captionText = line.text.replace(/^(Một|Hai|Ba)\\s*:\\s*/i, '');
});
captionsInit();''')
    html = html.replace('src="dsc-dark.js"', 'src="dsc-dark-v03.js"')
    html = html.replace('<div class="num">${c.n}</div>', '')
    for num in ('01', '02', '03'):
        html = html.replace(f'<div class="num">{num}</div>', '')
    if src == 'a06s_vid':
        html = html.replace('Bắt đầu<br>cùng DSC,<br>có đủ', 'BẮT ĐẦU CÙNG DSC')
        html = html.replace('style="position:relative;font-size:72px;width:600px"', 'style="position:relative;font-size:38px;letter-spacing:.08em;width:960px;text-align:center"')
        html = html.replace('font-size:72px">thứ này.', 'font-size:66px;width:960px;text-align:center">THỨ NGƯỜI MỚI CẦN')
        html = html.replace("x: 600, y: 260", "x: 60, y: 430")
        html = html.replace("y: HY + 300", "y: 1100").replace("y: HY + 260", "y: 1060").replace("y: HY + 220", "y: 1020")
        html = html.replace('</style>', '''
  .three { width:960px;text-align:center;font-size:640px;line-height:.95;
    color:#2AD03D;background:none;filter:drop-shadow(0 12px 0 #1D4130); }
  .big .t { margin-top:12px; }
  .big .ic {top:-210px;width:240px;}
</style>''')
        html = html.replace("o: 1 - .4 * P(t, t3 - .2, t3 + .3)", "o: 1 - .92 * P(t, t2 - .2, t2 + .2)")
    if src == 'a04s_vid':
        html = html.replace('DSC gỡ<br><span class="ac">cả 3!</span>', '<span class="solve-intro">Bắt đầu</span><span class="solve-main">dễ hơn</span><span class="solve-brand">cùng DSC</span>')
        html = html.replace('</style>', '''
  #h2 {width:960px;padding:0;text-align:center;color:#FFFFFF;}
  .solve-intro{display:block;font-size:74px;line-height:1.15;}
  .solve-main{display:block;font-size:184px;color:#8CFFCC;line-height:1.3;letter-spacing:-.05em;margin-top:36px;}
  .solve-brand{display:block;font-size:58px;line-height:1.4;margin-top:18px;}
</style>''')
        html = html.replace("(1 - P(t, t3 - .3, t3))", "(1 - P(t, t3 - .3, t3)) * (1 - .82 * P(t, t2 - .1, t2 + .2))")
        html = html.replace("y: 760, o: 0, s: .9", "y: 740, o: 0, s: .9").replace("y: 720, o: 1", "y: 700, o: 1")
        html = html.replace("o: 1 - P(t, t3 - .4, t3)", "o: 1 - .95 * P(t, t2 - .1, t2 + .2)")
        html = html.replace('VO.lines.forEach(line => {', "VO.lines.find(line => line.id === 'l2').text = 'Bắt đầu dễ hơn cùng DSC!';\nVO.lines.forEach(line => {")
    if src == 'a04s_vid':
        html = html.replace('audio/vo_a04s/timeline.js', 'audio/vo_a04_finalv3/timeline.js')
    else:
        html = html.replace('audio/vo_a06s/timeline.js', 'audio/vo_a06_finalv3/timeline.js')
    if src == 'a06x2_vid':
        html = html.replace("k: '01 · HỌC'", "k: 'HỌC'").replace("k: '02 · TẬP'", "k: 'TẬP'").replace("k: '03 · HỎI'", "k: 'HỎI'")
        html = html.replace('font-size:72px;width:620px">Bắt đầu<br>cùng DSC,<br>có đủ', 'font-size:38px;width:960px;text-align:center;letter-spacing:.08em">BẮT ĐẦU CÙNG DSC')
        html = html.replace('font-size:360px;line-height:.9;background:linear-gradient(160deg,#8CFFCC,#2AD03D 60%,#14A46E);-webkit-background-clip:text;background-clip:text;color:transparent', 'font-size:640px;line-height:.95;width:960px;text-align:center;color:#2AD03D;filter:drop-shadow(0 12px 0 #1D4130)')
        html = html.replace('font-size:72px">thứ này.', 'font-size:66px;width:960px;text-align:center">THỨ NGƯỜI MỚI CẦN')
        html = html.replace('x: 620, y: 260', 'x: 60, y: 430')
        html = html.replace('y: HY + 300', 'y: 1100').replace('y: HY + 260', 'y: 1060').replace('y: HY + 220', 'y: 1020')
        html = html.replace("S('full', { o: Math.max(", "S('full', { o: Math.max(seg(t, t2 - .15, t3 + .1, .2, .2), ")
    (ROOT / f'{dst}.html').write_text(html, encoding='utf-8')

js = (ROOT / 'dsc-dark.js').read_text(encoding='utf-8')
js = js.replace('const words = ln.text.split(/\\s+/);', '''const fullWords = ln.text.split(/\\s+/);
  const words = (ln.captionText ?? ln.text).split(/\\s+/);
  const skipped = ln.captionText !== undefined ? fullWords.length - words.length : 0;''')
js = js.replace('let acc = 0; const p', "let acc = fullWords.slice(0, skipped).reduce((s,w) => s + w.length + 1, 0); const p")
js = js.replace('const tot = words.reduce', 'const tot = fullWords.reduce')
(ROOT / 'dsc-dark-v03.js').write_text(js, encoding='utf-8')
print('Prepared A06 / A04 / B-roll V03 visuals')
