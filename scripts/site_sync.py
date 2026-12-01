#!/usr/bin/env python3
"""Sync approved articles between the marketing workspace and a project's own site repo.

The workspace is where articles are researched, written, QA'd and approved (knowledge/3-seo/content/).
The site repo holds code + published content. Only approved files (3-finalized/Final-*.md) are pushed.
This script writes files into the site repo's working tree; it never commits, pushes or deploys —
deploy stays a git decision in the site repo (review `git diff`, commit, push).

    python scripts/site_sync.py status [--all]          # what differs since the last sync
    python scripts/site_sync.py push <id> [<id> …]      # Final-<id>.md  -> site content (+ validate)
    python scripts/site_sync.py push --all              # every approved article that changed here
    python scripts/site_sync.py pull <id> | --all       # site content -> Final-<id>.md (edits made in the site repo)
    python scripts/site_sync.py roundtrip               # self-check: site -> md -> site is lossless for every file
    python scripts/site_sync.py show <id>               # print the Markdown form of a site file
    python scripts/site_sync.py diff <id>               # site vs workspace (Markdown) — resolve a conflict
    python scripts/site_sync.py registry                # pages.csv (registry) from the site's content + sitemap

Config (projects/<p>/project.json):
    "site": {"repo": "~/code/my-site", "adapter": "json-content",
             "collections": {"wiki": "content/wiki", "wiki-hub": "content/wiki-hub"},
             "validate": "npm run validate:content"}

Conflict = both sides changed since the last sync: nothing is overwritten; resolve by hand, then
`push --force` (workspace wins) or `pull --force` (site wins).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CFG, FINAL_DIR, HOST, LOGS_DIR, PROJECT, body_end, read_text, relp, setup_utf8, write_text  # noqa: E402

LEDGER = LOGS_DIR / "site-sync.json"
COLLECTION_KEY = "site_collection"  # workspace-only frontmatter key: which site collection the article belongs to

# ───────────────────────────── adapter: json-content ─────────────────────────────
# Markdown <-> JSON mapping of content/wiki (wikiArticleSchema) and content/wiki-hub (wikiHubSchema).
# Format spec: the site repo's former .agents/rules/seo-formatting-markdown.md (headings / markers verbatim).

WIKI_FM = ("id", "slug", "title", "seoTitle", "category", "author", "readTime", "date", "excerpt", "image",
           "standardsTableTitle", "standardsTableHeaders", "howTo")
HUB_FM = ("id", "slug", "herbSlug", "herbName", "title", "seoTitle")
WIKI_ORDER = ("id", "slug", "title", "seoTitle", "category", "author", "readTime", "date", "excerpt", "image",
              "contentSections", "standardsTable", "standardsTableTitle", "standardsTableHeaders", "pitfall", "howTo",
              "sources", "faq")
HUB_ORDER = ("id", "slug", "herbSlug", "herbName", "title", "seoTitle", "intro", "standards", "pests", "sources", "faq")
TABLE_DEFAULT_HEADERS = ["Yếu tố", "Tiêu chuẩn", "Ghi chú"]
HUB_STANDARDS_HEADERS = "| Giai đoạn | Tiêu chí | Cách kiểm soát |"
H_TABLE = re.compile(r"^Bảng(?::\s*(.*)| tiêu chuẩn)$")
H_PITFALL, H_FAQ, H_SOURCES = "Sai lầm phổ biến", "FAQ", "Nguồn tham khảo"
H_INTRO, H_STANDARDS, H_PESTS = "Giới thiệu", "Tiêu chuẩn theo giai đoạn", "Sâu bệnh"


class FormatError(ValueError):
    pass


def yaml_scalar(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return json.dumps(v, ensure_ascii=False).replace('", "', '", "')
    s = str(v)
    if re.search(r'[:#\[\]{}"\'`]', s) or s != s.strip() or not s:
        return json.dumps(s, ensure_ascii=False)
    return s


def parse_scalar(raw: str):
    raw = raw.strip()
    if raw.startswith('"') and raw.endswith('"') and len(raw) >= 2:
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw[1:-1].replace('\\"', '"')
    if raw.startswith("[") and raw.endswith("]"):
        return json.loads(raw)
    if raw in ("true", "false"):
        return raw == "true"
    return raw


def parse_md(text: str) -> tuple[dict, list[tuple[str, list[str]]], str]:
    """(frontmatter, [(h2 heading, body lines)], tail from the Revision Log heading on)."""
    lines = text.replace("\r\n", "\n").split("\n")
    fm: dict = {}
    start = 0
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is None:
            raise FormatError("frontmatter không đóng `---`")
        for ln in lines[1:end]:
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:\s?(.*)$", ln)
            if m:
                fm[m.group(1)] = parse_scalar(m.group(2))
        start = end + 1
    stop = body_end(lines, start)
    tail = "\n".join(lines[stop:])
    sections: list[tuple[str, list[str]]] = []
    for ln in lines[start:stop]:
        if ln.startswith("## "):
            sections.append((ln[3:].strip(), []))
        elif ln.startswith("# ") and not sections:
            continue  # optional H1 (= title) before the first section
        elif sections:
            sections[-1][1].append(ln)
        elif ln.strip():
            raise FormatError(f"nội dung trước H2 đầu tiên: {ln[:60]!r}")
    return fm, sections, tail


def blocks(body: list[str]) -> list[str]:
    out, cur = [], []
    for ln in body + [""]:
        if ln.strip():
            cur.append(ln.rstrip())
        elif cur:
            out.append("\n".join(cur))
            cur = []
    return out


def table_rows(body: list[str]) -> tuple[list[str], list[list[str]]]:
    rows = [ln for ln in body if ln.strip().startswith("|")]
    cells = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
    if len(cells) < 2 or not re.fullmatch(r"[\s:\-|]+", rows[1]):
        raise FormatError("bảng thiếu dòng header / phân cách")
    for r in cells[2:]:
        if len(r) != 3:
            raise FormatError(f"bảng phải đúng 3 cột: {r}")
    return cells[0], cells[2:]


def cell(s: str) -> str:
    return s.replace("|", "\\|")


def faq_from(body: list[str]) -> list[dict]:
    out, q = [], None
    for ln in body:
        s = ln.strip()
        if not s:
            continue
        m = re.fullmatch(r"\*\*Q:\s*(.+?)\*\*", s)
        if m:
            q = m.group(1)
            continue
        if s.startswith("A:") and q is not None:
            out.append({"question": q, "answer": s[2:].strip()})
            q = None
        elif out and q is None:
            raise FormatError(f"dòng FAQ không đúng mẫu **Q:** / A:: {s[:60]!r}")
    if q is not None:
        raise FormatError(f"câu hỏi FAQ thiếu dòng A: {q[:60]!r}")
    return out


def sources_from(body: list[str]) -> list[dict]:
    out = []
    for ln in body:
        s = ln.strip()
        if not s:
            continue
        m = re.fullmatch(r"-\s*\[(.+?)\]\((\S+?)\)(?:\s+—\s+(.+))?", s)
        if not m:
            raise FormatError(f"nguồn phải dạng `- [tiêu đề](url) — nhà xuất bản`: {s[:60]!r}")
        out.append({"title": m.group(1), "url": m.group(2), **({"publisher": m.group(3)} if m.group(3) else {})})
    return out


def ordered(d: dict, order: tuple[str, ...], like: dict | None = None) -> dict:
    keys = list(like) if like else []
    keys += [k for k in order if k not in keys]
    keys += [k for k in d if k not in keys]
    return {k: d[k] for k in keys if k in d}


def md_to_json(text: str, collection: str, like: dict | None = None) -> dict:
    return _relative_links(_md_to_json(text, collection, like))


def _relative_links(d: dict) -> dict:
    """Site renders internal links as /path: rewrite [x](https://own-host/path) the agent / find_links wrote."""
    if (CFG.get("lint") or {}).get("link_style") != "relative" or not HOST:
        return d
    raw = json.dumps(d, ensure_ascii=False)
    fixed = re.sub(r"\]\(" + re.escape(HOST) + r"(/[^)\s]*)\)", r"](\1)", raw)
    return json.loads(fixed) if fixed != raw else d


def _md_to_json(text: str, collection: str, like: dict | None = None) -> dict:
    fm, sections, _ = parse_md(text)
    if collection == "wiki-hub":
        d = {k: fm[k] for k in HUB_FM if k in fm}
        d["standards"], d["pests"], d["faq"] = [], [], []
        for h, body in sections:
            if h == H_INTRO:
                d["intro"] = " ".join(b.replace("\n", " ") for b in blocks(body))
            elif h == H_STANDARDS:
                _, rows = table_rows(body)
                d["standards"] = [{"stage": a, "criteria": b, "controlMethod": c} for a, b, c in rows]
            elif h == H_PESTS:
                for ln in body:
                    s = ln.strip()
                    if not s:
                        continue
                    m = re.fullmatch(r"-\s*\*\*(.+?)\*\*:\s*(.+?)\s→\s(.+)", s)
                    if not m:
                        raise FormatError(f"sâu bệnh phải dạng `- **Tên**: triệu chứng → xử lý`: {s[:60]!r}")
                    d["pests"].append({"pestName": m.group(1), "symptoms": m.group(2), "remedy": m.group(3)})
            elif h == H_FAQ:
                d["faq"] = faq_from(body)
            elif h == H_SOURCES:
                d["sources"] = sources_from(body)
            else:
                raise FormatError(f"wiki-hub không có mục `## {h}` (chỉ: {H_INTRO}, {H_STANDARDS}, {H_PESTS}, {H_FAQ}, {H_SOURCES})")
        return ordered(d, HUB_ORDER, like)

    d = {k: fm[k] for k in WIKI_FM if k in fm}
    d["contentSections"], d["faq"] = [], []
    for h, body in sections:
        mt = H_TABLE.match(h)
        if mt:
            headers, rows = table_rows(body)
            d["standardsTable"] = [{"factor": a, "standard": b, "notes": c} for a, b, c in rows]
            if mt.group(1):
                d.setdefault("standardsTableTitle", mt.group(1).strip())
            if headers != TABLE_DEFAULT_HEADERS or "standardsTableHeaders" in fm:
                d["standardsTableHeaders"] = headers
        elif h == H_PITFALL:
            bl = blocks(body)
            title = None
            if bl and bl[0].startswith("**Tiêu đề:**"):
                first, _, rest = bl[0].partition("\n")
                title = first[len("**Tiêu đề:**"):].strip()
                bl = ([rest] if rest else []) + bl[1:]
            d["pitfall"] = {**({"title": title} if title else {}), "body": "\n\n".join(bl)}
        elif h == H_FAQ:
            d["faq"] = faq_from(body)
        elif h == H_SOURCES:
            d["sources"] = sources_from(body)
        else:
            paras, hl = [], None
            for b in blocks(body):
                if b.startswith("> HIGHLIGHT:"):
                    hl = b[len("> HIGHLIGHT:"):].strip()
                else:
                    paras.append(b)
            d["contentSections"].append({"heading": h, "paragraphs": paras, **({"highlight": hl} if hl is not None else {})})
    return ordered(d, WIKI_ORDER, like)


def json_to_md(d: dict, collection: str, extra_fm: dict | None = None) -> str:
    keys = HUB_FM if collection == "wiki-hub" else WIKI_FM
    fm = ["---"] + [f"{k}: {yaml_scalar(d[k])}" for k in keys if k in d]
    fm += [f"{k}: {yaml_scalar(v)}" for k, v in (extra_fm or {}).items() if k not in keys]
    fm += ["---", ""]
    L = fm
    if collection == "wiki-hub":
        L += [f"## {H_INTRO}", "", d.get("intro", ""), "", f"## {H_STANDARDS}", "", HUB_STANDARDS_HEADERS, "|---|---|---|"]
        L += [f"| {cell(r['stage'])} | {cell(r['criteria'])} | {cell(r['controlMethod'])} |" for r in d.get("standards", [])]
        L += ["", f"## {H_PESTS}", ""]
        L += [f"- **{p['pestName']}**: {p['symptoms']} → {p['remedy']}" for p in d.get("pests", [])]
        L += [""] if d.get("pests") else []
    else:
        for s in d.get("contentSections", []):
            L += [f"## {s['heading']}", ""]
            for p in s["paragraphs"]:
                L += [p, ""]
            if "highlight" in s:
                L += [f"> HIGHLIGHT: {s['highlight']}", ""]
        if "standardsTable" in d:
            title = d.get("standardsTableTitle")
            L += [f"## Bảng: {title}" if title else "## Bảng tiêu chuẩn", ""]
            h = d.get("standardsTableHeaders") or TABLE_DEFAULT_HEADERS
            L += [f"| {cell(h[0])} | {cell(h[1])} | {cell(h[2])} |", "|---|---|---|"]
            L += [f"| {cell(r['factor'])} | {cell(r['standard'])} | {cell(r['notes'])} |" for r in d["standardsTable"]]
            L += [""]
        if "pitfall" in d:
            L += [f"## {H_PITFALL}", ""]
            if d["pitfall"].get("title"):
                L += [f"**Tiêu đề:** {d['pitfall']['title']}"]
            L += [d["pitfall"]["body"], ""]
    if d.get("sources"):
        L += [f"## {H_SOURCES}", ""]
        L += [f"- [{s['title']}]({s['url']})" + (f" — {s['publisher']}" if s.get("publisher") else "") for s in d["sources"]]
        L += [""]
    L += [f"## {H_FAQ}", ""]
    for q in d.get("faq", []):
        L += [f"**Q: {q['question']}**", f"A: {q['answer']}", ""]
    return "\n".join(L).rstrip() + "\n"


def dump_json(d: dict, width: int = 80) -> str:
    """2-space JSON like the site's Prettier output: objects expanded, an array of scalars inline when it fits."""
    def enc(v, ind: int, prefix_len: int) -> str:
        pad, inner = " " * ind, " " * (ind + 2)
        if isinstance(v, dict):
            if not v:
                return "{}"
            items = []
            for k, x in v.items():
                key = json.dumps(k, ensure_ascii=False) + ": "
                items.append(inner + key + enc(x, ind + 2, len(inner) + len(key)))
            return "{\n" + ",\n".join(items) + "\n" + pad + "}"
        if isinstance(v, list):
            if not v:
                return "[]"
            if all(not isinstance(x, (dict, list)) for x in v):
                flat = "[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in v) + "]"
                if prefix_len + len(flat) + 1 <= width:
                    return flat
            return "[\n" + ",\n".join(inner + enc(x, ind + 2, len(inner)) for x in v) + "\n" + pad + "]"
        return json.dumps(v, ensure_ascii=False)
    return enc(d, 0, 0) + "\n"


