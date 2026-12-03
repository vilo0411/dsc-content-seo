"""Build DSC_Facebook_Ads_Plan_Summary_v1.3.html for CMP-261203-video-mo-tai-khoan-f0.

Inputs
- style block (brand v1.0 palette + embedded Plus Jakarta Sans) from the v1.2 summary at the repo root
- V05 media in video/demo-a06-a04/ads/ (+ A06 Doodle video), narration from the V05 review pages
- competitor references in <repo>/creative_refs/ (C01..C07)
- market snapshot projects/dsc/knowledge/raw/competitors/meta-ads-2026-11-22.json
  (computed from the ads-crawl Ad Library crawl of 22/11/2026)

Layout rules (user, 03/12/2026)
- value group first, then the angles that branch from it
- sticky table of contents + one-screen overview so readers keep the big picture while scrolling
- Doodle is a tab on the A06 video, not a separate section

Run from anywhere:  python build_plan_summary.py
"""
from __future__ import annotations

import base64
import html
import io
import json
import os
import re
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
KNOWLEDGE = HERE.parents[1]
DEMO = HERE / "video" / "demo-a06-a04"
ADS = DEMO / "ads"
REFS = REPO / "creative_refs"
MARKET_SNAPSHOT = KNOWLEDGE / "raw" / "competitors" / "meta-ads-2026-11-22.json"
OLD_SUMMARY = REPO / "DSC_Facebook_Ads_Plan_Summary.html"
OUT = HERE / "DSC_Facebook_Ads_Plan_Summary_v1.3.html"

DAILY_BUDGET = 100_000  # VND/day, total for the whole test (user, 03/12/2026)
CPA_SCENARIOS = [80_000, 100_000, 150_000]
CHECK_DAYS = [7, 14, 30]
SNAP = json.loads(MARKET_SNAPSHOT.read_text(encoding="utf-8"))

# ---------------------------------------------------------------- value groups -> angles
GROUPS = [
    {"id": "G1", "name": "Giá trị sử dụng cho người mới",
     "value": "Mở tài khoản DSC là có đủ chỗ học, tập và trao đổi — không phải tự mò.",
     "question": "Gói đủ 3 lợi ích hay 1 lợi ích tập trung kéo đăng ký tốt hơn?",
     "ref": "C02 LPS, C05 VNDIRECT (M2)", "angles": ["A06", "A11"]},
    {"id": "G2", "name": "Giảm ngại bắt đầu",
     "value": "Bước đầu tiên dễ hơn khách nghĩ, và mở xong có ngay việc để làm.",
     "question": "Gỡ ngại trước khi mở (A04) hay cho việc làm sau khi mở (A05)?",
     "ref": "C04 KBSV (M1) — gọi đúng thế hệ nhà đầu tư mới", "angles": ["A04", "A05"]},
    {"id": "G3", "name": "Chi phí rõ ràng (đối chứng)",
     "value": "Biết trước từng khoản phí, và thấy rõ phí đó đổi lại được gì.",
     "question": "Nói phí + giá trị đi kèm có kéo đăng ký hơn nói thuần giá trị (G1/G2)?",
     "ref": "C03 Shinhan, C01 SSI (M1) — thứ bậc thông tin", "angles": ["A02"]},
]

ANGLES = {
    "A06": {"dir": "G1_A06", "stem": "G1_A06", "name": "Bộ đồ nghề cho người mới",
            "hook": "Lướt trăm video chứng khoán, vẫn chưa biết bắt đầu từ đâu?",
            "funnel": "MOF → BOF", "who": "F0 đang tìm nơi bắt đầu", "benefits": ["Học", "Tập", "Trao đổi"],
            "idea": "Ba thẻ Học / Tập / Trao đổi lần lượt lật mở; chốt “Hết cảnh tự mò một mình”.",
            "narr": ("review-v05.html", "G1 · A06"),
            "doodle": "DSC_DEMO_G1_A06S_VID_9x16_SOUND_V01.mp4"},
    "A11": {"dir": "G1_A11", "stem": "G1_A11", "name": "Tập thao tác trước khi dùng tiền thật",
            "hook": "LO, ATO, ATC… chưa phân biệt được mà đã định bấm Mua?",
            "funnel": "MOF → BOF", "who": "F0 lo đặt lệnh sai", "benefits": ["Học", "Tập"],
            "idea": "Ngón tay dừng trước nút Mua, chip LO/ATO/ATC bay quanh → học lệnh → tập bằng đầu tư mô phỏng.",
            "narr": ("review-v05-f0.html", "G1 · A11")},
    "A04": {"dir": "G2_A04", "stem": "G2_A04", "name": "Ngại tài khoản đầu tiên",
            "hook": "Muốn đầu tư từ lâu… mà cứ để mai?",
            "funnel": "BOF", "who": "F0 muốn mở nhưng cứ trì hoãn", "benefits": ["Học", "Tập", "Thủ tục"],
            "idea": "Ba dòng “Để mai” bị gạch lần lượt bằng 3 lời giải: chưa biết gì / sợ mất tiền / ngại thủ tục.",
            "narr": ("review-v05.html", "G2 · A04")},
    "A05": {"dir": "G2_A05", "stem": "G2_A05", "name": "Mở xong, có việc để bắt đầu",
            "hook": "Tài khoản chứng khoán mở rồi… mà chưa đăng nhập lần nào?",
            "funnel": "MOF → BOF", "who": "F0 chưa thấy giá trị sau khi mở", "benefits": ["Học", "Tập", "Trao đổi"],
            "idea": "Màn hình “Đăng ký thành công” phủ bụi → checklist tuần đầu: học 1 buổi, tập 1 lệnh, trao đổi.",
            "narr": ("review-v05-f0.html", "G2 · A05")},
    "A02": {"dir": "G3_A02", "stem": "G3_A02", "name": "Phí rõ ràng, và bạn nhận về gì",
            "hook": "Mua 10 triệu cổ phiếu, thực tế bạn trả bao nhiêu?",
            "funnel": "BOF", "who": "Người đang so chi phí", "benefits": ["Phí", "Học", "Tập", "Trao đổi"],
            "idea": "Hóa đơn dọc: nửa trên BẠN TRẢ (phí từ 0,1%), nửa dưới BẠN NHẬN 3 dòng ✓.",
            "narr": ("review-v05-f0.html", "G3 · A02")},
}

FORMATS = [("SOUND", "Có giọng", "VID_9x16_SOUND_V05"),
           ("MUSIC", "Chỉ nhạc", "VID_9x16_MUSIC_V05"),
           ("BROLL", "B-roll + giọng", "VO-BROLL_9x16_V05")]


# ---------------------------------------------------------------- helpers
def esc(s: str) -> str:
    return html.escape(s, quote=True)


def vnd(n: float) -> str:
    return f"{n:,.0f}".replace(",", ".")


def sec(d: float) -> str:
    return f"{d:.1f}".replace(".", ",") + "s"


def trieu(n: float) -> str:
    return f"{n / 1e6:.1f}".replace(".", ",") + "tr"


def duration(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def img_b64(p: Path, width: int, quality: int = 84) -> str:
    im = Image.open(p).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def poster_b64(p: Path, at: float = 2.6, width: int = 540) -> str:
    out = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(at), "-i", str(p),
                          "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "4",
                          "-f", "image2", "-c:v", "mjpeg", "pipe:1"],
                         capture_output=True, check=True, timeout=60)
    return "data:image/jpeg;base64," + base64.b64encode(out.stdout).decode()


def rel(p: Path) -> str:
    return Path(os.path.relpath(p, HERE)).as_posix()


def narration(a: dict):
    review_file, h2_prefix = a["narr"]
    s = (DEMO / review_file).read_text(encoding="utf-8")
    for m in re.finditer(r'<section><h2>([^<]*)</h2><p class="sub">([^<]*)</p>(.*?)</section>', s, re.S):
        if m.group(1).startswith(h2_prefix):
            rows = re.findall(r"<tr><td>([^<]*)</td><td>([^<]*)</td><td>[^<]*</td></tr>", m.group(3))
            beat = re.search(r"(\d+)/(\d+) câu vào phách", m.group(2))
            return rows, (beat.group(0) if beat else "—")
    raise SystemExit(f"narration not found: {review_file} / {h2_prefix}")


def media(code: str) -> dict:
    a = ANGLES[code]
    d = ADS / a["dir"]
    img = sorted(d.glob(f"DSC_DEMO_{a['stem']}_IMG_V*.png"))[-1]
    vids = []
    for key, lbl, suffix in FORMATS:
        v = d / f"DSC_DEMO_{a['stem']}_{suffix}.mp4"
        if not v.exists():
            raise SystemExit(f"missing {v}")
        vids.append((key, lbl, v))
    doodle = d / a["doodle"] if a.get("doodle") else None
    if doodle and not doodle.exists():
        raise SystemExit(f"missing {doodle}")
    return {"img": img, "vids": vids, "dur": duration(vids[0][2]), "doodle": doodle}


