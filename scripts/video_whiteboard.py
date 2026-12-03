"""Lo-fi whiteboard (step 1 of the creative review flow): script + wireframe per scene, rendered from a JSON storyboard.

Agent-agnostic: the JSON is the single source (any agent/provider edits it); this script only renders a static HTML
that opens offline (file://). Reviewers type notes per scene; "Tải góp ý" downloads them as JSON next to the board.

  python3 scripts/video_whiteboard.py <storyboard.json> [out.html]     # default: <json stem>.html beside the JSON

Storyboard schema: see projects/dsc/knowledge/6-campaigns/CMP-261203-video-mo-tai-khoan-f0/video/storyboard/*.json
  concepts[]: id, group, title, hook_alt, scenes[] {vo, say?, onscreen, boxes[[x,y,w,h,label,kind]], motion, broll}, image{boxes}, open[]
  boxes are % of the frame; kind: big | text | photo | card | btn | ui | note
"""
import html
import json
import re
import sys
from pathlib import Path

SPS = 3.6   # syllables/s of the chosen voice (Leda V05 measured 3.3-4.2)
GAP = .5


def syl(text):
    return len(re.findall(r'\w+', text))


def frame(boxes, ratio):
    inner = ''.join(
        f'<div class="b {k}" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%"><span>{html.escape(lbl)}</span></div>'
        for x, y, w, h, lbl, k in boxes)
    return f'<div class="fr r{ratio}">{inner}</div>'


def build(src, out):
    sb = json.loads(Path(src).read_text(encoding='utf-8'))
    ver = sb.get('version', Path(src).stem)
    rows = []
    for c in sb['concepts']:
        t, cards = 0.0, []
        for i, s in enumerate(c['scenes'], 1):
            d = syl(s['vo']) / SPS
            key = f"{c['id']}-C{i}"
            say = f'<div class="say">Đọc: {html.escape(s["say"])}</div>' if s.get('say') else ''
            cards.append(f'''<div class="sc"><div class="hd"><b>C{i}</b> · {t:.1f}–{t + d:.1f}s</div>{frame(s['boxes'], 916)}
  <div class="st vo">🎙 {html.escape(s['vo'])}{say}</div>
  <div class="st os">🅣 {html.escape(s['onscreen']).replace('**', '')}</div>
  <div class="st mo">↯ {html.escape(s['motion'])}</div>
  <div class="st br">🎞 B-roll: {html.escape(s.get('broll', '—'))}</div>
  <textarea data-k="{key}" placeholder="Góp ý {key}…"></textarea></div>''')
            t += d + GAP
        img = f'''<div class="sc"><div class="hd"><b>Ảnh 4:5</b></div>{frame(c['image']['boxes'], 45)}
  <textarea data-k="{c['id']}-IMG" placeholder="Góp ý ảnh {c['id']}…"></textarea></div>'''
        opens = ''.join(f'<li>{html.escape(q)}</li>' for q in c.get('open', []))
        rows.append(f'''<section><h2>{c['id']} · {c['group']} — {html.escape(c['title'])}</h2>
<p class="meta">~{t - GAP:.0f}s ({SPS} âm tiết/s ước tính) · Hook dự phòng: “{html.escape(c.get('hook_alt', ''))}”</p>
<div class="row">{''.join(cards)}{img}</div>{f'<div class="q"><b>Cần anh/chị chốt</b><ul>{opens}</ul><textarea data-k="{c["id"]}-Q" placeholder="Trả lời / góp ý chung {c["id"]}…"></textarea></div>' if opens else ''}</section>''')
    rules = ''.join(f'<li>{html.escape(r)}</li>' for r in sb.get('rules', []))
    page = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Whiteboard {html.escape(ver)}</title>
<style>
body{{margin:0;padding:28px;background:#f6f5f0 radial-gradient(#d9d6cc 1px,transparent 1px) 0 0/22px 22px;color:#2b2b2b;
  font-family:"Bradley Hand","Segoe Print","Comic Sans MS",cursive,sans-serif}}
