#!/usr/bin/env python3
"""pagespeed: đo PageSpeed Insights (mobile) N lượt, lấy trung vị, chấm Core Web Vitals, liệt kê việc nên sửa.

Chỉ chạy cho project TỰ SỞ HỮU code site (có khối `site` trong project.json). Project chỉ có CMS
(vd. dsc) → bỏ qua, vì workspace không sửa được trang; dùng --force nếu vẫn muốn đo để gửi đội web.
Script chỉ ĐO và ĐỀ XUẤT. Sửa code site do user quyết (AGENTS.md §2.8: không sửa code repo site).

Lệnh:
  python3 scripts/pagespeed.py                         # trang chủ + hub nội dung + 2 bài mẫu từ sitemap
  python3 scripts/pagespeed.py --url <URL> [--url …]   # URL cụ thể
  python3 scripts/pagespeed.py --runs 3 --strategy mobile|desktop
Env PAGESPEED_API_KEY (tuỳ chọn): không có key thì dùng quota chung, hay hết (HTTP 429).
Hết quota hoặc --local → chạy Lighthouse trên máy (npx lighthouse + Chrome): chỉ có số lab, không có CrUX,
và phụ thuộc máy/mạng — so sánh giữa các lần đo trên cùng máy, đừng so với số PSI.
Đầu ra: projects/<p>/knowledge/3-seo/content/audits/pagespeed-YYYY-MM-DD.md (+ .json).
Ngưỡng CWV (Google): LCP ≤ 2,5 s · INP ≤ 200 ms · CLS ≤ 0,1. Lab không đo INP → dùng TBT ≤ 200 ms làm đại diện.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import shutil
import statistics
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CFG, CONTENT_PATH, HOST, PROJECT, PROOT, setup_utf8  # noqa: E402

API = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
LAB = {  # audit id -> (label, unit, good threshold)
    "largest-contentful-paint": ("LCP", "ms", 2500),
    "total-blocking-time": ("TBT", "ms", 200),
    "cumulative-layout-shift": ("CLS", "", 0.1),
    "first-contentful-paint": ("FCP", "ms", 1800),
    "speed-index": ("SI", "ms", 3400),
}
FIELD = {  # CrUX metric -> (label, good threshold; CLS is reported x100)
    "LARGEST_CONTENTFUL_PAINT_MS": ("LCP", 2500),
    "INTERACTION_TO_NEXT_PAINT": ("INP", 200),
    "CUMULATIVE_LAYOUT_SHIFT_SCORE": ("CLS", 10),
}
DIAG = ("total-byte-weight", "unused-javascript", "render-blocking-resources", "uses-optimized-images",
        "modern-image-formats", "offscreen-images", "unsized-images", "uses-text-compression",
        "largest-contentful-paint-element", "lcp-lazy-loaded", "bootup-time", "mainthread-work-breakdown")


def ssl_ctx() -> ssl.SSLContext:
    try:  # python.org builds on macOS ship without a CA bundle
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def fetch(url: str, strategy: str) -> dict:
    q = {"url": url, "strategy": strategy, "category": "performance"}
    if os.environ.get("PAGESPEED_API_KEY"):
        q["key"] = os.environ["PAGESPEED_API_KEY"]
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "mkt-workspace-pagespeed"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120, context=ssl_ctx()) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            raise
    raise RuntimeError("unreachable")


LH_PKG = "lighthouse@12.6.1"


def fetch_local(url: str, strategy: str) -> dict:
    """Run Lighthouse locally; wrap its LHR like the PSI response (no loadingExperience)."""
    if not shutil.which("npx"):
        raise RuntimeError("không có npx để chạy Lighthouse local")
    cmd = ["npx", "-y", LH_PKG, url, "--output=json", "--output-path=stdout", "--quiet",
           "--only-categories=performance", "--chrome-flags=--headless=new --no-sandbox"]
    if strategy == "desktop":
        cmd.append("--preset=desktop")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not r.stdout.strip().startswith("{"):
        raise RuntimeError(f"lighthouse lỗi: {(r.stderr or r.stdout)[-300:]}")
    return {"lighthouseResult": json.loads(r.stdout), "_source": "local"}


def valid(run: dict) -> bool:
    """A run is usable only if the performance score and every lab metric came back (Lighthouse is flaky)."""
    lh = run.get("lighthouseResult") or {}
    return (lh.get("categories", {}).get("performance", {}).get("score") is not None
            and all(lh.get("audits", {}).get(k, {}).get("numericValue") is not None for k in LAB))


def default_urls() -> list[str]:
    urls = [HOST + "/", HOST + CONTENT_PATH.rstrip("/")]
    site = CFG.get("site") or {}
    repo = Path(os.path.expanduser(site.get("repo", "")))
    for sm in site.get("sitemap_files") or []:
        f = repo / sm
        if f.is_file():
            locs = re.findall(r"<loc>([^<]+)</loc>", f.read_text(encoding="utf-8"))
            arts = [u for u in locs if u.rstrip("/") != HOST + CONTENT_PATH.rstrip("/")]
            urls += arts[:2]
            break
    return list(dict.fromkeys(urls))


def summarize(url: str, runs: list[dict]) -> dict:
    lhs = [r["lighthouseResult"] for r in runs]
    scores = [round((lh["categories"]["performance"]["score"] or 0) * 100) for lh in lhs]
    med_score = statistics.median(scores)
    rep = min(range(len(lhs)), key=lambda i: abs(scores[i] - med_score))  # run closest to the median
    lab = {}
    for aid, (label, unit, good) in LAB.items():
        v = statistics.median(lh["audits"][aid]["numericValue"] for lh in lhs)
        lab[label] = {"value": round(v, 3 if not unit else 0), "good": v <= good, "limit": good}
    field = {}
    le = runs[rep].get("loadingExperience") or {}
    for key, (label, good) in FIELD.items():
        m = (le.get("metrics") or {}).get(key)
        if m:
            p75 = m["percentile"]
            field[label] = {"p75": p75 / 100 if label == "CLS" else p75, "good": p75 <= good}
    audits = lhs[rep]["audits"]
    fixes = []
    for aid, a in audits.items():
        d = a.get("details") or {}
        sav = d.get("overallSavingsMs") or 0
        if (d.get("type") == "opportunity" and sav >= 100) or (aid in DIAG and (a.get("score") is not None and a["score"] < 0.9)):
            items = [i.get("url") or (i.get("node") or {}).get("snippet") or "" for i in (d.get("items") or [])[:3]]
            fixes.append({"id": aid, "title": a.get("title", aid), "saving_ms": round(sav),
                          "saving_kb": round((d.get("overallSavingsBytes") or 0) / 1024),
                          "display": a.get("displayValue", ""), "items": [i for i in items if i]})
    fixes.sort(key=lambda f: (-f["saving_ms"], -f["saving_kb"]))
    return {"url": url, "scores": scores, "score": med_score, "lab": lab,
            "field": field, "field_scope": le.get("id") or "", "fixes": fixes[:8]}


def fmt_ms(v) -> str:
    return f"{v / 1000:.1f} s".replace(".", ",") if v >= 1000 else f"{v:.0f} ms"


def report_md(results: list[dict], strategy: str, n: int) -> str:
    out = [f"# PageSpeed — {PROJECT} · {date.today().isoformat()}",
           f"Strategy: {strategy} · {n} lượt/URL, lấy trung vị · script `scripts/pagespeed.py`", ""]
    for r in results:
        if "error" in r:
            out += [f"## {r['url']}", f"Lỗi đo: {r['error']}", ""]
            continue
        lab = " · ".join(f"{k} {fmt_ms(v['value']) if k not in ('CLS',) else v['value']}{'' if v['good'] else ' ❌'}"
                         for k, v in r["lab"].items())
        out += [f"## {r['url']}", f"**Điểm {r['score']:.0f}** (các lượt: {', '.join(map(str, r['scores']))})", f"- Lab: {lab}"]
        if r["field"]:
            fld = " · ".join(f"{k} {v['p75'] if k == 'CLS' else fmt_ms(v['p75'])}{' ✅' if v['good'] else ' ❌'}"
                             for k, v in r["field"].items())
            out.append(f"- Người dùng thật (CrUX p75): {fld}")
        elif "PSI" in strategy:
            out.append("- Người dùng thật: chưa đủ lượt truy cập để CrUX có dữ liệu")
        if r["fixes"]:
            out.append("- Việc nên sửa (tiết kiệm ước tính):")
            for f in r["fixes"]:
                sav = " · ".join(x for x in (f"{f['saving_ms']} ms" if f["saving_ms"] else "",
                                             f"{f['saving_kb']} KB" if f["saving_kb"] else "", f["display"]) if x)
                out.append(f"  - {f['title']} ({sav})" + (f" — {', '.join(f['items'])}" if f["items"] else ""))
        out.append("")
    return "\n".join(out)


def main() -> int:
    setup_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", action="append")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--strategy", default="mobile", choices=("mobile", "desktop"))
    ap.add_argument("--force", action="store_true", help="đo cả project không sở hữu code site")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--local", action="store_true", help="đo bằng Lighthouse trên máy thay vì API PSI")
    a = ap.parse_args()

    if not CFG.get("site") and not a.force:
        print(f"Bỏ qua: project `{PROJECT}` không có khối `site` (không sở hữu code site) — PageSpeed không sửa được "
              "từ workspace. Muốn đo để gửi đội web: --force.")
        return 0
    urls = a.url or default_urls()
    results, local = [], a.local
    for u in urls:
        runs = []
        try:
            attempts = 0
            while len(runs) < a.runs and attempts < a.runs + 2:  # retry incomplete runs, at most 2 extra
                attempts += 1
                i = len(runs)
                print(f"… {u} lượt {i + 1}/{a.runs}{' (local)' if local else ''}", file=sys.stderr)
                if not local:
                    try:
                        run = fetch(u, a.strategy)
                        if valid(run):
                            runs.append(run)
                        continue
                    except urllib.error.HTTPError as e:
                        if e.code != 429:
                            raise
                        print("PSI hết quota (429) → chuyển sang Lighthouse local", file=sys.stderr)
                        local = True
                run = fetch_local(u, a.strategy)
                if valid(run):
                    runs.append(run)
            if not runs:
                raise RuntimeError("không lượt đo nào trả đủ chỉ số")
            results.append(summarize(u, runs))
        except Exception as e:  # keep measuring the other URLs
            results.append({"url": u, "error": str(e)[:300]})
    md = report_md(results, a.strategy + (" · Lighthouse local (lab, không có CrUX)" if local else " · PSI API"), a.runs)
    print(md)
    if not a.no_save:
        d = PROOT / "knowledge/3-seo/content/audits"
        d.mkdir(parents=True, exist_ok=True)
        base = d / f"pagespeed-{a.strategy}-{date.today().isoformat()}"
        base.with_suffix(".md").write_text(md, encoding="utf-8")
        base.with_suffix(".json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"→ {base.with_suffix('.md').relative_to(PROOT.parents[1])}")
    return 1 if any("error" in r for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