def old_style() -> str:
    s = OLD_SUMMARY.read_text(encoding="utf-8")
    m = re.search(r"<style>.*?</style>", s, re.S)
    if not m:
        raise SystemExit("style block not found in v1.2 summary")
    return m.group(0)


def gtag(g: str) -> str:
    return f"<span class='tag {g.lower()}'>{g}</span>"


def chips(items) -> str:
    return " ".join(f"<span class=chip>{esc(i)}</span>" for i in items)


def hbars(items, hi=(), maxv=100) -> str:
    """Horizontal % bars; labels in `hi` are highlighted as DSC-relevant."""
    out = ""
    for label, v, note in items:
        cls = " hi" if label in hi else ""
        out += (f"<div class='hb{cls}'><span class=hb-l>{esc(label)}</span>"
                f"<span class=hb-t><i style='width:{max(v, 0.6) / maxv * 100:.1f}%'></i></span>"
                f"<b class=num>{v}%</b><small>{esc(note)}</small></div>")
    return f"<div class=hbars>{out}</div>"


def stack(items) -> str:
    cols = ["#272d2b", "#1bbe72", "#8cffcc", "#b3b9b7", "#d7dcda"]
    segs = "".join(f"<span title='{esc(l)} {v}%' style='flex:{v};background:{cols[i % len(cols)]};color:{'white' if i == 0 else '#272d2b'}'>"
                   f"{f'{v}%' if v >= 10 else ''}</span>" for i, (l, v) in enumerate(items))
    legend = "".join(f"<span><i style='background:{cols[i % len(cols)]}'></i>{esc(l)} {v}%</span>" for i, (l, v) in enumerate(items))
    return f"<div class=stack>{segs}</div><div class=legend>{legend}</div>"


# ---------------------------------------------------------------- section metadata (TOC + overview)
def sections_meta(n_img: int, n_vid: int) -> list[dict]:
    t = SNAP["totals"]
    return [
        {"id": "market", "n": "1", "title": "Thị trường",
         "kpi": f"{SNAP['offer_any']['pct']}%", "kpi_l": f"creative đối thủ dùng ưu đãi ({t['creatives']} creative)",
         "line": f"Top 10: {SNAP['segments']['top10']['offer_any']}% ưu đãi, ≤5% nói với người mới; ngoài Top 10 chạm từng phần; 0 mẫu gộp học + tập + trao đổi."},
        {"id": "direction", "n": "2", "title": "Nhóm giá trị → angle",
         "kpi": "3 → 5", "kpi_l": "nhóm giá trị → angle",
         "line": "G1 giá trị sử dụng · G2 giảm ngại bắt đầu · G3 chi phí (đối chứng)."},
        {"id": "creative", "n": "3", "title": "Creative đã dựng",
         "kpi": f"{n_img + n_vid}", "kpi_l": f"{n_img} ảnh + {n_vid} video (gồm Doodle)",
         "line": "Mỗi angle: ảnh 4:5 + video có giọng / chỉ nhạc / B-roll; A06 thêm bản Doodle."},
        {"id": "test", "n": "4", "title": "Cách test",
         "kpi": f"{DAILY_BUDGET // 1000}k/ngày", "kpi_l": "≈ 30 đăng ký/30 ngày @CPA 100k",
         "line": "1 chiến dịch, 1 nhóm rộng, 5 video; tăng ngân sách theo bậc khi CPA ≤ 100k."},
        {"id": "claims", "n": "5", "title": "Cần duyệt",
         "kpi": "10", "kpi_l": "điểm, 2 điểm phải sửa",
         "line": "License Mixkit, badge ảnh A04, miễn phí mở tài khoản, phí từ 0,1%."},
        {"id": "decision", "n": "6", "title": "Quản lý chốt",
         "kpi": "3", "kpi_l": "câu hỏi có / không",
         "line": "Hướng sáng tạo · ngân sách · điều kiện bật quảng cáo."},
    ]


def toc(meta: list[dict]) -> str:
    items = ""
    for s in meta:
        sub = ""
        if s["id"] == "creative":
            sub = "<ul class=toc-sub>" + "".join(
                f"<li><a href='#concept-{c}'>{g['id']} · {c} <small>{esc(ANGLES[c]['name'])}</small></a></li>"
                for g in GROUPS for c in g["angles"]) + "</ul>"
        items += (f"<li><a href='#{s['id']}' data-sec='{s['id']}'><span class=toc-n>{s['n']}</span>"
                  f"<span><b>{esc(s['title'])}</b><small>{esc(s['line'])}</small></span></a>{sub}</li>")
    return f"""<aside class="toc" aria-label="Mục lục"><div class="toc-in">
<a class="toc-brand" href="#overview">DSC · Facebook Ads F0<small>Bản rút gọn v1.3 · 03/12/2026</small></a>
<ol>{items}</ol>
<div class="toc-progress"><i></i></div></div></aside>"""


def overview(meta: list[dict]) -> str:
    cards = "".join(
        f"<a class=ov href='#{s['id']}'><span class=ov-n>{s['n']} · {esc(s['title'])}</span>"
        f"<b>{esc(s['kpi'])}</b><small>{esc(s['kpi_l'])}</small><p>{esc(s['line'])}</p><span class=ov-go>Xem →</span></a>"
        for s in meta)
    return f"""<section id="overview" class="overview"><h2>Toàn bộ kế hoạch trong 1 màn hình</h2>
<div class="ov-grid">{cards}</div></section>"""