# ───────────────────────────── workspace / site plumbing ─────────────────────────────

def site_cfg() -> dict:
    s = CFG.get("site") or {}
    if not s.get("repo"):
        sys.exit(f"Project `{PROJECT}` chưa khai `site.repo` trong project.json — project này không có site repo để sync.")
    if s.get("adapter", "json-content") != "json-content":
        sys.exit(f"Adapter `{s.get('adapter')}` chưa hỗ trợ (có: json-content).")
    repo = Path(os.path.expanduser(s["repo"]))
    if not repo.is_dir():
        sys.exit(f"Không thấy site repo: {repo}")
    return {**s, "repo": repo, "collections": s.get("collections") or {"wiki": "content/wiki"}}


def site_files(sc: dict) -> dict[str, tuple[str, Path]]:
    out: dict[str, tuple[str, Path]] = {}
    for col, rel in sc["collections"].items():
        for f in sorted((sc["repo"] / rel).glob("*.json")):
            if f.stem in out:
                sys.exit(f"Trùng id `{f.stem}` giữa 2 collection ({out[f.stem][0]}, {col})")
            out[f.stem] = (col, f)
    return out


def final_path(i: str) -> Path:
    return FINAL_DIR / f"Final-{i}.md"


def workspace_files() -> dict[str, Path]:
    return {p.stem[len("Final-"):]: p for p in sorted(FINAL_DIR.glob("Final-*.md"))}


