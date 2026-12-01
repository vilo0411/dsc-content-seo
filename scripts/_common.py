#!/usr/bin/env python3
"""Shared helpers + project resolver for the marketing workspace scripts. Import only — do not run directly.

    from _common import ROOT, setup_utf8, unaccent, split_frontmatter, read_text, write_text
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # engine root (repo): .agents/, scripts/, tests/
ENGINE_ROOT = ROOT
PROJECTS_DIR = ROOT / "projects"
ACTIVE_FILE = ROOT / ".active-project"
PROJECT_ENV = "MKT_PROJECT"


class ProjectError(RuntimeError):
    pass


def list_projects(projects_dir: Path | None = None) -> list[str]:
    d = projects_dir or PROJECTS_DIR
    return sorted(p.name for p in d.iterdir() if (p / "project.json").exists()) if d.is_dir() else []


def active_project(projects_dir: Path | None = None, active_file: Path | None = None) -> str | None:
    """Slug of the project scripts work on: env MKT_PROJECT > .active-project > the only project > None.

    None means the legacy single-project layout (knowledge/ directly under the repo root)."""
    import os
    d = projects_dir or PROJECTS_DIR
    names = list_projects(d)
    if not names:
        return None
    af = active_file or ACTIVE_FILE
    slug = os.environ.get(PROJECT_ENV, "").strip() or (af.read_text(encoding="utf-8").strip() if af.exists() else "")
    if slug:
        if slug not in names:
            raise ProjectError(f"Project '{slug}' không tồn tại trong {d} (có: {', '.join(names)})")
        return slug
    if len(names) == 1:
        return names[0]
    raise ProjectError(f"Chưa chọn project. Chạy: python scripts/project.py use <slug>  (có: {', '.join(names)})")


def project_root(slug: str | None) -> Path:
    return PROJECTS_DIR / slug if slug else ROOT


def load_project_config(root: Path) -> dict:
    import json
    f = root / "project.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


PROJECT = active_project()
PROOT = project_root(PROJECT)          # project root: knowledge/, memory/, cache/, context.md, project.json
KB = PROOT / "knowledge"
CFG: dict = load_project_config(PROOT)
PROJECT_MEMORY = PROOT / "memory" if PROJECT else ROOT / ".agents/memory"
PROJECT_CACHE = PROOT / "cache" if PROJECT else ROOT / "scripts"
CORE_MEMORY = ROOT / ".agents/memory"   # engine-wide instincts (instincts-core.md)
PACKS_DIR = ROOT / ".agents/packs"


def cfg(key: str, default=None):
    """Value from the active project's project.json."""
    return CFG.get(key, default)


OUTPUT_FORMATS = ("markdown", "json-content")


def output_profile(c: dict | None = None) -> dict:
    """project.json `output` block with defaults filled in.

    format   = format agents write in the workspace (drafts / Final), publish = what leaves the workspace
    (cms-html: 4-cms export, json-content: site_sync to the site repo), rules = topic -> project rule file."""
    c = CFG if c is None else c
    o = dict(c.get("output") or {})
    site = c.get("site") or {}
    o.setdefault("format", "markdown")
    o.setdefault("publish", site.get("adapter") or "cms-html")
    o.setdefault("language", c.get("language", "vi"))
    o.setdefault("market", "VN" if o["language"] == "vi" else "")
    o.setdefault("voice", "knowledge/1-brand/profile.md")
    o.setdefault("golden", "knowledge/1-brand/golden.json")
    o.setdefault("rules", {})
    return o


def rel(p: Path | str) -> str:
    """POSIX path for display / logs: knowledge files as `knowledge/...` (project-relative, matches the
    root `knowledge` link), engine files repo-relative."""
    p = Path(p)
    cands = [p.absolute()]
    try:
        cands.append(p.resolve())
    except OSError:
        pass
    for c in cands:
        for base in (PROOT, ROOT):
            try:
                return c.relative_to(base).as_posix()
            except ValueError:
                continue
    return p.as_posix()