EXTRA_CSS = """<style>
body{background:#fff}
.layout{display:grid;grid-template-columns:280px minmax(0,1fr);max-width:1480px;margin:auto}
.layout>main{max-width:none;margin:0;padding:32px 40px 64px}
/* sticky TOC */
.toc{position:sticky;top:0;height:100vh;border-right:1px solid var(--line);background:#f7f8f8}
.toc-in{height:100%;overflow:auto;padding:24px 16px 32px}
.toc-brand{display:block;text-decoration:none;color:#272d2b;font-weight:700;font-size:15px;margin:0 8px 16px}
.toc-brand small{display:block;font-weight:500;color:var(--ink-muted);font-size:12px}
.toc ol,.toc ul{list-style:none;margin:0;padding:0}.toc li{margin:0}
.toc ol>li>a{display:grid;grid-template-columns:28px 1fr;gap:6px;padding:10px 8px;border-radius:8px;text-decoration:none;color:#272d2b}
.toc ol>li>a small{display:block;font-size:12px;line-height:1.4;color:var(--ink-muted);margin-top:2px}
.toc-n{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:50%;background:#e3e6e5;font-weight:700;font-size:12px}
.toc a.active{background:#272d2b;color:white}.toc a.active small{color:#c9d1cd}.toc a.active .toc-n{background:#2ad03d;color:#272d2b}
.toc-sub{margin:2px 0 6px 42px!important}.toc-sub a{display:block;font-size:13px;padding:3px 6px;color:#272d2b;text-decoration:none;border-radius:4px}
.toc-sub a small{color:var(--ink-muted)}.toc-sub a.active{background:#d6f5e3;color:#1d4130;font-weight:700}.toc-sub a.active small{color:#1d4130}
.toc-progress{height:3px;background:#e3e6e5;margin:16px 8px 0}.toc-progress i{display:block;height:3px;width:0;background:#1bbe72}
.to-top{position:fixed;right:20px;bottom:20px;background:#272d2b;color:white;text-decoration:none;font-weight:600;font-size:13px;padding:10px 14px;border-radius:99px;box-shadow:0 2px 10px rgba(0,0,0,.2)}
section{scroll-margin-top:16px}
/* overview */
.ov-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.ov{display:flex;flex-direction:column;gap:4px;padding:16px;background:#f3f4f4;border-top:3px solid #1bbe72;text-decoration:none;color:#272d2b}
.ov:hover{background:#eafff4}.ov-n{font-size:12px;font-weight:700;color:var(--ink-muted);text-transform:uppercase;letter-spacing:.04em}
.ov b{font-size:30px;line-height:1.1}.ov small{font-size:12px;color:var(--ink-muted)}.ov p{font-size:14px;margin:6px 0 0;flex:1}
.ov-go{font-size:13px;font-weight:600;color:#1d4130}
.stats{grid-template-columns:repeat(4,1fr)}.stats b{font-size:22px}
.verdict{font-size:16px;font-weight:600;margin:8px 0 16px;padding:12px 16px;background:#eafff4;border-left:4px solid #1bbe72}
td.c,th.c{text-align:center}.yes{color:#1bbe72;font-weight:700}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.tag{display:inline-block;font-size:11px;font-weight:700;padding:2px 8px;border-radius:99px;background:#eceeed;white-space:nowrap;vertical-align:middle}
.tag.g1{background:#d6f5e3;color:#1d4130}.tag.g2{background:#e3f0ff;color:#1b3a5c}.tag.g3{background:#fff1d6;color:#5c4210}
.tag.m1,.tag.m2,.tag.m3{background:#272d2b;color:#8cffcc}
.tag.doodle{background:#2ad03d;color:#272d2b}
.tag.wait{background:#fff1d6;color:#5c4210}.tag.fix{background:#ffe1dc;color:#7a1f12}
.chip{display:inline-block;font-size:12px;padding:2px 8px;border:1px solid #c9cfcc;border-radius:99px;margin:1px 0}
/* market charts */
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:12px 0 20px}
.tiles div{background:#272d2b;color:white;padding:14px 16px}.tiles b{display:block;font-size:28px;color:#8cffcc}.tiles span{font-size:13px}
.charts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;margin:8px 0 16px}
.chart{background:#f3f4f4;padding:16px}.chart h4{margin:0 0 10px;color:var(--ink);font-size:15px}
.hb{display:grid;grid-template-columns:150px 1fr 40px;gap:4px 8px;align-items:center;font-size:13px;margin:5px 0}
.hb small{grid-column:1/-1;margin:-3px 0 2px;font-size:11px;color:var(--ink-muted)}
.hb-t{height:12px;background:#e3e6e5;border-radius:2px}.hb-t i{display:block;height:12px;background:#b3b9b7;border-radius:2px}
.hb.hi .hb-t i{background:#1bbe72}.hb.hi .hb-l{font-weight:700}.hb b{text-align:right}
.stack{display:flex;height:30px;font-size:11px;font-weight:600;margin:6px 0 4px}.stack span{display:flex;align-items:center;padding:0 6px;white-space:nowrap;overflow:hidden}
.legend{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;margin:0 0 14px}.legend i{display:inline-block;width:10px;height:10px;margin-right:4px;vertical-align:-1px}
/* market groups + refs */
.mgroup{margin:28px 0 8px;padding:16px 20px;background:#272d2b;color:white;display:grid;grid-template-columns:auto 1fr auto;gap:4px 16px;align-items:center}
.mgroup .tag{background:#2ad03d;color:#272d2b;font-size:13px}.mgroup h3{margin:0;font-size:18px;color:white}.mgroup .q{color:#8cffcc}.mgroup .cnt{font-size:13px;color:#c9d1cd}
.mgroup .pc{grid-column:1/-1;font-size:13px;color:#dfe5e2}
.refs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin:12px 0}
.ref{background:#f3f4f4;padding:16px;border-top:3px solid #272d2b}
.ref h4{margin:4px 0 4px;color:var(--ink);font-size:16px}.ref .fact{font-size:12px;color:var(--ink-muted);margin:0 0 10px}
.ref img,.ref video{width:100%;display:block;border-radius:6px;background:#272d2b}
.ref .pair{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.ref video{max-height:640px}.ref p{font-size:13px;margin:6px 0 0}
/* value groups */
.vgroup{border:1px solid var(--line);border-left:6px solid #1bbe72;padding:18px 20px;margin:18px 0}
.vgroup.g2{border-left-color:#5b8ad6}.vgroup.g3{border-left-color:#d6a85b}
.vgroup h3{margin:0 0 4px;font-size:18px}.vgroup .value{font-size:16px;font-weight:600;margin:4px 0 10px}
.vgroup .meta{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;font-size:14px;margin-bottom:12px}
.vgroup .meta span:nth-child(odd){color:var(--ink-muted);font-weight:600}
.vgroup table{min-width:0}
/* creative */
.group-head{margin:40px 0 0;padding:14px 20px;background:#272d2b;color:white;display:flex;flex-wrap:wrap;gap:10px;align-items:baseline}
.group-head b{font-size:18px}.group-head span{color:#8cffcc;font-size:14px}
.concept-card{background:#f3f4f4;border-top:3px solid #1bbe72;padding:24px;margin:0 0 4px;scroll-margin-top:16px}
.concept-card h3{margin:6px 0 4px;font-size:22px}.concept-card .hook{font-size:19px;font-weight:600;margin:4px 0 12px}
.card-info{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px 32px;margin-bottom:18px}
.concept-card dl{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;font-size:14px;margin:0}
.concept-card dt{color:var(--ink-muted);font-weight:600}.concept-card dd{margin:0}
.media{display:grid;grid-template-columns:10fr 7fr;gap:24px;align-items:start}
.media figure{margin:0}.media img{width:100%;display:block;border-radius:8px;box-shadow:0 2px 12px rgba(0,0,0,.12)}
.media figcaption{font-size:12px;color:var(--ink-muted);margin-top:6px}
.player video{width:100%;aspect-ratio:9/16;background:#272d2b;border-radius:8px;display:block;box-shadow:0 2px 12px rgba(0,0,0,.12)}
.tabs{display:flex;gap:6px;margin-bottom:8px;flex-wrap:wrap}
.tabs button{font:600 13px var(--font-sans);border:1px solid #c9cfcc;background:white;color:#272d2b;padding:5px 12px;border-radius:99px;cursor:pointer}
.tabs button[aria-pressed=true]{background:#272d2b;color:white;border-color:#272d2b}
.tabs button.doodle{background:#2ad03d;border-color:#2ad03d;color:#272d2b}
.tabs button.doodle[aria-pressed=true]{box-shadow:0 0 0 2px #272d2b}
.concept-card details{background:white;padding:10px 12px;margin-top:16px}
.concept-card details table{min-width:0;font-size:13px}.concept-card details td{white-space:normal}
.checkpoint td:first-child{white-space:nowrap;font-weight:700}
.scale{display:flex;gap:3px;margin:16px 0 4px}.scale span{padding:12px 8px;font-size:12px;color:#272d2b;background:#1bbe72}
.scale span.next{background:#8cffcc}.scale span.later{background:#d7dcda}
@media(max-width:1100px){.ov-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.charts,.refs,.card-info{grid-template-columns:minmax(0,1fr)}}
@media(max-width:900px){
  .layout{display:block}.layout>main{padding:16px}
  .toc{position:sticky;top:0;height:auto;z-index:5;border-right:0;border-bottom:1px solid var(--line)}
  .toc-in{padding:8px;overflow-x:auto}.toc-brand,.toc-sub,.toc-progress,.toc ol>li>a small{display:none}
  .toc ol{display:flex;gap:4px}.toc ol>li>a{display:flex;align-items:center;white-space:nowrap;padding:6px 8px;font-size:13px}
  section{scroll-margin-top:60px}.concept-card{scroll-margin-top:60px}}
@media(max-width:720px){.stats,.tiles{grid-template-columns:repeat(2,1fr)}.ov-grid{grid-template-columns:1fr}
  .media{grid-template-columns:1fr}.table table{min-width:520px}.concept-card{padding:16px}
  .player video{max-width:420px;margin:auto}.hb{grid-template-columns:110px 1fr 36px}.mgroup{grid-template-columns:1fr}}
</style>"""

PAGE_JS = """<script>
document.querySelectorAll('.player').forEach(function(pl){
  var v=pl.querySelector('video'),im=pl.querySelector('img.alt-img');
  pl.querySelectorAll('.tabs button').forEach(function(b){
    b.addEventListener('click',function(){
      pl.querySelectorAll('.tabs button').forEach(function(x){x.setAttribute('aria-pressed','false')});
      b.setAttribute('aria-pressed','true');v.pause();
      if(b.dataset.src){v.style.display='';if(im)im.style.display='none';v.src=b.dataset.src;v.load();}
      else{v.style.display='none';if(im)im.style.display='';}
    });
  });
});
// scrollspy for the sticky table of contents
(function(){
  var links=[].slice.call(document.querySelectorAll('.toc a[href^="#"]'));
  var targets=links.map(function(a){return document.querySelector(a.getAttribute('href'))}).filter(Boolean);
  var bar=document.querySelector('.toc-progress i');
  function update(){
    var y=window.scrollY+120,cur=null,curSub=null;
    targets.forEach(function(t){if(t.offsetTop<=y){if(t.tagName==='SECTION')cur=t.id;else curSub=t.id;}});
    if(curSub&&cur!=='creative')curSub=null;
    links.forEach(function(a){var id=a.getAttribute('href').slice(1);a.classList.toggle('active',id===cur||id===curSub)});
    var h=document.documentElement.scrollHeight-window.innerHeight;if(bar)bar.style.width=(h>0?window.scrollY/h*100:0)+'%';
  }
  window.addEventListener('scroll',update,{passive:true});update();
})();
</script>"""


