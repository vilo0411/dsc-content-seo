"""Build the local searchable catalog of CMS exports and audit artifacts, then the work dashboard (index.html).

Usage:
    python scripts/build_content_index.py                 # active project (+ portfolio/index.html)
    python scripts/build_content_index.py --project <slug>
    python scripts/build_content_index.py --all           # every project, then the portfolio page
"""
import sys
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PROOT  # noqa: E402  (active project root)
BASE = PROOT / 'knowledge/3-seo/content'
OUT = PROOT / 'knowledge/0-dashboard' / 'cms.html'


def build():
    rows = []
    for folder, kind in [('4-cms', 'CMS'), ('audits', 'Audit')]:
        for path in sorted((BASE / folder).rglob('*')):
            if not path.is_file() or path.name == 'README.md':
                continue
            relative = path.relative_to(BASE).as_posix()
            rows.append({'kind': kind, 'name': path.name,
                         'path': relative, 'href': '../3-seo/content/' + relative,
                         'group': path.parent.relative_to(BASE).as_posix()})
    data = json.dumps(rows, ensure_ascii=False).replace('<', '\\u003c')
    page = '''<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tra cứu HTML CMS và audit</title>
<style>body{font:16px system-ui;max-width:1200px;margin:40px auto;padding:0 20px;color:#172b4d}input,select{font:inherit;padding:10px;margin:0 8px 16px 0}input{width:min(600px,80%)}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px;border-bottom:1px solid #ddd;overflow-wrap:anywhere}a{color:#0758ab}small{color:#526278}tr[hidden]{display:none}</style>
<h1>Tra cứu HTML CMS và audit</h1>
<p><a href="index.html">Bảng điều hành: internal link, stale, audit và tiến độ</a></p>
<p><b>CMS:</b> HTML thân bài để dán vào CMS. <b>Audit:</b> báo cáo, bản xem trước, so sánh và dữ liệu kiểm tra.</p>
<input id="query" type="search" aria-label="Tìm tài liệu" placeholder="Tìm slug, tên file, đợt audit…">
<select id="kind" aria-label="Loại tài liệu"><option value="">Tất cả</option><option>CMS</option><option>Audit</option></select>
<p id="count" aria-live="polite"></p><table><thead><tr><th>Loại</th><th>Tài liệu</th><th>Thư mục / phiên bản</th></tr></thead><tbody id="rows"></tbody></table>
<script>
const data=DATA;
const normalize=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/đ/g,'d').toLowerCase();
const tbody=document.getElementById('rows'),query=document.getElementById('query'),kind=document.getElementById('kind');
function render(){
 tbody.replaceChildren();
 const terms=normalize(query.value).split(/\\s+/).filter(Boolean);
 const matches=data.filter(r=>(!kind.value||r.kind===kind.value)&&terms.every(t=>normalize(r.path).includes(t)));
 for(const r of matches){const tr=document.createElement('tr');
 const type=document.createElement('td');type.textContent=r.kind;
 const name=document.createElement('td'),a=document.createElement('a');a.href=r.href;a.textContent=r.name;name.append(a);
 const group=document.createElement('td');group.textContent=r.group;tr.append(type,name,group);tbody.append(tr);}
 document.getElementById('count').textContent=matches.length+' / '+data.length+' tài liệu';
}
query.addEventListener('input',render);kind.addEventListener('change',render);render();
</script></html>'''.replace('DATA', data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding='utf-8')
    print(f'Indexed {len(rows)} artifacts: {OUT}')
    from build_work_dashboard import build as build_dashboard
    build_dashboard()
    return rows


def _run_for(slug: str) -> int:
    """The project is resolved at import time (_common), so another project runs in a child process."""
    import os
    import subprocess
    env = dict(os.environ, MKT_PROJECT=slug, MKT_NO_PORTFOLIO="1")
    return subprocess.run([sys.executable, str(Path(__file__).resolve())], env=env).returncode


if __name__ == '__main__':
    import argparse
    import os
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project', help='slug in projects/ (default: active project)')
    ap.add_argument('--all', action='store_true', help='rebuild every project, then the portfolio')
    ap.add_argument('--no-portfolio', action='store_true', help=argparse.SUPPRESS)
    ap.add_argument('--html', action='store_true',
                    help='also rebuild the read-only HTML reader (studio-html) for review on machines without Studio')
    a = ap.parse_args()
    from _common import PROJECT, list_projects
    if a.all or (a.project and a.project != PROJECT):
        rc = 0
        for slug in (list_projects() if a.all else [a.project]):
            print(f'── {slug}')
            rc |= _run_for(slug)
    else:
        build()
        rc = 0
        if a.html and PROJECT:
            import subprocess
            # Gate review copy for the office machine: same export as Studio's "Xuất bản HTML mới".
            rc = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'studio_export.py'),
                                 '--project', PROJECT]).returncode
    if not a.no_portfolio and list_projects() and not os.environ.get('MKT_NO_PORTFOLIO'):
        from build_portfolio import build as build_portfolio
        print(f'Portfolio: {build_portfolio()}')
    sys.exit(rc)