# Canonical project paths (single place to change if the layout moves)
CONTENT = KB / "3-seo/content"
SOURCES_DIR = CONTENT / "0-sources"
OUTLINES_DIR = CONTENT / "1-outlines"
PROPOSALS_DIR = CONTENT / "1-outlines"  # Proposal-*.md live next to outlines (1-proposals/ merged 2026-11-03)
DRAFTS_DIR = CONTENT / "2-drafts"
FINAL_DIR = CONTENT / "3-finalized"
STRATEGY_DIR = KB / "3-seo/strategy"
REGISTRY = STRATEGY_DIR / "pages.csv"  # one row per article URL (scripts/registry.py)
BACKLOG_FILE = STRATEGY_DIR / "sprint-backlog.md"
BRAND_DIR = KB / "1-brand"
PIPELINE_DIR = KB / "3-seo"  # all SEO: strategy/ content/ links/ logs/ (2026-11-19)
LOGS_DIR = PIPELINE_DIR / "logs"
REVISION_LOG = LOGS_DIR / "revision-log.md"
ANTI_AI_RULES = BRAND_DIR / "anti-ai-rules.md"
BLACKLIST_FILE = BRAND_DIR / "anti-ai-rules-blacklist.md"
GLOSSARY_FILE = BRAND_DIR / "glossary.md"
SITEMAP_CACHE = (PROJECT_CACHE / "sitemap-cache.json") if PROJECT else ROOT / ".agents/skills/link/scripts/sitemap-cache.json"
WORDCOUNT_DIR = ROOT / "scripts"
MEMORY_DIR = PROJECT_MEMORY

HOST = str(CFG.get("host", "")).rstrip("/")                       # https://www.example.com
OWN_DOMAINS: tuple[str, ...] = tuple(CFG.get("own_domains", ()))   # ("example.com",)
OWN_DOMAIN = OWN_DOMAINS[0] if OWN_DOMAINS else ""
BRAND = CFG.get("brand") or CFG.get("name", "")                    # short brand used in copy ("DSC")
BRAND_LOW = BRAND.lower()
BRAND_NAME = CFG.get("name", BRAND)                                # full legal / display name
AUTHOR = CFG.get("author") or BRAND_NAME
CONTENT_PATH = CFG.get("content_path", "/blog/")                   # URL folder of SEO articles
KB_URL = HOST + CONTENT_PATH                                       # https://www.example.com/blog/
CTA_PATH = CFG.get("primary_cta_path", "")
OPEN_ACCOUNT_URL = HOST + CTA_PATH if HOST and CTA_PATH else ""    # primary conversion URL
GSC_PROPERTY = CFG.get("gsc_property", "")
GSC_SITE = CFG.get("gsc_site", HOST + "/" if HOST else "")
PACKS: tuple[str, ...] = tuple(CFG.get("packs", ()))
USER_AGENT = f"Mozilla/5.0 (compatible; mkt-workspace-{PROJECT or 'default'}/1.0)"


def brand_regex(default_flags=re.I):
    """Compiled regex for the brand naming itself (project.json `brand_regex`, else the escaped brand)."""
    pat = CFG.get("brand_regex") or (re.escape(BRAND) if BRAND else r"(?!x)x")
    return re.compile(pat, default_flags)


def domain_re(prefix: str = r"https?://(www\.)?") -> str:
    """Regex alternation matching any own domain (e.g. dsc[.]com[.]vn)."""
    doms = "|".join(re.escape(d) for d in OWN_DOMAINS) or r"(?!x)x"
    return f"{prefix}(?:{doms})"