# ---------------------------------------------------------------- sections
def header(n_img: int, n_vid: int) -> str:
    return f"""<header><div class="eyebrow">DSC / FACEBOOK ADS · BẢN RÚT GỌN v1.3 · 03/12/2026</div>
<h1>Người trẻ F0: có đủ nơi học, tập, trao đổi để bắt đầu với DSC</h1>
<p class="lead">Đối thủ đang đua ưu đãi. DSC chọn nói về <b>trải nghiệm bắt đầu</b>: 3 nhóm giá trị → 5 angle, đã dựng xong ảnh + video.
Đề xuất test <b>{vnd(DAILY_BUDGET)}đ/ngày</b>, đo bằng <b>đăng ký mở tài khoản</b>, tăng ngân sách theo bậc khi CPA đạt mốc.</p>
<div class="stats">
<div><b>3 nhóm · 5 angle</b><span>G1 giá trị sử dụng · G2 giảm ngại · G3 chi phí</span></div>
<div><b>{n_img + n_vid} creative</b><span>{n_img} ảnh 4:5 + {n_vid} video 9:16 (gồm Doodle)</span></div>
<div><b>{vnd(DAILY_BUDGET)}đ/ngày</b><span>chưa chốt ngày kết thúc</span></div>
<div><b>CPA mốc ≈ 100k</b><span>Google Ads T10/2026: 99.344đ (tham chiếu)</span></div>
</div></header>"""


# ---------------------------------------------------------------- market: topic dictionary, groups, gallery
MREF = REPO / "creative_refs"  # competitor media home (brief refs C0x + market/ gallery)

# 11 topic labels from ads-crawl signals.json, grouped into 4 families so readers see what each means
TOPIC_FAMILIES = [
    {"id": "M1", "name": "Ưu đãi tiền", "desc": "Cho khách thêm tiền hoặc bớt chi phí", "topics": [
        ("Quà / tiền thưởng", "Nhận <b>thêm</b>: tiền, cổ phiếu, voucher khi mở / nạp / giao dịch", "SSI tặng 2 cổ phiếu PAN · TCBS 50 iXu"),
        ("Miễn / giảm phí", "Trả <b>ít đi</b>: phí giao dịch 0%, miễn phí một thời gian", "VPBankS “0 phí” · ACBS “phí về 0 đồng”"),
        ("Margin / lãi vay", "Lãi vay ký quỹ thấp để mua vượt số tiền đang có", "ABS margin 6,9% · SSI margin 0.0"),
        ("Giới thiệu bạn bè", "Thưởng khi rủ người khác mở tài khoản", "KIS 50K mỗi lượt giới thiệu"),
        ("Hạn ưu đãi / khẩn cấp", "Đếm ngược, “chỉ đến hết ngày…” để thúc chốt", "“Chỉ còn 1 ngày” (KIS)"),
    ]},
    {"id": "M2", "name": "Sản phẩm", "desc": "Cho khách lý do dùng nền tảng", "topics": [
        ("App / nền tảng", "Nhắc app hoặc tính năng giao dịch (bảng giá, đặt lệnh, API). <i>Gồm cả câu “tải app để nhận quà”</i>", "VNDIRECT DTRADE · HD Invest"),
        ("Tích sản / dài hạn", "Sản phẩm đầu tư định kỳ, quỹ, trái phiếu", "SSI mua cổ phiếu định kỳ · Yuanta YS Saving"),
    ]},
    {"id": "M3", "name": "Kiến thức", "desc": "Cho khách hiểu trước khi đầu tư", "topics": [
        ("Kiến thức / webinar", "Bài học, hướng dẫn, livestream, hội thảo", "Vietcap Market talk · HDS video giải thích"),
        ("Phân tích / khuyến nghị", "Nhận định thị trường, báo cáo ngành, mã tiềm năng", "HSC kết quả kinh doanh Q3"),
    ]},
    {"id": "", "name": "Lời mời & niềm tin", "desc": "Thường đi kèm, ít khi là lý do chính", "topics": [
        ("Mở tài khoản / eKYC", "Lời kêu gọi mở tài khoản — là CTA, không phải lý do chọn", "“Mở tài khoản ngay”"),
        ("Uy tín / thương hiệu", "Giải thưởng, top, thị phần, ngân hàng mẹ", "ABS “Best securities service”"),
    ]},
]

MARKET = [
    {"id": "M1", "name": "Ưu đãi tiền", "q": "“Được lợi bao nhiêu?”",
     "learn": "Một hành động → một quyền lợi, con số lớn chiếm ưu thế, CTA lặp lại (SSI, TCBS). Thứ bậc headline → thông tin phụ → điều kiện chữ nhỏ (Shinhan).",
     "avoid": "Quà, cổ phiếu tặng, 0%, margin — DSC không đua ngân sách ưu đãi.",
     "items": [
         {"v": "C01_video.mp4", "poster": "market/ssi_pan_poster.jpg", "top": 1, "co": "SSI", "t": "Tặng 2 cổ phiếu PAN khi mở tài khoản", "info": "Video 15s · chạy 180 ngày"},
         {"img": "market/2168858930704242.jpg", "top": 1, "co": "SSI", "t": "Margin 0.0 – lãi vay 0 đồng", "info": "DCO · 92 ngày"},
         {"img": "market/1520930163421650.jpg", "top": 1, "co": "TCBS", "t": "Mở tài khoản TCBS — nhận ngay 50 iXu", "info": "Ảnh đơn · 10 ngày"},
         {"img": "market/1327087812768470.jpg", "top": 1, "co": "VPBankS", "t": "Giao dịch không lo phí", "info": "DCO · 26 ngày"},
         {"img": "C04_image.jpg", "top": 0, "co": "KBSV", "t": "KB Bestie — 12 tháng miễn phí, margin 7,5%", "info": "Ảnh đơn"},
         {"img": "C03_image.jpg", "top": 0, "co": "Shinhan", "t": "0% phí giao dịch trọn đời", "info": "Ảnh đơn"},
         {"img": "market/1618720149911390.jpg", "top": 0, "co": "ACBS", "t": "Trở lại đầu tư, phí về 0 đồng", "info": "Ảnh đơn · 147 ngày"},
         {"v": "C02_video.mp4", "poster": "market/lps_3qua_poster.jpg", "top": 0, "co": "LPS", "t": "Tải 1 app, tặng 3 quà", "info": "Video 15s"},
     ]},
    {"id": "M2", "name": "Sản phẩm", "q": "“Dùng được gì?”",
     "learn": "Giao diện thật làm bằng chứng, một tính năng một thông điệp (VNDIRECT, VPBankS). Đóng gói nhiều lợi ích quanh 1 điện thoại (HD Invest).",
     "avoid": "Giao diện dày, thuật ngữ cho người đã giao dịch lâu — F0 khó hiểu.",
     "items": [
         {"img": "market/1124661943824507_p.jpg", "top": 1, "co": "VNDIRECT", "t": "DTRADE — không gian giao dịch theo góc nhìn bạn", "info": "DCO · mới 3 ngày"},
         {"img": "C05_image.jpg", "top": 1, "co": "VNDIRECT", "t": "Nắm thị trường trong tầm mắt, lệnh tiếp theo trong tầm tay", "info": "DCO · mới 3 ngày"},
         {"img": "market/1495128629177102.jpg", "top": 1, "co": "VPBankS", "t": "NEO API — kết nối dữ liệu, làm chủ giao dịch", "info": "Ảnh đơn · 24 ngày"},
         {"img": "market/1120169880846289.jpg", "top": 1, "co": "SSI", "t": "Mua cổ phiếu định kỳ — khỏi lo canh giá", "info": "Ảnh đơn · mới 2 ngày"},
         {"img": "market/29110179375301736.jpg", "top": 0, "co": "HDS", "t": "HD Invest — siêu ứng dụng đầu tư", "info": "Ảnh đơn · 14 ngày"},
         {"img": "market/1608882910546861.jpg", "top": 0, "co": "ABS", "t": "Bảng giá diện mạo mới", "info": "Ảnh đơn · 24 ngày"},
         {"img": "market/1990281145016396.jpg", "top": 0, "co": "Yuanta", "t": "YS Saving — tích sản lãi kép", "info": "Ảnh đơn · 65 ngày"},
     ]},
    {"id": "M3", "name": "Kiến thức", "q": "“Hiểu gì trước khi đầu tư?”",
     "learn": "Mở bằng một câu hỏi F0 cụ thể, chữ lớn, minh họa tình huống (HDS); người thật nói trực diện (MBS); quiz tò mò (SSI).",
     "avoid": "Chào mời mở tài khoản quá muộn (MBS ở giây 49), CTA chỉ là theo dõi (HDS) — người xem học xong rồi đi.",
     "items": [
         {"v": "market/ssi_quiz.mp4", "poster": "market/ssi_quiz_poster.jpg", "top": 1, "co": "SSI", "t": "Bạn thuộc tuýp nhà đầu tư nào? (quiz)", "info": "Video 15s · chạy 135 ngày*"},
         {"v": "market/mbs_breakout.mp4", "poster": "market/mbs_breakout_poster.jpg", "top": 1, "co": "MBS", "t": "Kiến thức F0: breakout là gì? → mở tài khoản", "info": "Video 67s · 35 ngày*"},
         {"img": "market/1837901770566742.jpg", "top": 1, "co": "Vietcap", "t": "Market talk — bắt nhịp thị trường", "info": "Ảnh đơn · 5 ngày"},
         {"img": "market/1112845761560296.jpg", "top": 1, "co": "HSC", "t": "Kết quả kinh doanh Q3/2026 theo ngành", "info": "Ảnh đơn · 8 ngày"},
         {"img": "market/29483798324591791.jpg", "top": 1, "co": "VPBankS", "t": "Hội thảo chiến lược đầu tư 2027", "info": "Ảnh đơn · mới 1 ngày"},
         {"v": "C07_video.mp4", "poster": "market/hds_von_poster.jpg", "top": 0, "co": "HDS", "t": "Cần bao nhiêu tiền để mua cổ phiếu?", "info": "Video 52s · 119 ngày*"},
         {"v": "market/hds_xanh_vo.mp4", "poster": "market/hds_xanh_vo_poster.jpg", "top": 0, "co": "HDS", "t": "Xanh vỏ, đỏ lòng: VN-Index tăng mà không lãi?", "info": "Video 43s · 144 ngày"},
     ]},
]

