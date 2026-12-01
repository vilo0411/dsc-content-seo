#!/usr/bin/env python3
"""Golden articles: 1–3 finalized articles the user marks as "this is what good looks like" for the project.
Drafts are compared with their shape (length, headings, tables, FAQ, links, sentence length) — advisory only.

The list lives in projects/<p>/knowledge/1-brand/golden.json (project.json output.golden overrides the path):
    {"articles": [{"path": "knowledge/3-seo/content/3-finalized/Final-x.md", "why": "…", "stats": {…}}]}
Files are referenced, not copied; stats are snapshotted so a later rename/archive does not lose them.

Usage:
    python scripts/golden_compare.py --pick [-n 12]                  # candidates: recent finalized + their shape
    python scripts/golden_compare.py --add <Final-x.md> --why "…"   # add / refresh one golden article
    python scripts/golden_compare.py --remove <Final-x.md>
    python scripts/golden_compare.py --brief                         # skeleton of golden articles (for outlining)
    python scripts/golden_compare.py <draft.md> [--json]            # draft vs golden range (exit 0 always)
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CFG, FINAL_DIR, OWN_DOMAINS, PROOT, output_profile, rel, setup_utf8, split_frontmatter  # noqa: E402

GOLDEN = PROOT / output_profile(CFG)["golden"]
# metric -> label; ranges compared as golden min/max widened by TOLERANCE
METRICS = {"words": "số từ", "h2": "số H2", "h3": "số H3", "tables": "bảng", "lists": "list (mục)",
           "faq": "câu FAQ", "links_internal": "link nội bộ", "links_external": "link ngoài",
           "images": "ảnh", "sent_avg": "từ/câu TB", "para_avg": "câu/đoạn TB"}
TOLERANCE = 0.25
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)[^)]*\)")
FAQ_HEAD_RE = re.compile(r"^#{2,3}\s*(FAQ|Câu hỏi thường gặp|Hỏi đáp)", re.I)


def body_of(text: str) -> list[str]:
    _, start, lines = split_frontmatter(text)
    return lines[start:]


def stats(text: str) -> dict:
    lines = body_of(text)
    in_html = 0
    prose, paras, cur = [], [], []
    s = {k: 0 for k in METRICS}
    in_faq = False
    for ln in lines:
        t = ln.strip()
        in_html += t.count("<div") - t.count("</div")
        if in_html > 0 or t.startswith("<"):
            continue
        if t.startswith("## "):
            s["h2"] += 1
            in_faq = bool(FAQ_HEAD_RE.match(t))
        elif t.startswith("### "):
            s["h3"] += 1
            if in_faq:
                s["faq"] += 1
        elif re.match(r"^\*\*Q:", t) or (in_faq and re.match(r"^\*\*[^*]+\?\*\*$", t)):
            s["faq"] += 1
        if t.startswith("|---") or re.match(r"^\|\s*:?-{3}", t):
            s["tables"] += 1
        if re.match(r"^([-*+]|\d+\.)\s", t):
            s["lists"] += 1
        s["images"] += len(re.findall(r"!\[[^\]]*\]\(", t))
        for url in LINK_RE.findall(t.replace("![", "[")):
            if url.startswith(("/", "#")) or any(d in url for d in OWN_DOMAINS):
                s["links_internal"] += 1
            elif url.startswith("http"):
                s["links_external"] += 1
        if t and not t.startswith(("#", "|", ">", "!")) and not re.match(r"^([-*+]|\d+\.)\s", t):
            cur.append(t)
            prose.append(t)
        elif cur:
            paras.append(" ".join(cur))
            cur = []
    if cur:
        paras.append(" ".join(cur))
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", " ".join(l for l in lines if not l.strip().startswith("<")))
    s["words"] = len(re.findall(r"\w+", plain))
    sents = [x for x in re.split(r"(?<=[.!?…])\s+", " ".join(prose)) if len(x.split()) > 2]
    s["sent_avg"] = round(statistics.mean(len(x.split()) for x in sents), 1) if sents else 0
    per_para = [len([x for x in re.split(r"(?<=[.!?…])\s+", p) if x.strip()]) for p in paras]
    s["para_avg"] = round(statistics.mean(per_para), 1) if per_para else 0
    return s


def skeleton(text: str, limit: int = 30) -> list[str]:
    out, words, head = [], 0, None
    for ln in body_of(text) + ["## <end>"]:
        t = ln.strip()
        if re.match(r"^#{1,3} ", t):
            if head:
                out.append(f"{head}  ({words} từ)")
            head, words = t, 0
        elif t and not t.startswith("<"):
            words += len(re.findall(r"\w+", t))
    return out[:limit]


def load() -> dict:
    if GOLDEN.exists():
        return json.loads(GOLDEN.read_text(encoding="utf-8"))
    return {"articles": []}


def save(d: dict) -> None:
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def resolve(p: str) -> Path:
    f = Path(p)
    if not f.exists():
        for cand in (PROOT / p, FINAL_DIR / p, FINAL_DIR / f"Final-{p}.md"):
            if cand.exists():
                return cand
    return f


def compare(draft: Path, golden: dict) -> list[dict]:
    arts = [a for a in golden.get("articles", []) if a.get("stats")]
    if not arts:
        return []
    ds = stats(draft.read_text(encoding="utf-8"))
    out = []
    for k, label in METRICS.items():
        vals = [a["stats"].get(k, 0) for a in arts]
        lo, hi = min(vals) * (1 - TOLERANCE), max(vals) * (1 + TOLERANCE)
        v = ds.get(k, 0)
        if max(vals) == 0 and v == 0:
            continue
        status = "ok" if lo <= v <= hi else ("thấp" if v < lo else "cao")
        out.append({"metric": k, "label": label, "draft": v, "golden_min": min(vals), "golden_max": max(vals),
                    "status": status})
    return out


def main() -> int:
    setup_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft", nargs="?")
    ap.add_argument("--pick", action="store_true")
    ap.add_argument("-n", type=int, default=12)
    ap.add_argument("--add")
    ap.add_argument("--why", default="")
    ap.add_argument("--remove")
    ap.add_argument("--brief", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    g = load()

    if a.pick:
        files = sorted(FINAL_DIR.glob("Final-*.md"), key=lambda f: f.stat().st_mtime, reverse=True)[:a.n]
        print(f"# {len(files)} bài finalized gần nhất — chọn 1–3 bài user thấy đạt chuẩn nhất, rồi --add")
        print(f"{'file':<58} {'từ':>5} {'H2':>3} {'bảng':>4} {'FAQ':>3} {'link':>4} {'từ/câu':>6}")
        for f in files:
            s = stats(f.read_text(encoding="utf-8"))
            print(f"{f.name[:58]:<58} {s['words']:>5} {s['h2']:>3} {s['tables']:>4} {s['faq']:>3} "
                  f"{s['links_internal']:>4} {s['sent_avg']:>6}")
        return 0
    if a.add:
        f = resolve(a.add)
        if not f.exists():
            print(f"Không thấy {a.add}")
            return 2
        path = rel(f)
        g["articles"] = [x for x in g["articles"] if x["path"] != path]
        g["articles"].append({"path": path, "why": a.why, "added": date.today().isoformat(),
                              "stats": stats(f.read_text(encoding="utf-8"))})
        save(g)
        print(f"Đã thêm golden: {path} ({len(g['articles'])} bài) → {rel(GOLDEN)}")
        return 0
    if a.remove:
        before = len(g["articles"])
        g["articles"] = [x for x in g["articles"] if not x["path"].endswith(Path(a.remove).name)]
        save(g)
        print(f"Đã bỏ {before - len(g['articles'])} bài.")
        return 0
    if not g["articles"]:
        print("Project chưa có golden — chạy: python scripts/golden_compare.py --pick")
        return 0
    if a.brief:
        for x in g["articles"]:
            f = resolve(x["path"])
            print(f"## Golden: {x['path']}" + (f" — {x['why']}" if x.get("why") else ""))
            s = x["stats"]
            print("   " + " · ".join(f"{METRICS[k]} {s.get(k)}" for k in METRICS))
            if f.exists():
                print("\n".join("   " + line for line in skeleton(f.read_text(encoding="utf-8"))))
        return 0
    if not a.draft:
        ap.error("cần <draft> hoặc --pick/--add/--brief")
    draft = Path(a.draft)
    res = compare(draft, g)
    if a.json:
        print(json.dumps({"golden": len(g["articles"]), "metrics": res}, ensure_ascii=False))
        return 0
    off = [r for r in res if r["status"] != "ok"]
    print(f"G · golden ({len(g['articles'])} bài mẫu): {'khớp khung' if not off else f'{len(off)} chỉ số lệch'} (advisory)")
    for r in off:
        print(f"    {r['label']}: {r['draft']} — {r['status']} so với mẫu {r['golden_min']}–{r['golden_max']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
