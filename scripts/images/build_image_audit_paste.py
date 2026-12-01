"""Build the CMS execution page for the image audit (alt fixes + Google Docs image rehost).

Reads the audit CSVs (rows with an empty `done` column are pending), the CMS HTML files in
content/4-cms/ and the live snapshots, and writes one self-contained HTML page:

  Part 1 - pages still using Google Docs images: upload images, paste the CMS URLs into the box,
           then "Copy HTML" (the page rewrites /uploads/<name>.jpg to the renamed CMS file
           <name_with_underscores>_<hash>.jpg before copying).
  Part 2 - alt-only pages: per image, the new alt text with a copy button.

Re-run after `sync_live.py --only ...` + updating `done` to drop finished pages.

    python scripts/images/build_image_audit_paste.py [--audit knowledge/3-seo/content/audits/image-alt-2026-11]
"""
import argparse
import csv
import html
import json
import os
import re
from collections import OrderedDict
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONTENT = os.path.join(ROOT, "knowledge", "3-seo", "content")
LIVE = os.path.join(ROOT, "knowledge", "raw", "live", "html")
SITE = "https://www.dsc.com.vn/kien-thuc/"
# Pages whose redrawn images fix a visible problem: paste these first.
URGENT = {
    "tai-sao-nen-dau-tu-trai-phieu-trai-phieu-phu-hop-voi-nha-dau-tu-nao": 'ảnh "mô hình của DSC" đang mang logo HSC',
    "npv-va-irr-la-gi": "có ảnh vẽ lại + ảnh cần gỡ",
    "chi-bao-atr-la-gi": "có ảnh vẽ lại",
    "mo-hinh-nen-hammer-la-gi": "có ảnh vẽ lại",
    "mau-hinh-nen-bao-trum-la-gi": "có ảnh vẽ lại",
    "nen-doji-la-gi": "có ảnh vẽ lại",
}


class Imgs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.imgs = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            a = dict(attrs)
            self.imgs.append((a.get("src", ""), (a.get("alt") or "").strip()))


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def live_imgs(slug):
    p = Imgs()
    with open(os.path.join(LIVE, slug + ".html"), encoding="utf-8") as f:
        p.feed(f.read())
    return p.imgs


def local_image(name):
    """Return (relative path from the audit page, is_new) for an image file name."""
    if os.path.exists(os.path.join(CONTENT, "images", name)):
        return "../../images/" + name, True
    if os.path.exists(os.path.join(CONTENT, "images", "gdocs-rehost", name)):
        return "../../images/gdocs-rehost/" + name, False
    return None, False


def esc(s):
    return html.escape(s, quote=True)


def build(audit_dir):
    alt_rows = read_csv(os.path.join(audit_dir, "alt-plan.csv"))
    gd_rows = read_csv(os.path.join(audit_dir, "gdocs-images.csv"))
    clicks = {r["page"]: int(r["clicks_90d"] or 0) for r in alt_rows}

    gd_pages = OrderedDict()
    for r in gd_rows:
        if not r["done"]:
            gd_pages.setdefault(r["page"], []).append(r)
    alt_pending = OrderedDict()
    for r in alt_rows:
        if not r["done"]:
            alt_pending.setdefault(r["page"], []).append(r)

    part1, part2, missing = [], [], []
    order1 = sorted(gd_pages, key=lambda p: (p not in alt_pending, p not in URGENT, -clicks.get(p, 0), p))
    for slug in order1:
        cms_path = os.path.join(CONTENT, "4-cms", slug + ".html")
        if not os.path.exists(cms_path):
            missing.append(slug)
            continue
        with open(cms_path, encoding="utf-8") as f:
            body = f.read()
        names = list(OrderedDict.fromkeys(re.findall(r'src="/uploads/([^"]+)"', body)))
        live_names = {os.path.basename(s) for s, _ in live_imgs(slug)}
        thumbs, need = [], []
        for n in names:
            stem = os.path.splitext(n)[0].replace("-", "_")
            if n in live_names or any(re.match(re.escape(stem) + r"_[0-9a-f]{6,}\.", ln) for ln in live_names):
                continue  # already uploaded and live
            rel, new = local_image(n)
            need.append(n)
            thumbs.append(
                f'<figure><img src="{esc(rel or "")}" loading="lazy"><figcaption>{"🆕 " if new else ""}{esc(n)}'
                f'{"" if rel else " ⚠️ không tìm thấy file"}</figcaption></figure>'
            )
        dec = {}
        for r in gd_pages[slug]:
            dec[r["decision"]] = dec.get(r["decision"], 0) + 1
        notes = []
        if slug in URGENT:
            notes.append("Gấp: " + URGENT[slug])
        if slug in alt_pending:
            notes.append(f"gộp luôn {len(alt_pending[slug])} alt mới (đã có trong HTML)")
        if "gỡ" in dec:
            notes.append(f"{dec['gỡ']} ảnh bị gỡ khỏi bài")
        if slug == "chi-bao-rate-of-change-roc-la-gi":
            notes.append("ảnh bảng số đã chuyển thành bảng HTML")
        part1.append((slug, notes, thumbs, need, body))

    for slug, rows in sorted(alt_pending.items(), key=lambda kv: -clicks.get(kv[0], 0)):
        if slug in gd_pages:
            continue
        live = live_imgs(slug)
        items = []
        for r in rows:
            src = r["src"]
            cur = next((a for s, a in live if s == src), r["old_alt"])
            guess = "Đoán theo ngữ cảnh" in r["note"]
            items.append((src, cur, r["new_alt"].strip(), r["note"], guess))
        part2.append((slug, clicks.get(slug, 0), items))
    return part1, part2, missing