DECISIONS = [
    ("Quà / tiền thưởng", "Quà / tiền thưởng", "Không có chương trình quà", "no", "Không đánh",
     "Top 10 dùng nhiều nhất và giữ chạy lâu — đây là cuộc đua ngân sách của SSI, KIS, MBS, TCBS."),
    ("Miễn / giảm phí", "Miễn / giảm phí", "Phí từ 0,1% (chờ xác nhận), không phải 0%", "part", "Chỉ ở G3",
     "Không thắng được “0%”. Dùng A02 nói phí <b>rõ ràng</b> + giá trị đi kèm, làm đối chứng."),
    ("Margin / lãi vay", "Margin / lãi vay", "Có margin, nhưng F0 chưa giao dịch", "no", "Không đánh",
     "Chủ đề của nhóm nhỏ (ngoài Top 10 gấp ~3 lần Top 10), xa người mới."),
    ("App / nền tảng", "App / nền tảng", "DSC One mới, chưa là lợi thế cho F0", "no", "Để vòng sau",
     "Số cao vì nhiều quảng cáo chỉ bảo “tải app để nhận quà”. Mẫu đúng nghĩa sản phẩm ít, chủ yếu VNDIRECT."),
    ("Kiến thức / webinar", "Kiến thức / webinar", "Khóa tân thủ livestream miễn phí", "yes", "Có — làm “Học”",
     "Mẫu kiến thức vẫn được giữ chạy lâu, nhưng thường thiếu cầu nối sang mở tài khoản → DSC gắn CTA ngay."),
]


def topic_val(seg: str, label: str) -> int:
    return SNAP["segments"][seg]["signals"].get(label, 0)


def kw_val(seg: str, label: str) -> int:
    return SNAP["segments"][seg]["keywords"].get(label, 0)


def minibar(v: int, cls: str = "") -> str:
    return f"<span class='mb {cls}'><i style='width:{min(v, 100)}%'></i></span><b class=num>{v}%</b>"


def gallery_card(it: dict) -> str:
    top = it["top"]
    if "v" in it:
        v = MREF / it["v"]
        media_html = (f"<video controls playsinline preload=none poster='{img_b64(MREF / it['poster'], 540)}' "
                      f"src='{rel(v)}'></video>")
    else:
        media_html = f"<img src='{img_b64(MREF / it['img'], 640)}' alt='{esc(it['co'])} — {esc(it['t'])}'>"
    badge = "<span class='rib top'>TOP 10</span>" if top else "<span class='rib'>Ngoài Top 10</span>"
    return (f"<figure class='gc{' is-top' if top else ''}'>{badge}<div class=gm>{media_html}</div>"
            f"<figcaption><b>{esc(it['co'])}</b> · {esc(it['t'])}<small>{esc(it['info'])}</small></figcaption></figure>")