def collection_of(md: Path, site: dict[str, tuple[str, Path]], sc: dict) -> str:
    fm, _, _ = parse_md(read_text(md)[0])
    col = fm.get(COLLECTION_KEY) or (site.get(md.stem[len("Final-"):], (None,))[0])
    if not col:
        col = "wiki-hub" if "herbSlug" in fm else next(iter(sc["collections"]))
    if col not in sc["collections"]:
        raise FormatError(f"{COLLECTION_KEY}: `{col}` không có trong site.collections")
    return col


def digest(d: dict) -> str:
    return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def load_ledger() -> dict:
    try:
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_ledger(led: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(dict(sorted(led.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def state(i: str, ws: dict, site: dict, sc: dict, led: dict) -> tuple[str, dict | None, dict | None, str]:
    """(state, md_json, site_json, collection). state: same | ahead | behind | conflict | new | site-only."""
    md_json = site_json = None
    col = ""
    if i in site:
        col, f = site[i]
        site_json = json.loads(f.read_text(encoding="utf-8"))
    if i in ws:
        col = collection_of(ws[i], site, sc)
        md_json = md_to_json(read_text(ws[i])[0], col, like=site_json)
    if md_json is None:
        return "site-only", None, site_json, col
    if site_json is None:
        return "new", md_json, None, col
    hm, hs = digest(md_json), digest(site_json)
    if hm == hs:
        return "same", md_json, site_json, col
    last = led.get(i, {}).get("hash")
    if last == hs:
        return "ahead", md_json, site_json, col     # only the workspace changed -> push
    if last == hm:
        return "behind", md_json, site_json, col    # only the site changed -> pull
    return "conflict", md_json, site_json, col


def run_validate(sc: dict) -> int:
    cmd = sc.get("validate")
    if not cmd:
        return 0
    print(f"\n$ (site) {cmd}", flush=True)
    r = subprocess.run(shlex.split(cmd), cwd=sc["repo"])
    if r.returncode:
        print(f"⚠️ validate FAIL (exit {r.returncode}) — sửa bài trong workspace rồi push lại; file đã ghi vẫn nằm trong working tree của site.")
    return r.returncode


def log(action: str, ids: list[str], note: str = "") -> None:
    try:
        from activity_log import emit
        emit("seo", "publish" if action == "push" else "sync", ",".join(ids)[:200], skill="site_sync",
             note=note or f"{action} {len(ids)} bài", path=relp(LEDGER))
    except Exception:  # noqa: BLE001 — logging never blocks a sync
        pass


# ───────────────────────────── commands ─────────────────────────────

def cmd_status(a) -> int:
    sc = site_cfg()
    site, ws, led = site_files(sc), workspace_files(), load_ledger()
    rows: dict[str, list[str]] = {}
    for i in sorted(set(site) | set(ws)):
        try:
            st = state(i, ws, site, sc, led)[0]
        except (FormatError, ValueError) as e:
            st = f"lỗi format: {e}"
        rows.setdefault(st, []).append(i)
    label = {"same": "khớp", "ahead": "workspace mới hơn → push", "behind": "site đã sửa → pull",
             "conflict": "XUNG ĐỘT (cả 2 bên sửa)", "new": "bài mới đã duyệt, chưa lên site → push",
             "site-only": "chỉ có trên site (chưa import) → pull"}
    print(f"# site_sync · {PROJECT} · {sc['repo']}")
    for st, ids in sorted(rows.items(), key=lambda kv: (kv[0] == "same", kv[0])):
        show = ids if a.all or st != "same" else []
        more = "" if a.all or len(show) <= 30 else f" … +{len(show) - 30} (--all để xem hết)"
        print(f"- {label.get(st, st)}: {len(ids)}" + ("\n    " + ", ".join(show[:None if a.all else 30]) + more if show else ""))
    return 1 if "conflict" in rows or any(k.startswith("lỗi") for k in rows) else 0


def cmd_push(a) -> int:
    sc = site_cfg()
    site, ws, led = site_files(sc), workspace_files(), load_ledger()
    ids = sorted(ws) if a.all else a.ids
    if not ids:
        sys.exit("Cần <id> hoặc --all")
    done, skipped = [], []
    for i in ids:
        if i not in ws:
            print(f"✗ {i}: không có {relp(final_path(i))} — chỉ bài đã duyệt (3-finalized) mới được đẩy sang site")
            skipped.append(i)
            continue
        try:
            st, md_json, site_json, col = state(i, ws, site, sc, led)
        except (FormatError, ValueError) as e:
            print(f"✗ {i}: {e}")
            skipped.append(i)
            continue
        if st == "same":
            led[i] = {"hash": digest(md_json), "collection": col, "at": datetime.now().isoformat(timespec="seconds")}
            if not a.all:
                print(f"= {i}: đã khớp")
            continue
        if st in ("behind", "conflict") and not a.force:
            print(f"✗ {i}: {'site đã sửa sau lần sync trước' if st == 'behind' else 'cả 2 bên đều sửa'} — "
                  f"`site_sync.py pull {i}` để lấy bản site, hoặc `push {i} --force` để ghi đè")
            skipped.append(i)
            continue
        dest = sc["repo"] / sc["collections"][col] / f"{i}.json"
        if a.dry_run:
            print(f"~ {i} → {dest.relative_to(sc['repo'])} ({st})")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        out = dump_json(md_json)
        if dest.exists() and not dest.read_bytes().endswith(b"\n"):
            out = out.rstrip("\n")  # keep the file's EOF convention: no noise line in git diff
        dest.write_text(out, encoding="utf-8")
        led[i] = {"hash": digest(md_json), "collection": col, "at": datetime.now().isoformat(timespec="seconds")}
        done.append(i)
        print(f"→ {i} → {dest.relative_to(sc['repo'])} ({st})")
    if a.dry_run:
        return 0
    save_ledger(led)
    rc = run_validate(sc) if done and not a.no_validate else 0
    if done:
        log("push", done)
        print(f"\n✓ {len(done)} bài ghi vào working tree của site. Deploy = git ở repo site:\n"
              f"  cd {sc['repo']} && git diff --stat && git add {' '.join(sc['collections'].values())} && git commit … && git push")
    return 1 if rc or skipped else 0


def cmd_pull(a) -> int:
    sc = site_cfg()
    site, ws, led = site_files(sc), workspace_files(), load_ledger()
    ids = sorted(site) if a.all else a.ids
    if not ids:
        sys.exit("Cần <id> hoặc --all")
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    done, skipped = [], []
    for i in ids:
        if i not in site:
            print(f"✗ {i}: không có trên site")
            skipped.append(i)
            continue
        try:
            st, md_json, site_json, col = state(i, ws, site, sc, led)
        except (FormatError, ValueError) as e:
            print(f"✗ {i}: {e}")
            skipped.append(i)
            continue
        if st == "same":
            led[i] = {"hash": digest(site_json), "collection": col, "at": datetime.now().isoformat(timespec="seconds")}
            continue
        if st in ("ahead", "conflict") and not a.force:
            why = "workspace có sửa chưa đẩy — `push " + i + "`" if st == "ahead" else "cả 2 bên đều sửa — xem `diff " + i + "`"
            print(f"✗ {i}: {why}, hoặc `pull {i} --force` để lấy bản site (mất sửa ở workspace)")
            skipped.append(i)
            continue
        p = final_path(i)
        extra, tail = {COLLECTION_KEY: col}, ""
        if p.exists():  # keep workspace-only metadata (Target_Keyword, Status…) and the Revision Log tail
            old_fm, _, tail = parse_md(read_text(p)[0])
            keys = HUB_FM if col == "wiki-hub" else WIKI_FM
            extra = {**{k: v for k, v in old_fm.items() if k not in keys}, COLLECTION_KEY: col}
            if st != "site-only" and not a.dry_run:
                snapshot_before_pull(i)
        text = json_to_md(site_json, col, extra) + (("\n" + tail.rstrip() + "\n") if tail.strip() else "")
        if a.dry_run:
            print(f"~ {i} ← {col} ({st})")
            continue
        write_text(p, text)
        led[i] = {"hash": digest(site_json), "collection": col, "at": datetime.now().isoformat(timespec="seconds")}
        done.append(i)
        if not a.all:
            print(f"← {i} ← {col} ({st}) → {relp(p)}")
    if not a.dry_run:
        save_ledger(led)
        if done:
            log("pull", done)
    print(f"✓ pull {len(done)} bài" + (f" · bỏ qua {len(skipped)}" if skipped else ""))
    if done and not a.all:
        print("Sửa từ phía site là phản hồi của người → ghi lại: `python scripts/article_snapshot.py <id> --diff` rồi "
              "`revision_log.py add` nếu có pattern đáng học.")
    return 1 if skipped else 0


def snapshot_before_pull(i: str) -> None:
    """Keep the workspace version before a site edit overwrites it (archive/<id>/pre-pull-<date>.md)."""
    src = final_path(i)
    dest = FINAL_DIR.parent / "archive" / i / f"pre-pull-{datetime.now():%Y-%m-%d-%H%M}.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(src.read_bytes())


def cmd_roundtrip(_a) -> int:
    sc = site_cfg()
    bad = fmt = 0
    files = site_files(sc)
    for i, (col, f) in files.items():
        raw = f.read_text(encoding="utf-8")
        d = json.loads(raw)
        try:
            back = md_to_json(json_to_md(d, col, {COLLECTION_KEY: col}), col, like=d)
        except FormatError as e:
            print(f"✗ {col}/{i}: {e}")
            bad += 1
            continue
        if back != d:
            bad += 1
            diff = [k for k in set(d) | set(back) if d.get(k) != back.get(k)]
            print(f"✗ {col}/{i}: khác ở {diff}")
        elif dump_json(back) != raw:
            fmt += 1  # same data, hand-formatted file: rewritten only when its content really changes
    print(f"{'✓' if not bad else '✗'} round-trip {len(files) - bad}/{len(files)} file không mất dữ liệu"
          + (f" · {fmt} file định dạng tay (chỉ bị ghi lại khi nội dung đổi)" if fmt else ""))
    return 1 if bad else 0


def cmd_diff(a) -> int:
    """Unified diff site (a) vs workspace (b), both rendered as Markdown — for resolving a conflict by hand."""
    import difflib
    sc = site_cfg()
    site, ws = site_files(sc), workspace_files()
    if a.id not in site or a.id not in ws:
        sys.exit(f"`{a.id}` phải có ở cả site và workspace")
    col, f = site[a.id]
    left = json_to_md(json.loads(f.read_text(encoding="utf-8")), col).splitlines()
    right = json_to_md(md_to_json(read_text(ws[a.id])[0], col), col).splitlines()
    out = list(difflib.unified_diff(left, right, f"site/{a.id}", f"workspace/{a.id}", lineterm=""))
    print("\n".join(out) if out else "Không khác nội dung.")
    return 1 if out else 0


def cmd_show(a) -> int:
    sc = site_cfg()
    site = site_files(sc)
    if a.id not in site:
        sys.exit(f"Không có `{a.id}` trên site")
    col, f = site[a.id]
    sys.stdout.write(json_to_md(json.loads(f.read_text(encoding="utf-8")), col, {COLLECTION_KEY: col}))
    return 0


def cmd_registry(a) -> int:
    """pages.csv from the site's own content (repo-based sites have no CMS export / page-groups step).
    Keeps hand-edited columns (key_chinh, key_phu, anchor, note, role, hub) of rows that already exist."""
    import csv
    import registry
    from _common import SITEMAP_CACHE, slugify
    sc = site_cfg()
    site = site_files(sc)
    old = {r["slug"]: r for r in registry.load()} if registry.REGISTRY.exists() and registry.REGISTRY.stat().st_size > 200 else {}
    live = set()
    if SITEMAP_CACHE.exists():
        live = {u.rstrip("/").rsplit("/", 1)[-1] for u in json.loads(SITEMAP_CACHE.read_text(encoding="utf-8")).get("urls", [])}
    kw: dict[str, tuple[str, str]] = {}
    tm = Path(sc["repo"]) / sc.get("topical_map", "topical-map-duoc-lieu.csv")
    tm = tm if tm.exists() else registry.STRATEGY_DIR / tm.name
    if tm.exists():
        with tm.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                k = (r.get("Keyword") or "").strip()
                if k:
                    kw[slugify(k)] = (k, " > ".join(x for x in (r.get("Main Topic 1"), r.get("Subtopic 2"), r.get("Subtopic 3")) if x))
    clusters: dict[str, str] = {}
    rows = []
    for i, (col, f) in sorted(site.items()):
        d = json.loads(f.read_text(encoding="utf-8"))
        name = "Kỹ thuật trồng theo cây" if col == "wiki-hub" else d.get("category", col)
        code = clusters.setdefault(name, str(len(clusters) + 1))
        r = {k: "" for k in registry.FIELDS} | (old.get(i) or {})
        guess = kw.get(i) or kw.get(slugify(d.get("herbName", "")) if col == "wiki-hub" else "") or ("", "")
        r.update(slug=i, file_slug=i, title=d.get("title", ""), cluster=code, cluster_name=name,
                 live="yes" if i in live else "no",
                 status=r.get("status") if r.get("status") not in ("", "Live", "Finalized") else ("Live" if i in live else "Finalized"))
        if col == "wiki-hub":
            r["subgroup"], r["subgroup_name"] = d.get("herbSlug", ""), d.get("herbName", "")
        hub_kw = f"kỹ thuật trồng {d['herbName'].lower()}" if col == "wiki-hub" and d.get("herbName") else ""
        r["key_chinh"] = r.get("key_chinh") or guess[0] or hub_kw  # wiki without a topical-map match: set by hand
        r["legacy_cluster"] = r.get("legacy_cluster") or guess[1]
        rows.append(r)
    rows += [r for s_, r in old.items() if s_ not in site]  # planned / in-progress articles not on the site yet
    registry.save(rows)
    print(f"pages.csv: {len(rows)} dòng · live {sum(r['live'] == 'yes' for r in rows)} · {len(clusters)} cụm "
          f"(theo category / collection) · keyword từ topical map: {sum(1 for r in rows if r['legacy_cluster'])}")
    return 0


def main() -> int:
    setup_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status"); s.add_argument("--all", action="store_true", help="liệt kê cả bài đã khớp"); s.set_defaults(fn=cmd_status)
    for name, fn in (("push", cmd_push), ("pull", cmd_pull)):
        p = sub.add_parser(name)
        p.add_argument("ids", nargs="*")
        p.add_argument("--all", action="store_true")
        p.add_argument("--force", action="store_true", help="ghi đè dù bên kia cũng đã sửa")
        p.add_argument("--dry-run", action="store_true")
        if name == "push":
            p.add_argument("--no-validate", action="store_true", help="không chạy lệnh validate của site")
        p.set_defaults(fn=fn)
    sub.add_parser("roundtrip").set_defaults(fn=cmd_roundtrip)
    sub.add_parser("registry", help="dựng / cập nhật pages.csv từ content của site").set_defaults(fn=cmd_registry)
    sh = sub.add_parser("show"); sh.add_argument("id"); sh.set_defaults(fn=cmd_show)
    df = sub.add_parser("diff"); df.add_argument("id"); df.set_defaults(fn=cmd_diff)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
