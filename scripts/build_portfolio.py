#!/usr/bin/env python3
"""Portfolio page: one card per project, read from projects/<slug>/knowledge/0-dashboard/status.json.

Usage:
    python scripts/build_portfolio.py            # -> portfolio/index.html (no network, no writes in projects/)
    python scripts/build_content_index.py --all  # rebuild every project's dashboard, then this page

A project without status.json yet shows as "chưa dựng dashboard" (run build_content_index.py for it).
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS_DIR = ROOT / "projects"
OUT = ROOT / "portfolio" / "index.html"
ACTIVE_FILE = ROOT / ".active-project"


def collect() -> list[dict]:
    active = ACTIVE_FILE.read_text(encoding="utf-8").strip() if ACTIVE_FILE.exists() else ""
    cards = []
    for pj in sorted(PROJECTS_DIR.glob("*/project.json")):
        root = pj.parent
        try:
            cfg = json.loads(pj.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cfg = {}
        status_f = root / "knowledge/0-dashboard/status.json"
        try:
            st = json.loads(status_f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            st = {}
        stats = st.get("stats", {})
        counts = st.get("activity_counts", {})
        seo = next((c for c in st.get("channels", []) if c.get("domain") == "seo"), {})
        live = next((v for k, v in seo.get("metrics", []) if k == "Live"), None)
        last = max((c.get("last") or "" for c in counts.values()), default="")
        cards.append({
            "slug": root.name, "name": cfg.get("name", root.name), "host": cfg.get("host", ""),
            "industry": cfg.get("industry", ""), "packs": cfg.get("packs", []), "active": root.name == active,
            "has_dashboard": bool(st), "generated_at": st.get("generated_at", ""),
            "approvals": stats.get("approvals", 0), "in_progress": stats.get("in_progress", 0),
            "channel_pending": stats.get("channel_pending", 0), "competitor_new": stats.get("competitor_new", 0),
            "live": live, "d7": sum(c.get("d7", 0) for c in counts.values()),
            "d30": sum(c.get("d30", 0) for c in counts.values()), "last": last[:16].replace("T", " "),
            "channels": [{"label": c.get("label"), "d7": c.get("d7", 0)} for c in st.get("channels", []) if c.get("d7")],
            "href": f"../projects/{root.name}/knowledge/0-dashboard/index.html",
        })
    return cards


def card_html(c: dict) -> str:
    e = html.escape
    badge = '<span class="badge">đang chọn</span>' if c["active"] else ""
    if not c["has_dashboard"]:
        body = f'<p class="muted">Chưa dựng dashboard — <code>MKT_PROJECT={e(c["slug"])} python scripts/build_content_index.py</code></p>'
    else:
        kpi = [("Chờ duyệt bài", c["approvals"]), ("Chờ duyệt kênh", c["channel_pending"]),
               ("Đang làm", c["in_progress"]), ("Bài live", "–" if c["live"] is None else c["live"])]
        body = '<dl class="kpi">' + "".join(
            f'<div class="{"warn" if k.startswith("Chờ") and v else ""}"><dt>{e(k)}</dt><dd>{e(str(v))}</dd></div>'
            for k, v in kpi) + "</dl>"
        ch = " · ".join(f'{e(x["label"] or "")} {x["d7"]}' for x in c["channels"]) or "không có hoạt động"
        body += (f'<p class="muted">7 ngày: {c["d7"]} việc ({ch}) · 30 ngày: {c["d30"]}</p>'
                 f'<p class="muted">Hoạt động gần nhất {e(c["last"] or "–")} · dashboard dựng {e(c["generated_at"][:16].replace("T", " "))}</p>'
                 f'<a class="open" href="{e(c["href"])}">Mở dashboard →</a>')
    packs = ", ".join(c["packs"]) or "không pack"
    return (f'<article class="card{" active" if c["active"] else ""}"><header><h2>{e(c["name"])}</h2>{badge}</header>'
            f'<p class="muted"><code>{e(c["slug"])}</code> · {e(c["host"])} · {e(c["industry"])} · {e(packs)}</p>{body}</article>')


def build() -> Path:
    cards = collect()
    total = {k: sum(c[k] for c in cards if c["has_dashboard"]) for k in ("approvals", "channel_pending", "d7")}
    page = f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Portfolio project</title>
<style>
:root{{--bg:#f6f7f9;--card:#fff;--ink:#1b1f24;--muted:#5d6670;--line:#dde1e6;--accent:#2f5d8a;--warn:#9a5b00}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--card:#1d2125;--ink:#e8eaed;--muted:#9aa3ad;--line:#30363d;--accent:#8ab4e0;--warn:#e0a84a}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:32px 16px}}h1{{margin:0 0 4px;font-size:24px}}
.muted{{color:var(--muted);margin:4px 0}}code{{font-size:13px}}
.sum{{display:flex;gap:24px;flex-wrap:wrap;margin:16px 0 24px}}.sum b{{font-size:22px;display:block}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px}}.card.active{{border-color:var(--accent)}}
.card header{{display:flex;justify-content:space-between;align-items:center;gap:8px}}.card h2{{font-size:17px;margin:0}}
.badge{{font-size:12px;color:var(--accent);border:1px solid var(--accent);border-radius:99px;padding:1px 8px}}
.kpi{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0}}.kpi div{{border:1px solid var(--line);border-radius:8px;padding:6px 8px}}
.kpi dt{{font-size:12px;color:var(--muted)}}.kpi dd{{margin:0;font-size:18px;font-weight:600}}.kpi .warn dd{{color:var(--warn)}}
.open{{color:var(--accent);font-weight:600;text-decoration:none}}
@media (max-width:480px){{.kpi{{grid-template-columns:repeat(2,1fr)}}}}
</style></head><body><main>
<h1>Portfolio project</h1>
<p class="muted">{len(cards)} project · sinh {datetime.now().strftime("%Y-%m-%d %H:%M")} bởi <code>scripts/build_portfolio.py</code> · đổi project: <code>python scripts/project.py use &lt;slug&gt;</code></p>
<div class="sum"><div><b>{total["approvals"]}</b>bài chờ duyệt</div><div><b>{total["channel_pending"]}</b>bản nháp kênh chờ duyệt</div><div><b>{total["d7"]}</b>việc 7 ngày qua</div></div>
<section class="grid">{"".join(card_html(c) for c in cards) or '<p>Chưa có project. <code>python scripts/project.py new …</code></p>'}</section>
</main></body></html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    return OUT


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    out = build()
    print(f"Portfolio: {out.relative_to(ROOT)} ({len(collect())} project)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