def market() -> str:
    t, seg = SNAP["totals"], SNAP["segments"]
    T, O, L = seg["top10"], seg["other"], seg["long"]
    # 1) topic dictionary with Top 10 / outside / long-running shares
    trows = ""
    for fam in TOPIC_FAMILIES:
        tag = f"<span class='tag {fam['id'].lower()}'>{fam['id']}</span> " if fam["id"] else ""
        trows += f"<tr class=fam><td colspan=5>{tag}<b>{esc(fam['name'])}</b> — {esc(fam['desc'])}</td></tr>"
        for label, meaning, ex in fam["topics"]:
            trows += (f"<tr><td><b>{esc(label)}</b><br><small>{meaning}</small><br><small class=ex>Ví dụ: {esc(ex)}</small></td>"
                      f"<td>{minibar(topic_val('top10', label), 'top')}</td><td>{minibar(topic_val('other', label))}</td>"
                      f"<td>{minibar(topic_val('long', label), 'long')}</td></tr>")
    # 2) F0 angle: Top 10 vs outside vs long-running
    krows = "".join(
        f"<tr><td><b>{esc(k['label'])}</b></td><td>{minibar(kw_val('top10', k['label']), 'top')}</td>"
        f"<td>{minibar(kw_val('other', k['label']))}</td><td>{minibar(kw_val('long', k['label']), 'long')}</td></tr>"
        for k in SNAP["keywords"])
    krows += f"<tr class=hl><td><b>Gộp cả học + tập + trao đổi</b></td><td colspan=3><b>{SNAP['all_three']} creative</b> trên cả {t['creatives']} — chưa ai làm</td></tr>"
    # 3) should DSC use this topic?
    drows = ""
    for label, key, dsc_has, cls, verdict, why in DECISIONS:
        drows += (f"<tr><td><b>{esc(label)}</b></td><td class=num>{topic_val('top10', key)}% · {topic_val('other', key)}% · {topic_val('long', key)}%</td>"
                  f"<td>{esc(dsc_has)}</td><td><span class='dv {cls}'>{esc(verdict)}</span></td><td>{why}</td></tr>")
    f0_top = max(kw_val('top10', k['label']) for k in SNAP["keywords"])
    f0_oth = max(kw_val('other', k['label']) for k in SNAP["keywords"])
    drows += (f"<tr class=hl><td><b>Người mới: học + tập mô phỏng + trao đổi</b></td><td class=num>Top 10 ≤{f0_top}% · ngoài ≤{f0_oth}% · gộp cả ba: 0</td>"
              f"<td>Đủ cả ba: khóa tân thủ, đầu tư mô phỏng, Forum/Zalo + chuyên viên</td><td><span class='dv yes'>Trục chính</span></td>"
              f"<td>Top 10 gần như bỏ trống; nhóm nhỏ mới chạm từng phần. DSC không cần ngân sách ưu đãi để nói điều này.</td></tr>")
    # 4) gallery by group
    gal = ""
    for m in MARKET:
        ntop = sum(1 for i in m["items"] if i["top"])
        gal += (f"<div class=mgroup><span class='tag {m['id'].lower()}'>{m['id']}</span><h3>{esc(m['name'])} <span class=q>{esc(m['q'])}</span></h3>"
                f"<span class=cnt>{ntop} mẫu Top 10 · {len(m['items']) - ntop} mẫu ngoài Top 10</span>"
                f"<span class=pc><b>DSC học:</b> {esc(m['learn'])}<br><b>Không lấy:</b> {esc(m['avoid'])}</span></div>"
                f"<div class=gallery>{''.join(gallery_card(i) for i in m['items'])}</div>")
    top_pages = ", ".join(p["page"].replace("Chứng khoán ", "").replace("Chứng Khoán ", "") for p in SNAP["pages"] if p["group"] == "Top 10")
    return f"""<section id="market"><h2>1. Thị trường đang nói gì với khách hàng?</h2>
<p class="verdict">Top 10 công ty chứng khoán gần như chỉ nói về ưu đãi ({T['offer_any']}% creative) và gần như không nói với người mới (≤{f0_top}%). Nhóm nhỏ hơn đã bắt đầu nói về học, cộng đồng, mô phỏng — nhưng chưa ai gộp cả ba. DSC chọn đứng ở khoảng trống đó thay vì đua quà/phí.</p>
<div class="tiles"><div><b>{t['ads']}</b><span>quảng cáo đang chạy · {t['creatives']} creative</span></div>
<div><b>{T['pages']} · {T['creatives']}</b><span>Top 10: công ty có quảng cáo · creative</span></div>
<div><b>{O['pages']} · {O['creatives']}</b><span>Ngoài Top 10: công ty · creative</span></div>
<div><b>{L['creatives']}</b><span>creative chạy ≥ 30 ngày (được giữ lại)</span></div></div>
<h3>Đối thủ nói gì? Mỗi chủ đề nghĩa là gì?</h3>
<p>11 chủ đề gom vào 4 họ. Một creative có thể chạm nhiều chủ đề. Khác nhau dễ nhầm: <b>Quà</b> = khách nhận <b>thêm</b> (tiền, cổ phiếu); <b>Miễn phí</b> = khách trả <b>ít đi</b>.</p>
<div class="table topics"><table><thead><tr><th>Chủ đề · nghĩa · ví dụ</th><th>Top 10<br><small>{T['creatives']} creative</small></th><th>Ngoài Top 10<br><small>{O['creatives']} creative</small></th><th>Mẫu chạy ≥30 ngày<br><small>{L['creatives']} creative</small></th></tr></thead><tbody>{trows}</tbody></table></div>
<div class="vs">
<article class="is-top"><span class="rib top">TOP 10</span><h4>Top 10 nói gì, chạy thế nào?</h4><ul>
<li><b>{T['offer_any']}%</b> creative có ưu đãi — chủ yếu <b>quà / cổ phiếu tặng ({topic_val('top10','Quà / tiền thưởng')}%)</b> kèm “tải app” ({topic_val('top10','App / nền tảng')}%).</li>
<li>Margin chỉ {topic_val('top10','Margin / lãi vay')}%, kiến thức {topic_val('top10','Kiến thức / webinar')}%.</li>
<li>Định dạng: DCO {T['format'].get('Dynamic (DCO)',0)}%, video {T['format'].get('Video',0)}%. Mục tiêu: cài app {T['objective'].get('Cài app',0)}%, đăng ký trên web {T['objective'].get('Lead / chuyển đổi trên web',0)}%.</li>
<li><b>Người mới gần như vắng:</b> F0 {kw_val('top10','Nói với người mới / F0')}%, khóa học {kw_val('top10','Khóa học / lớp học')}%, cộng đồng {kw_val('top10','Cộng đồng / nhóm trao đổi')}%, mô phỏng {kw_val('top10','Tập mô phỏng / giả lập')}%.</li></ul></article>
<article><span class="rib">Ngoài Top 10</span><h4>Nhóm còn lại thì sao?</h4><ul>
<li>Vẫn {O['offer_any']}% có ưu đãi nhưng nghiêng <b>margin ({topic_val('other','Margin / lãi vay')}%)</b> và <b>phí ({topic_val('other','Miễn / giảm phí')}%)</b>.</li>
<li>Nói kiến thức ({topic_val('other','Kiến thức / webinar')}%) và phân tích ({topic_val('other','Phân tích / khuyến nghị')}%) nhiều hơn Top 10.</li>
<li>Bắt đầu chạm người mới: F0 {kw_val('other','Nói với người mới / F0')}%, cộng đồng {kw_val('other','Cộng đồng / nhóm trao đổi')}%, mô phỏng {kw_val('other','Tập mô phỏng / giả lập')}% (chỉ LPS).</li>
<li>Định dạng: ảnh đơn {O['format'].get('Ảnh đơn',0)}%, video {O['format'].get('Video',0)}%.</li></ul></article></div>
<h3>Góc người mới: ai đang làm?</h3>
<div class="table"><table><thead><tr><th>Nội dung cho người mới</th><th>Top 10</th><th>Ngoài Top 10</th><th>Mẫu chạy ≥30 ngày</th></tr></thead><tbody>{krows}</tbody></table></div>
<h3>DSC có nên đánh chủ đề này không?</h3>
<div class="table"><table><thead><tr><th>Chủ đề</th><th>Top 10 · ngoài · ≥30 ngày</th><th>DSC có gì</th><th>Quyết định</th><th>Vì sao</th></tr></thead><tbody>{drows}</tbody></table></div>
<p class="muted">Nguồn: crawl Facebook Ad Library 22/11/2026 ({t['pages_tracked']} trang). Top 10 = 10 công ty chứng khoán lớn trong danh sách theo dõi ({esc(top_pages)}; VPS, Mirae không chạy quảng cáo lúc crawl). Tỷ lệ tính theo creative, không theo số quảng cáo (LPS 345 quảng cáo / 30 creative). Chủ đề do công cụ crawl gắn bằng từ khóa; nhóm “người mới” dò từ khóa trong tiêu đề + nội dung — là ước lượng. “Chạy ≥30 ngày” là dấu hiệu được giữ lại, không phải bằng chứng hiệu quả.</p>
<h3>Mẫu thật theo 3 nhóm</h3>
<p>Khung <span class="rib top inline">TOP 10</span> = công ty trong Top 10. Video bấm để xem. Dấu * = số ngày tính tại 29/10/2026, còn lại tại 22/11/2026.</p>
{gal}
<details><summary>Ai đang chạy nhiều creative nhất?</summary>
<div class="table"><table><thead><tr><th>Công ty</th><th>Nhóm</th><th class=c>Creative</th><th class=c>Quảng cáo</th><th class=c>% video</th><th class=c>Mới 14 ngày</th><th>Mục tiêu chính</th></tr></thead><tbody>
{''.join(f"<tr><td>{esc(p['page'])}</td><td>{'Top 10' if p['group'] == 'Top 10' else 'Ngoài'}</td><td class='c num'>{p['creatives']}</td><td class='c num'>{p['ads']}</td><td class='c num'>{p['video_pct']}%</td><td class='c num'>{p['new_14d']}</td><td>{esc(p['objective'])}</td></tr>" for p in SNAP['pages'][:12])}
</tbody></table></div></details>
</section>"""


MARKET_CSS = """<style>
.topics td{vertical-align:middle}.topics small{color:var(--ink-muted)}.topics small.ex{color:#1d4130}
tr.fam td{background:#272d2b;color:white;font-size:13px;padding:8px 12px}tr.fam .tag{background:#2ad03d;color:#272d2b}
.mb{display:inline-block;width:90px;height:10px;background:#e3e6e5;border-radius:2px;margin-right:8px;vertical-align:middle}
.mb i{display:block;height:10px;background:#b3b9b7;border-radius:2px}.mb.top i{background:#272d2b}.mb.long i{background:#1bbe72}
tr.hl td{background:#eafff4}
.vs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin:20px 0}
.vs article{position:relative;padding:28px 20px 16px;background:#f3f4f4;border:1px solid #d7dcda;border-radius:10px}
.vs article.is-top{border:3px solid #272d2b;box-shadow:4px 4px 0 #2ad03d}
.vs h4{margin:0 0 6px;color:var(--ink);font-size:16px}.vs ul{margin:0;padding-left:18px}.vs li{margin:6px 0;font-size:14px}
.rib{position:absolute;top:-1px;left:16px;font-size:11px;font-weight:700;padding:3px 10px;border-radius:0 0 6px 6px;background:#d7dcda;color:#272d2b;letter-spacing:.04em}
.rib.top{background:#272d2b;color:#2ad03d}.rib.inline{position:static;border-radius:4px}
.dv{display:inline-block;font-size:12px;font-weight:700;padding:3px 10px;border-radius:99px;white-space:nowrap}
.dv.yes{background:#2ad03d;color:#272d2b}.dv.part{background:#fff1d6;color:#5c4210}.dv.no{background:#eceeed;color:#5b6260}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px;margin:12px 0 8px}
.gc{position:relative;margin:0;padding:22px 10px 10px;background:#f3f4f4;border:1px solid #d7dcda;border-radius:10px}
.gc.is-top{border:3px solid #272d2b;box-shadow:4px 4px 0 #2ad03d;background:white}
.gm{height:360px;background:#272d2b;border-radius:6px;overflow:hidden;display:flex;align-items:center;justify-content:center}
.gm img,.gm video{width:100%;height:100%;object-fit:contain;display:block}
.gc figcaption{font-size:13px;margin-top:8px;line-height:1.4}.gc figcaption small{display:block;color:var(--ink-muted);font-size:12px}
@media(max-width:900px){.vs{grid-template-columns:minmax(0,1fr)}}
@media(max-width:720px){.gallery{grid-template-columns:repeat(2,minmax(0,1fr))}.gm{height:280px}}
</style>"""