CSS = """body{font-family:"Plus Jakarta Sans",system-ui,sans-serif;max-width:1100px;margin:24px auto;padding:0 16px;color:#272D2B;background:#F2FBF6}
section{background:#fff;border:1px solid #DCE5E0;border-radius:14px;padding:16px 20px;margin:16px 0}h2{font-size:17px;margin:0 0 6px}h1{font-size:24px}
.meta{font-size:13px;color:#4A524F}.thumbs{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}figure{margin:0;width:160px}
figure img{width:160px;height:100px;object-fit:contain;background:#E8F0EC;border-radius:6px}figcaption{font-size:10px;word-break:break-all;color:#4A524F}
textarea{width:100%;font:11px monospace;margin-top:6px;box-sizing:border-box}textarea.urls{height:70px}textarea.html{height:70px}
button{background:#2AD03D;color:#272D2B;border:0;border-radius:8px;padding:8px 16px;font-weight:700;cursor:pointer}
button.s{padding:4px 10px;font-size:12px}.warn{color:#B3261E;font-size:12px}
section:has(h2 input:checked){opacity:.45}table{border-collapse:collapse;width:100%;font-size:13px}
td{border-top:1px solid #DCE5E0;padding:6px;vertical-align:top}td img{width:140px;max-height:90px;object-fit:contain}
.old{color:#666F6C;text-decoration:line-through}nav a{margin-right:12px}"""

JS = r"""
function stem(n){return n.replace(/\.[a-z]+$/i,'').replace(/-/g,'_')}
function cp(id,b){
  const sec=document.getElementById(id);let h=sec.querySelector('textarea.html').value;
  const urls=sec.querySelector('textarea.urls').value.split(/\s+/).filter(Boolean);
  const need=JSON.parse(sec.dataset.need);const miss=[];
  need.forEach(n=>{const s=stem(n);const u=urls.find(x=>{const f=x.split('/').pop().split('?')[0];return f.startsWith(s+'_')&&/^[0-9a-f]{6,}\./.test(f.slice(s.length+1))});
    if(u){h=h.split('/uploads/'+n).join('/uploads/'+u.split('/').pop().split('?')[0])}else miss.push(n)});
  const w=sec.querySelector('.warn');
  if(miss.length){w.textContent='Chưa có URL cho: '+miss.join(', ')+'. Up ảnh rồi dán URL vào ô trên.';return}
  w.textContent='';navigator.clipboard.writeText(h);b.textContent='Đã copy ✓';setTimeout(()=>b.textContent='Copy HTML',1500)}
function ca(t,b){navigator.clipboard.writeText(t);b.textContent='✓';setTimeout(()=>b.textContent='Copy',1200)}
document.querySelectorAll('h2 input[type=checkbox]').forEach(c=>{const k='imgaudit-'+c.closest('section').id;c.checked=localStorage[k]==='1';c.onchange=()=>localStorage[k]=c.checked?'1':'0'});
"""