def setup_utf8() -> None:
    """Force UTF-8 on stdout/stderr (Windows consoles default to cp1252)."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def unaccent(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def slugify(s: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", unaccent(s))).strip("-")


def slug_from_path(p: Path | str) -> str:
    stem = Path(p).stem
    return re.sub(r"^(Final|Draft|Outline|Optimize|Proposal|Raw)-", "", stem)


def read_text(p: Path) -> tuple[str, str]:
    """Return (text with LF endings, original newline) so writers can preserve CRLF/LF."""
    raw = p.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    return raw.decode("utf-8-sig").replace("\r\n", "\n"), nl  # utf-8-sig: legacy Finals carry a BOM


def write_text(p: Path, text: str, nl: str = "\n") -> None:
    p.write_bytes(text.replace("\r\n", "\n").replace("\n", nl).encode("utf-8"))


def apply_aliases(fm: dict) -> dict:
    """Fill engine keys (Title, Meta_Description…) from the project's own YAML keys when the article uses the
    site's schema (project.json `frontmatter_aliases`, e.g. {"Title": ["seoTitle", "title"]}). Values stay raw."""
    for key, alts in (CFG.get("frontmatter_aliases") or {}).items():
        if not fm.get(key):
            hit = next((fm[a] for a in alts if fm.get(a)), None)
            if hit is not None:
                fm[key] = hit.strip('"') if isinstance(hit, str) else hit
    return fm


def split_frontmatter(text: str) -> tuple[dict, int, list[str]]:
    """Return (frontmatter dict, body_start_line_index, all_lines). Nested YAML values are kept raw."""
    lines = text.split("\n")
    fm: dict[str, str] = {}
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return apply_aliases(fm), i + 1, lines
            m = re.match(r"^([A-Za-z_]+)\s*:\s*(.*)$", lines[i])
            if m:
                fm[m.group(1)] = m.group(2).strip()
    return fm, 0, lines


WORK_PREFIXES = ("Proposal-", "Optimize-", "Draft-", "")   # working files of one article (outline has no prefix)
DATE_FIELDS = ("Created", "Updated")                          # YYYY-MM-DD in the YAML of outline / proposal / draft


def working_files(slug: str) -> list[Path]:
    """Outline / Proposal / Draft / Optimize files of one article that are still in the working folders."""
    out = []
    for folder in (OUTLINES_DIR, DRAFTS_DIR):
        for prefix in WORK_PREFIXES:
            p = folder / f"{prefix}{slug}.md"
            if p.exists() and p not in out:
                out.append(p)
    return out


def stamp_frontmatter(p: Path, keep_mtime: bool = False, **fields: str) -> None:
    """Set top-level YAML keys (adds the `---` block if the file has none). Other lines stay untouched.
    keep_mtime: restore the file time (backfills must not look like edits to gate detection)."""
    import os
    st = p.stat()
    text, nl = read_text(p)
    lines = text.split("\n")
    # YAML block: leading `---` … `---`, or the old template's ```yaml / --- … --- / ``` fenced after the title
    start = 0 if lines and lines[0].strip() == "---" else next(
        (i + 1 for i in range(len(lines) - 1) if re.match(r"^```ya?ml\s*$", lines[i]) and lines[i + 1].strip() == "---"), None)
    if start is not None and "---" in (l.strip() for l in lines[start + 1:]):
        end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "---")
        for key, val in fields.items():
            hit = next((i for i in range(start + 1, end) if re.match(rf"^{key}\s*:", lines[i])), None)
            if hit is not None:
                lines[hit] = f"{key}: {val}"
            else:
                lines.insert(end, f"{key}: {val}")
                end += 1
    else:
        lines = ["---", *(f"{k}: {v}" for k, v in fields.items()), "---", ""] + lines
    write_text(p, "\n".join(lines), nl)
    if keep_mtime:
        os.utime(p, (st.st_atime, st.st_mtime))


def body_end(lines: list[str], start: int = 0) -> int:
    """Index of the Revision Log heading (content after it is not article body), or len(lines)."""
    for i in range(start, len(lines)):
        if re.match(r"^##\s+\**\s*(Revision Log|Nhật ký chỉnh sửa)", lines[i].strip(), re.I):
            return i
    return len(lines)


def relp(p: Path | str) -> Path:
    """Path form of rel(): `knowledge/...` for project files, repo-relative for engine files."""
    return Path(rel(p))