def direction() -> str:
    blocks = ""
    for g in GROUPS:
        rows = ""
        for c in g["angles"]:
            a = ANGLES[c]
            extra = " <span class='tag doodle'>+ Doodle</span>" if a.get("doodle") else ""
            rows += (f"<tr><td><a href='#concept-{c}'><b>{c}</b></a>{extra}<br><small>{esc(a['name'])}</small></td>"
                     f"<td>“{esc(a['hook'])}”</td><td>{chips(a['benefits'])}</td><td class=num>{a['funnel']}</td></tr>")
        blocks += f"""<div class="vgroup {g['id'].lower()}">{gtag(g['id'])}<h3>{esc(g['name'])}</h3>
<p class="value">{esc(g['value'])}</p>
<div class="meta"><span>Câu hỏi test</span><span>{esc(g['question'])}</span><span>Học từ</span><span>{esc(g['ref'])}</span></div>
<div class="table"><table><thead><tr><th>Angle</th><th>Hook</th><th>Lợi ích nói tới</th><th>Funnel</th></tr></thead><tbody>{rows}</tbody></table></div></div>"""
    return f"""<section id="direction"><h2>2. Nhóm giá trị → angle</h2>
<p class="verdict">Khách: người trẻ 22–35 tuổi, mới tìm hiểu, chưa có tài khoản DSC. Thông điệp chung “Bắt đầu đầu tư chứng khoán cùng DSC — có đủ học, tập, trao đổi” tách thành 3 nhóm giá trị; mỗi nhóm bổ ra các angle để test.</p>
{blocks}
<p class="muted">Học = khóa tân thủ miễn phí · Tập = đầu tư mô phỏng · Trao đổi = cập nhật thị trường cùng chuyên viên phân tích trên DSC Forum/Zalo · Thủ tục = đăng ký online trên điện thoại · Phí = phí giao dịch từ 0,1%. A01 (thủ tục) đã bỏ 03/12 nên G3 còn 1 angle, dùng làm đối chứng.</p>
<details><summary>Nội lực dùng làm bằng chứng · điều kiện để nội dung khớp khả năng phục vụ</summary><ul>
<li><b>Học:</b> khóa tân thủ livestream (trang khóa 02/12/2026: 4 buổi, 20h–21h, miễn phí). Không nói phải mở tài khoản mới được học.</li>
<li><b>Tập:</b> đầu tư mô phỏng — gọi đúng tên này.</li>
<li><b>Trao đổi:</b> DSC Forum + Zalo, chuyên viên phân tích cập nhật thị trường. Không hứa tư vấn 1:1, phản hồi tức thì hay khuyến nghị mã.</li>
<li>Chưa dùng: quà, margin/lãi vay, hứa lợi nhuận, angle chọn mã.</li></ul></details>
</section>"""


def concept_card(code: str, g: str, m: dict) -> str:
    a = ANGLES[code]
    rows, beat = narration(a)
    tabs = ""
    if m["doodle"]:
        tabs += (f"<button type=button class=doodle data-src='{rel(m['doodle'])}' aria-pressed='false'>"
                 f"Doodle · {sec(duration(m['doodle']))}</button>")
    tabs += "".join(
        f"<button type=button data-src='{rel(v)}' aria-pressed='{'true' if i == 0 else 'false'}'>{lbl}</button>"
        for i, (_, lbl, v) in enumerate(m["vids"]))
    nar = "".join(f"<tr><td class=num>{esc(t)}</td><td>{esc(line)}</td></tr>" for t, line in rows)
    note = " Tab <b>Doodle</b>: cùng lời đọc, vẽ kiểu hoạt hình cho sinh viên." if m["doodle"] else ""
    return f"""<article class="concept-card" id="concept-{code}">
{gtag(g)}<h3>{code} · {esc(a['name'])}</h3><p class="hook">“{esc(a['hook'])}”</p>
<div class="card-info"><dl><dt>Khách</dt><dd>{esc(a['who'])} · {a['funnel']}</dd><dt>Lợi ích</dt><dd>{chips(a['benefits'])}</dd></dl>
<dl><dt>Ý tưởng</dt><dd>{esc(a['idea'])}</dd><dt>Video</dt><dd>{sec(m['dur'])} · giọng Leda · nhạc Happy Times · {beat}</dd></dl></div>
<div class="media"><figure><img src="{img_b64(m['img'], 1000)}" alt="Ảnh quảng cáo 4:5 {code}" loading="lazy">
<figcaption>Ảnh 4:5 · <a href="{rel(m['img'])}">bản gốc 1080×1350</a></figcaption></figure>
<figure class="player"><div class="tabs">{tabs}</div>
<video controls playsinline preload="none" poster="{poster_b64(m['vids'][0][2])}" src="{rel(m['vids'][0][2])}"></video>
<figcaption>Video 9:16 · bấm tab để đổi bản.{note}</figcaption></figure></div>
<details><summary>Lời đọc theo giây</summary><table>{nar}</table></details>
</article>"""


def creative() -> tuple[str, int, int]:
    overview_rows, body, durs = "", "", []
    n_img = n_vid = 0
    for g in GROUPS:
        body += f"<div class='group-head'>{gtag(g['id'])}<b>{esc(g['name'])}</b><span>{esc(g['value'])}</span></div>"
        for code in g["angles"]:
            a = ANGLES[code]
            m = media(code)
            n_img += 1
            n_vid += len(m["vids"]) + (1 if m["doodle"] else 0)
            durs.append(m["dur"])
            _, beat = narration(a)
            dd = " <span class='tag doodle'>+ Doodle</span>" if m["doodle"] else ""
            overview_rows += (f"<tr><td>{gtag(g['id'])} <a href='#concept-{code}'><b>{code}</b></a>{dd}</td><td>{esc(a['hook'])}</td>"
                              f"<td class=num>{sec(m['dur'])}</td><td class=num>{beat.split(' ')[0]}</td>"
                              f"<td class=c><span class=yes>✓ ✓ ✓ ✓</span></td></tr>")
            body += concept_card(code, g["id"], m)
    html_out = f"""<section id="creative"><h2>3. Creative đã dựng</h2>
<p class="verdict">Đủ 5 angle × 4 bản (ảnh, video có giọng, video chỉ nhạc, B-roll + giọng); A06 thêm bản Doodle. Video dài {min(durs):.0f}–{max(durs):.0f} giây, mọi câu đọc rơi đúng phách nhạc.</p>
<div class="table"><table><thead><tr><th>Angle</th><th>Hook (3 giây đầu)</th><th>Dài</th><th>Vào phách</th><th class=c>Ảnh · Giọng · Nhạc · B-roll</th></tr></thead><tbody>{overview_rows}</tbody></table></div>
<p class="muted">Chung cho mọi bản: brand v1.0, Plus Jakarta Sans, CTA “Mở tài khoản chứng khoán DSC” về /mo-tai-khoan, nhãn “Demo ý tưởng · chưa duyệt chạy”. Video cần mở qua thư mục chiến dịch (đường dẫn tương đối tới <code>video/demo-a06-a04/ads/</code>).</p>
{body}
</section>"""
    return html_out, n_img, n_vid