def render(part1, part2, missing, title):
    out = [f'<!doctype html><html lang="vi"><meta charset="utf-8"><title>{esc(title)}</title><style>{CSS}</style>',
           f"<h1>{esc(title)}</h1>",
           f'<nav><a href="#p1">Phần 1: {len(part1)} bài dán lại HTML</a><a href="#p2">Phần 2: {len(part2)} bài chỉ sửa alt</a></nav>']
    n_up = sum(len(p[3]) for p in part1)
    out.append(f'<h2 id="p1" style="margin-top:24px">Phần 1: {len(part1)} bài còn ảnh Google Docs ({n_up} ảnh cần up)</h2>'
               "<p>Mỗi bài: (1) up các ảnh bên dưới lên CMS (🆕 ở <code>content/images/</code>, còn lại ở "
               "<code>content/images/gdocs-rehost/</code>) → (2) copy URL ảnh CMS trả về, dán vào ô <b>URL ảnh đã up</b> "
               "(mỗi dòng 1 URL, thứ tự tùy ý) → (3) bấm <b>Copy HTML</b>: trang tự đổi <code>/uploads/ten-anh.jpg</code> "
               "thành tên CMS đã đổi (<code>ten_anh_ab12cd34ef.jpg</code>) → (4) CMS chế độ Source, xóa nội dung cũ, dán, lưu → (5) tick ô ở tiêu đề.</p>")
    for i, (slug, notes, thumbs, need, body) in enumerate(part1, 1):
        out.append(
            f'<section id="{slug}" data-need="{esc(json.dumps(need))}"><h2><label><input type="checkbox"> {i}. {slug}</label></h2>'
            f'<p class="meta">{esc(" · ".join(notes)) + " · " if notes else ""}Ảnh cần up: <b>{len(need)}</b> · '
            f'File: <code>4-cms/{slug}.html</code> · <a href="{SITE}{slug}" target="_blank">mở bài live</a></p>'
            f'<div class="thumbs">{"".join(thumbs)}</div>'
            f'<textarea class="urls" placeholder="URL ảnh đã up, mỗi dòng 1 URL"></textarea>'
            f'<button onclick="cp(\'{slug}\',this)">Copy HTML</button> <span class="warn"></span>'
            f'<textarea class="html" readonly>{esc(body)}</textarea></section>')
    n_alt = sum(len(p[2]) for p in part2)
    out.append(f'<h2 id="p2" style="margin-top:32px">Phần 2: {len(part2)} bài chỉ sửa alt ({n_alt} ảnh)</h2>'
               "<p>Mở bài trên CMS → bấm vào ảnh → sửa alt (Alternative text) bằng nội dung cột <b>Alt mới</b> → lưu. "
               "⚠️ = alt viết theo ngữ cảnh: nhìn ảnh trước khi dán, ảnh không khớp thì báo lại.</p>")
    for slug, clk, items in part2:
        rows = "".join(
            f'<tr><td>{j}</td><td><img src="{esc(src)}" loading="lazy"></td><td><span class="old">{esc(cur) or "(trống)"}</span></td>'
            f'<td>{"⚠️ " if guess else ""}{esc(new) if new else "<i>(để trống: ảnh trang trí)</i>"}'
            f'{"<br><small>" + esc(note) + "</small>" if note and guess else ""}</td>'
            f'<td><button class="s" onclick="ca({esc(json.dumps(new))},this)">Copy</button></td></tr>'
            for j, (src, cur, new, note, guess) in enumerate(items, 1))
        extra = " · ⚠️ file <code>4-cms/</code> của bài này là bản khác, không dán đè" if os.path.exists(
            os.path.join(CONTENT, "4-cms", slug + ".html")) else ""
        out.append(f'<section id="{slug}"><h2><label><input type="checkbox"> {slug}</label></h2>'
                   f'<p class="meta">{clk:,} click / 90 ngày · {len(items)} ảnh · <a href="{SITE}{slug}" target="_blank">mở bài live</a>{extra}</p>'
                   f"<table><tr><th>#</th><th>Ảnh</th><th>Alt hiện tại</th><th>Alt mới</th><th></th></tr>{rows}</table></section>")
    if missing:
        out.append(f'<p class="warn">Thiếu file 4-cms: {esc(", ".join(missing))}</p>')
    out.append(f"<script>{JS}</script></html>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--audit", default=os.path.join(CONTENT, "audits", "image-alt-2026-11"))
    ap.add_argument("--out", default="dan-cms.html")
    a = ap.parse_args()
    p1, p2, miss = build(a.audit)
    out = os.path.join(a.audit, a.out)
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(p1, p2, miss, "Dán CMS: audit ảnh tháng 11"))
    print(f"{out}\n  Phần 1: {len(p1)} bài · {sum(len(x[3]) for x in p1)} ảnh cần up\n"
          f"  Phần 2: {len(p2)} bài · {sum(len(x[2]) for x in p2)} alt" + (f"\n  thiếu 4-cms: {miss}" if miss else ""))


if __name__ == "__main__":
    main()