h1{{margin:0;font-size:26px}} h2{{margin:28px 0 2px;font-size:22px}} .meta{{margin:0 0 10px;color:#666;font-size:14px}}
.rules{{font-size:14px;color:#555;margin:6px 0 0}} .bar{{position:sticky;top:0;background:#f6f5f0;padding:8px 0;z-index:5;display:flex;gap:10px;align-items:center}}
button{{font:inherit;font-size:15px;padding:6px 14px;border:2px solid #2b2b2b;border-radius:10px;background:#fff;cursor:pointer}}
.row{{display:flex;gap:18px;overflow-x:auto;padding-bottom:10px;align-items:flex-start}}
.sc{{flex:0 0 230px}} .hd{{font-size:14px;margin-bottom:4px}}
.fr{{position:relative;width:216px;background:#fff;border:2.5px solid #2b2b2b;border-radius:14px;box-shadow:3px 3px 0 #2b2b2b22}}
.r916{{height:384px}} .r45{{height:270px}}
.b{{position:absolute;box-sizing:border-box;display:flex;align-items:center;justify-content:center;text-align:center;padding:3px;font-size:11px;line-height:1.15;overflow:hidden}}
.b.big{{font-size:13px;font-weight:700}} .b.text{{font-size:12px}}
.b.photo{{border:1.5px solid #999;background:repeating-linear-gradient(45deg,#eee,#eee 6px,#e2e2e2 6px,#e2e2e2 12px);color:#555}}
.b.card{{border:2px dashed #2b2b2b;border-radius:10px;background:#fafafa}} .b.ui{{border:1.5px solid #aaa;border-radius:6px;color:#555}}
.b.btn{{border:2px solid #2b2b2b;border-radius:999px;font-weight:700;background:#e9e9e9}} .b.note{{font-size:9px;color:#888}}
.st{{margin-top:6px;padding:6px 8px;font-size:13px;line-height:1.3;border-radius:4px;box-shadow:2px 2px 0 #0001}}
.vo{{background:#fff59d}} .os{{background:#c8f7d4}} .mo{{background:#dbe7ff}} .br{{background:#f1e4ff}} .say{{font-size:12px;color:#7a5}}
textarea{{width:100%;box-sizing:border-box;margin-top:6px;min-height:46px;font:inherit;font-size:13px;border:1.5px dashed #c33;border-radius:6px;background:#fff8f8}}
.q{{margin-top:8px;max-width:760px;background:#ffe0b2;padding:10px 14px;border-radius:6px;font-size:14px}} .q ul{{margin:4px 0}}
</style></head><body>
<div class="bar"><h1>Whiteboard {html.escape(ver)} — bước 1 (lo-fi)</h1><button id="dl">Tải góp ý (.json)</button><span id="n" style="font-size:13px;color:#666"></span></div>
<p class="meta">{html.escape(sb.get('status', ''))} · Sửa nội dung: file <code>{html.escape(Path(src).name)}</code> · 🎙 lời đọc · 🅣 chữ trên hình · ↯ chuyển động · 🎞 footage</p>
<ul class="rules">{rules}</ul>
{''.join(rows)}
<script>
const KEY = 'wb:{ver}:', tas = [...document.querySelectorAll('textarea')];
const count = () => document.getElementById('n').textContent = tas.filter(t => t.value.trim()).length + ' góp ý';
tas.forEach(t => {{ t.value = localStorage.getItem(KEY + t.dataset.k) || ''; t.oninput = () => {{ localStorage.setItem(KEY + t.dataset.k, t.value); count(); }}; }});
count();
document.getElementById('dl').onclick = () => {{
  const data = {{ version: '{ver}', at: new Date().toISOString(), notes: Object.fromEntries(tas.filter(t => t.value.trim()).map(t => [t.dataset.k, t.value.trim()])) }};
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {{ type: 'application/json' }}));
  a.download = 'wb_comments_{ver}.json'; a.click();
}};
</script></body></html>'''
    Path(out).write_text(page, encoding='utf-8')
    print(out)


if __name__ == '__main__':
    src = Path(sys.argv[1])
    build(src, sys.argv[2] if len(sys.argv) > 2 else src.with_suffix('.html'))