def test_plan() -> str:
    head = "".join(f"<th class=c>CPA {c // 1000}k</th>" for c in CPA_SCENARIOS)
    rows = ""
    for day in CHECK_DAYS:
        spend = DAILY_BUDGET * day
        cells = "".join(f"<td class='c num'>~{round(spend / c)}</td>" for c in CPA_SCENARIOS)
        per = f"{spend / 100_000 / 5:.1f}".replace(".", ",")
        rows += f"<tr><td>Ngày {day}</td><td class=num>{trieu(spend)}</td>{cells}<td class='c num'>~{per}</td></tr>"
    return f"""<section id="test"><h2>4. Test với {vnd(DAILY_BUDGET)}đ/ngày như thế nào?</h2>
<p class="verdict">Ở mức này 2 tuần chỉ có khoảng 14 đăng ký → chưa đủ để xếp hạng CPA từng angle. Vì vậy: gom 5 video vào 1 nhóm quảng cáo, loại sớm bằng chỉ số xem/click, xét CPA ở cấp tổng.</p>
<div class="table"><table><thead><tr><th>Mốc</th><th>Đã chi</th>{head}<th class=c>Đăng ký / angle @100k</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="muted">Giả định {vnd(DAILY_BUDGET)}đ/ngày là tổng cho cả chiến dịch (nếu là mỗi angle thì nhân 5). CPA 100k lấy từ Google Ads T10/2026 (99.344đ; PMax 70.019đ, Search ~123k) — chỉ là mốc tham chiếu, chưa phải benchmark Facebook. Meta thường dồn chi vào 1–2 quảng cáo nên số đăng ký mỗi angle không chia đều.</p>
<h3>Cấu trúc đề xuất</h3>
<div class="table"><table><thead><tr><th>Hạng mục</th><th>Thiết lập</th><th>Lý do</th></tr></thead><tbody>
<tr><td>Chiến dịch</td><td>1 chiến dịch, mục tiêu đăng ký (sự kiện mở tài khoản đã gán nguồn)</td><td>Ngân sách nhỏ, không chia mỏng</td></tr>
<tr><td>Nhóm quảng cáo</td><td>1 nhóm, đối tượng rộng 22–35 tuổi, Việt Nam; loại người đã có tài khoản nếu có dữ liệu</td><td>Để thuật toán tự tìm người; F0 thể hiện qua nội dung</td></tr>
<tr><td>Quảng cáo</td><td>5 video <b>bản có giọng</b> (A06, A11, A04, A05, A02)</td><td>Một format để so nội dung, không so format</td></tr>
<tr><td>A06 Doodle</td><td>Thêm làm quảng cáo thứ 6 nếu muốn thử nhóm sinh viên</td><td>Cùng lời A06, khác cách vẽ → biết style nào giữ người xem tốt hơn</td></tr>
<tr><td>Dự phòng</td><td>Bản chỉ nhạc, B-roll, ảnh 4:5</td><td>Thay khi quảng cáo mệt hoặc khi tăng ngân sách</td></tr>
</tbody></table></div>
<h3>Mốc kiểm tra và quyết định</h3>
<div class="table checkpoint"><table><thead><tr><th>Khi nào</th><th>Xem gì</th><th>Quyết định</th></tr></thead><tbody>
<tr><td>Ngày 3 · ~300k</td><td>Sự kiện đăng ký có về backend không; quảng cáo nào chưa được phân phối</td><td>0 sự kiện → dừng, sửa tracking/landing trước khi đánh giá creative</td></tr>
<tr><td>Ngày 7 · ~700k</td><td>Tỷ lệ xem 3 giây, tỷ lệ xem hết, CTR link, chi phí/lượt vào trang</td><td>Tắt 1 quảng cáo kém nhất rõ rệt trên cả 2 chỉ số xem; thay bằng bản B-roll của angle tốt nhất</td></tr>
<tr><td>Ngày 14 · ~1,4tr</td><td>CPA tổng và số đăng ký (sau đối soát 48 giờ)</td><td>≤100k và ≥10 đăng ký → tăng bậc 1 · 100–150k → giữ, thay creative yếu · &gt;150k → kiểm landing/form trước</td></tr>
<tr><td>Ngày 30 · ~3tr</td><td>CPA tổng, đăng ký theo angle, tỷ lệ eKYC</td><td>Chọn 2 angle dẫn đầu làm trục; quyết định mức ngân sách tháng sau</td></tr>
</tbody></table></div>
<div class="scale"><span style="flex:2">Bậc 0 · 100k/ngày</span><span class="next" style="flex:3">Bậc 1 · 150k/ngày</span><span class="later" style="flex:4">Bậc 2 · 200k/ngày</span><span class="later" style="flex:5">Bậc 3 · 250k+</span></div>
<p class="muted">Mỗi lần tăng khoảng 30–50%, cách nhau ít nhất 3–4 ngày và chỉ khi CPA tổng vẫn ≤ mốc — đây là thực hành phổ biến để không làm Meta học lại từ đầu, media buyer xác nhận trước khi áp dụng. Lượt xem/CTR chỉ dùng tìm lỗi truyền đạt, không thay số đăng ký để chọn angle thắng. Các ngưỡng là đề xuất vận hành, không bảo đảm ý nghĩa thống kê.</p>
</section>"""


def claims() -> str:
    items = [
        ("“Miễn phí mở tài khoản”", "A04 ảnh · A11, A05, A02 lời đọc", "Sản phẩm DSC", "wait", "Chờ xác nhận", "brand-facts chưa có fact này ở trạng thái đã xác minh"),
        ("“Phí giao dịch từ 0,1% … từ 10 nghìn đồng”, biểu phí 20/08/2025", "A02 ảnh + lời đọc", "Sản phẩm + pháp chế", "wait", "Chờ xác nhận", "Đối chiếu dsc.com.vn/bieu-phi, đúng nhóm khách"),
        ("“An toàn, nhanh chóng”", "A04 ảnh V07", "Pháp chế", "fix", "Cần sửa ảnh", "Brief cấm hứa tốc độ; kịch bản V05 đã yêu cầu bỏ"),
        ("Chuyên viên phân tích tham gia Forum/Zalo, cập nhật “liên tục”", "A06 (cả Doodle), A05, A02", "DSC xác nhận", "wait", "Chờ xác nhận", "Nếu chưa có cập nhật trong phiên → đổi “hằng ngày”"),
        ("“Có ngay” chỗ học sau khi mở · “Học có thầy”", "A06 Doodle", "Sản phẩm DSC", "wait", "Chờ xác nhận", "Khóa tân thủ có người giảng, truy cập được ngay sau khi mở"),
        ("Nhân vật vẽ bằng AI", "A06 Doodle", "Marketing + pháp chế", "wait", "Cân nhắc", "Có thể cần nhãn “có sử dụng AI” khi chạy thật"),
        ("Tên khóa tân thủ, link DSC Forum / Zalo", "Mọi angle", "Sản phẩm DSC", "wait", "Chờ cung cấp", "Chưa gắn link/QR"),
        ("Câu điều kiện dưới CTA", "A06, A04", "Pháp chế", "wait", "Chờ duyệt", "Do agent đề xuất"),
        ("License nhạc, SFX, B-roll Mixkit", "Tất cả video; nặng nhất bản B-roll", "Marketing", "fix", "Phải xử lý", "Bản free 720p ghi “personal use only” → mua license hoặc thay Pexels + nhạc khác"),
        ("Logo DSC độ phân giải cao", "Tất cả", "Brand", "wait", "Chờ cung cấp", "File hiện tại 93×33px"),
    ]
    rows = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td><td><span class='tag {d}'>{esc(e)}</span></td><td>{esc(f)}</td></tr>"
                   for a, b, c, d, e, f in items)
    n_fix = sum(1 for i in items if i[3] == "fix")
    return f"""<section id="claims"><h2>5. Cần duyệt trước khi bật quảng cáo</h2>
<p class="verdict">{len(items)} điểm, trong đó {n_fix} điểm phải sửa/xử lý (ảnh A04, license Mixkit). Còn lại là xác nhận thông tin sản phẩm.</p>
<div class="table"><table><thead><tr><th>Claim / tài nguyên</th><th>Xuất hiện ở</th><th>Ai duyệt</th><th>Trạng thái</th><th>Ghi chú</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>"""


def decision() -> str:
    return f"""<section id="decision"><h2>6. Quản lý cần chốt</h2>
<div class="grid">
<article><b>Hướng sáng tạo</b><p>Duyệt 3 nhóm giá trị và 5 angle (A01 đã bỏ) làm bộ test đầu? Có chạy thêm A06 Doodle? <b>Có / Không</b></p></article>
<article><b>Ngân sách</b><p>{vnd(DAILY_BUDGET)}đ/ngày tổng, tăng theo bậc khi CPA ≤100k sau ≥10 đăng ký? <b>Có / Không</b></p></article>
<article><b>Điều kiện bật</b><p>Đo được đăng ký backend, các điểm ở mục 5 đã xử lý, có người theo dõi hằng ngày? <b>Đủ / Chưa</b></p></article>
</div>
<p><a href="video/DSC_Creative_Demo_Brief.md">Brief creative</a> · <a href="video/demo-a06-a04/SCRIPTS_V05.md">Kịch bản V05</a> ·
<a href="brief.md">Brief chiến dịch</a></p></section>"""


def main() -> None:
    style = old_style()
    creative_html, n_img, n_vid = creative()
    meta = sections_meta(n_img, n_vid)
    body = (header(n_img, n_vid) + overview(meta) + market() + direction() + creative_html
            + test_plan() + claims() + decision())
    page = f"""<!doctype html><html lang="vi" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>DSC · Kế hoạch Facebook Ads rút gọn v1.3</title>
{style}{EXTRA_CSS}{MARKET_CSS}</head><body><div class="layout">{toc(meta)}<main>
{body}
<footer>DSC · Bản rút gọn v1.3 · 03/12/2026 · Demo ý tưởng, chưa duyệt chạy, chưa tạo quảng cáo trên nền tảng. Kết quả là ước tính theo giả định CPA.</footer>
</main></div><a class="to-top" href="#overview">↑ Tổng quan</a>{PAGE_JS}</body></html>"""
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB) · media: {n_img} ảnh, {n_vid} video")


if __name__ == "__main__":
    main()
