#!/usr/bin/env python3
"""Manage the projects (clients / brands) of the marketing workspace.

    python scripts/project.py list                      # every project + which one is active
    python scripts/project.py current                   # active slug (env MKT_PROJECT > .active-project > only one)
    python scripts/project.py use <slug>                # make <slug> active: .active-project + root `knowledge` link
    python scripts/project.py new <slug> --name "Tên brand" --domain example.vn [--industry retail] [--packs a,b]
    python scripts/project.py check [<slug>]            # project.json fields + required folders (+ ⚠ output/golden/brand kit)
    python scripts/project.py allow <slug> [--minutes 60] [--off]   # cross-project access for the guard hook

Layout of one project (see .agents/templates/project/):
    projects/<slug>/project.json   machine-read config (host, GSC property, brand regex, packs…)
    projects/<slug>/context.md     marketing context the agent loads every session
    projects/<slug>/rules/         project-only rules (CTA, conversion URLs…)
    projects/<slug>/memory/        instincts learnt on this project
    projects/<slug>/cache/         sitemap / market / news caches (gitignored)
    projects/<slug>/knowledge/     all project data: 0-dashboard … 6-campaigns, logs, raw

Agents and docs write `knowledge/...`: the repo-root `knowledge` link points at the active project.
Work on two projects at once: `MKT_PROJECT=<slug>` per terminal / session, or one git worktree each.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS_DIR = ROOT / "projects"
ACTIVE_FILE = ROOT / ".active-project"
TEMPLATE = ROOT / ".agents/templates/project"
PACKS_DIR = ROOT / ".agents/packs"
LINKS = ("knowledge",)  # repo-root names that point into the active project

REQUIRED_KEYS = ("slug", "name", "brand", "author", "host", "own_domains", "content_path", "language", "packs")
KNOWLEDGE_DIRS = (
    "0-dashboard", "1-brand/assets", "2-market/competitors", "2-market/research",
    "3-seo/strategy", "3-seo/content/0-sources", "3-seo/content/1-outlines", "3-seo/content/2-drafts",
    "3-seo/content/3-finalized", "3-seo/content/4-cms", "3-seo/content/images", "3-seo/content/archive",
    "3-seo/links/plans", "3-seo/logs", "4-channels/ads", "4-channels/email", "4-channels/landing",
    "4-channels/social", "4-channels/video", "5-analytics/reports", "6-campaigns", "logs/activity", "raw/serp", "raw/live",
)
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")
CROSS_FILE = ROOT / ".cross-project"   # read by scripts/hooks/guard_project.py
PUBLISH_TARGETS = ("cms-html", "json-content", "markdown")
# lint defaults per publish target (qa_lint reads project.json `lint`)
LINT_DEFAULTS = {"json-content": {"link_style": "relative", "h1_from": "title"}}


def projects() -> list[str]:
    return sorted(p.name for p in PROJECTS_DIR.iterdir() if (p / "project.json").exists()) if PROJECTS_DIR.is_dir() else []


def current() -> str | None:
    sys.path.insert(0, str(ROOT / "scripts"))
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    from _common import active_project  # noqa: E402
    return active_project(PROJECTS_DIR, ACTIVE_FILE)


def _is_link(p: Path) -> bool:
    if p.is_symlink():
        return True
    try:  # Windows junction
        return os.name == "nt" and p.exists() and p.resolve() != p.absolute()
    except OSError:
        return False


def _link(dst: Path, src: Path) -> str:
    if _is_link(dst):
        if os.name == "nt" and not dst.is_symlink():
            os.rmdir(dst)
        else:
            dst.unlink()
    elif dst.exists():
        raise SystemExit(f"{dst.name}/ ở root là thư mục thật, không phải link — đã migrate chưa? "
                         f"Chuyển nó vào projects/<slug>/ rồi chạy lại.")
    if os.name == "nt":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(dst), str(src)], capture_output=True, text=True)
        if r.returncode == 0:
            return "junction"
        raise SystemExit(f"Không tạo được junction {dst} → {src}: {r.stderr.strip()}")
    dst.symlink_to(os.path.relpath(src, dst.parent), target_is_directory=True)
    return "symlink"


def cmd_list(_a) -> int:
    names = projects()
    try:
        act = current()
    except Exception as e:  # noqa: BLE001
        act, err = None, str(e)
    else:
        err = ""
    if not names:
        print("Chưa có project nào. Tạo: python scripts/project.py new <slug> --name … --domain …")
        return 0
    for n in names:
        cfg = json.loads((PROJECTS_DIR / n / "project.json").read_text(encoding="utf-8"))
        mark = "*" if n == act else " "
        print(f"{mark} {n:<16} {cfg.get('name', ''):<28} {cfg.get('host', ''):<32} packs: {','.join(cfg.get('packs', [])) or '-'}")
    if err:
        print(f"\n⚠️ {err}")
    return 0


def cmd_current(_a) -> int:
    try:
        slug = current()
    except Exception as e:  # noqa: BLE001
        print(e, file=sys.stderr)
        return 1
    if not slug:
        print("(chưa có projects/ — layout cũ)")
        return 1
    src = "env MKT_PROJECT" if os.environ.get("MKT_PROJECT") else (".active-project" if ACTIVE_FILE.exists() else "project duy nhất")
    print(slug)
    print(f"  nguồn: {src} · root: projects/{slug}/", file=sys.stderr)
    return 0


def cmd_use(a) -> int:
    if a.slug not in projects():
        print(f"Không có project '{a.slug}'. Có: {', '.join(projects()) or '(trống)'}", file=sys.stderr)
        return 1
    ACTIVE_FILE.write_text(a.slug + "\n", encoding="utf-8")
    for name in LINKS:
        kind = _link(ROOT / name, PROJECTS_DIR / a.slug / name)
        print(f"{kind:<9}{name} -> projects/{a.slug}/{name}")
    print(f"Active: {a.slug}")
    if os.environ.get("MKT_PROJECT") and os.environ["MKT_PROJECT"] != a.slug:
        print(f"⚠️ Env MKT_PROJECT={os.environ['MKT_PROJECT']} vẫn thắng .active-project trong terminal này.")
    return 0


def _render(text: str, ctx: dict) -> str:
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(ctx.get(m.group(1), m.group(0))), text)


def cmd_new(a) -> int:
    slug = a.slug
    if not SLUG_RE.match(slug):
        print("Slug: chữ thường, số, gạch ngang (2-41 ký tự).", file=sys.stderr)
        return 1
    dest = PROJECTS_DIR / slug
    if dest.exists():
        print(f"projects/{slug}/ đã tồn tại.", file=sys.stderr)
        return 1
    domain = re.sub(r"^https?://", "", a.domain).strip("/")
    bare = re.sub(r"^www\.", "", domain)
    host = f"https://{domain}"
    packs = [p for p in (a.packs.split(",") if a.packs else []) if p]
    if a.industry and not packs and (PACKS_DIR / a.industry).is_dir():
        packs = [a.industry]
    missing = [p for p in packs if not (PACKS_DIR / p).is_dir()]
    if missing:
        print(f"Pack không tồn tại: {', '.join(missing)} (có: {', '.join(sorted(p.name for p in PACKS_DIR.iterdir() if p.is_dir()))})",
              file=sys.stderr)
        return 1
    brand = a.brand or a.name
    cfg = {
        "slug": slug, "name": a.name, "brand": brand, "author": a.author or a.name,
        "industry": a.industry or "general", "packs": packs, "language": a.language,
        "host": host, "own_domains": [bare], "content_path": a.content_path,
        "primary_cta_path": a.cta_path or "", "sitemap_url": f"{host}/sitemap.xml",
        "gsc_property": f"sc-domain:{bare}", "gsc_site": f"{host}/",
        "created": date.today().isoformat(),
    }
    publish = getattr(a, "publish", None) or "cms-html"
    cfg["output"] = {"format": "markdown", "publish": publish, "language": a.language,
                     "market": getattr(a, "market", None) or ("VN" if a.language == "vi" else ""), "rules": {}}
    if publish in LINT_DEFAULTS:
        cfg["lint"] = dict(LINT_DEFAULTS[publish])
    ctx = {**cfg, "today": cfg["created"], "packs_list": ", ".join(packs) or "(không)"}
    shutil.copytree(TEMPLATE, dest)
    for f in dest.rglob("*"):
        if f.is_file() and f.suffix in {".md", ".json", ".csv", ".txt"}:
            f.write_text(_render(f.read_text(encoding="utf-8"), ctx), encoding="utf-8")
    for d in KNOWLEDGE_DIRS:
        (dest / "knowledge" / d).mkdir(parents=True, exist_ok=True)
    for d in ("cache", "memory/instincts-by-scope", "rules"):
        (dest / d).mkdir(parents=True, exist_ok=True)
    (dest / "project.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ projects/{slug}/ ({a.name}, {host}, packs: {ctx['packs_list']})")
    print(f"→ python scripts/project.py use {slug}   rồi /setup để điền brand, persona, đối thủ.")
    return 0


def check_one(slug: str) -> list[str]:
    root = PROJECTS_DIR / slug
    errs: list[str] = []
    try:
        cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"project.json: {e}"]
    errs += [f"project.json thiếu `{k}`" for k in REQUIRED_KEYS if k not in cfg]
    if cfg.get("slug") not in (None, slug):
        errs.append(f"project.json slug = {cfg.get('slug')} ≠ thư mục {slug}")
    errs += [f"pack `{p}` không có trong .agents/packs/" for p in cfg.get("packs", []) if not (PACKS_DIR / p).is_dir()]
    for f in ("context.md", "knowledge/1-brand", "knowledge/3-seo/content", "knowledge/0-dashboard", "memory"):
        if not (root / f).exists():
            errs.append(f"thiếu {f}")
    return errs


def warn_one(slug: str) -> list[str]:
    """Not blocking: what makes output generic instead of project-specific."""
    root = PROJECTS_DIR / slug
    try:
        cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    warns = []
    out = cfg.get("output")
    if not out:
        warns.append("chưa khai khối `output` (format / publish / market / rules) — đang dùng mặc định")
    elif out.get("publish") and out["publish"] not in PUBLISH_TARGETS:
        warns.append(f"output.publish `{out['publish']}` không thuộc {', '.join(PUBLISH_TARGETS)}")
    golden = root / ((out or {}).get("golden") or "knowledge/1-brand/golden.json")
    if not golden.exists():
        warns.append("chưa có bài mẫu golden (python scripts/golden_compare.py --pick)")
    for f in ("knowledge/1-brand/brand.json", "knowledge/1-brand/DESIGN.md"):
        if not (root / f).exists():
            warns.append(f"thiếu brand kit {f} — mọi thiết kế phải hỏi user")
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        import rules
        warns += [f"rule: {x}" for x in rules.check(slug) if f"projects/{slug}/" in x or "project.json" in x]
    except Exception:  # noqa: BLE001
        pass
    return warns


def cmd_check(a) -> int:
    names = [a.slug] if a.slug else projects()
    bad = 0
    for n in names:
        errs = check_one(n)
        warns = warn_one(n)
        print(f"{'FAIL' if errs else 'OK  '} {n}" + "".join(f"\n     - {e}" for e in errs)
              + "".join(f"\n     ⚠ {w}" for w in warns))
        bad += bool(errs)
    return 1 if bad else 0


def cmd_allow(a) -> int:
    """Open cross-project access for the guard hook — only when the user explicitly asks."""
    import time
    if a.slug not in projects():
        print(f"Không có project '{a.slug}'.", file=sys.stderr)
        return 1
    if a.off:
        CROSS_FILE.unlink(missing_ok=True)
        print("Đã đóng truy cập chéo project.")
        return 0
    CROSS_FILE.write_text(json.dumps({"slug": a.slug, "until": time.time() + a.minutes * 60}) + "\n", encoding="utf-8")
    print(f"Cho phép chạm projects/{a.slug}/ trong {a.minutes} phút (hook guard_project). Tắt: project.py allow {a.slug} --off")
    return 0


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    sub.add_parser("current").set_defaults(fn=cmd_current)
    u = sub.add_parser("use"); u.add_argument("slug"); u.set_defaults(fn=cmd_use)
    n = sub.add_parser("new")
    n.add_argument("slug")
    n.add_argument("--name", required=True, help="tên hiển thị / pháp nhân")
    n.add_argument("--domain", required=True, help="www.example.vn")
    n.add_argument("--brand", help="tên ngắn dùng trong bài (mặc định = --name)")
    n.add_argument("--author", help="đứng tên bài (mặc định = --name)")
    n.add_argument("--industry", help="ngành; trùng tên pack trong .agents/packs/ thì tự bật pack đó")
    n.add_argument("--packs", help="danh sách pack, phẩy ngăn cách (vd finance-vn)")
    n.add_argument("--content-path", default="/blog/", help="thư mục URL bài SEO (mặc định /blog/)")
    n.add_argument("--cta-path", help="URL chuyển đổi chính, vd /dang-ky")
    n.add_argument("--language", default="vi")
    n.add_argument("--publish", choices=PUBLISH_TARGETS, default="cms-html",
                   help="bài rời workspace ở dạng nào: cms-html (dán CMS), json-content (site_sync), markdown")
    n.add_argument("--market", help="thị trường, vd VN (mặc định VN khi --language vi)")
    n.set_defaults(fn=cmd_new)
    al = sub.add_parser("allow", help="mở truy cập chéo 1 project cho hook (chỉ khi user yêu cầu rõ)")
    al.add_argument("slug"); al.add_argument("--minutes", type=int, default=60); al.add_argument("--off", action="store_true")
    al.set_defaults(fn=cmd_allow)
    c = sub.add_parser("check"); c.add_argument("slug", nargs="?"); c.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
