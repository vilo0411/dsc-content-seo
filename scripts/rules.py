#!/usr/bin/env python3
"""Which rule files apply to a topic for the active project, in priority order: project > pack > engine.

Every rule file declares its topic in YAML frontmatter:
    ---
    topic: formatting          # formatting · cta · compliance · anti-ai · naming · workflow · site · …
    mode: extend               # extend (default): read every layer, the higher layer wins on conflict
                               # override: lower layers of this topic are NOT read
    ---
Layers scanned:  projects/<p>/rules/*.md  >  .agents/packs/<pack>/rules/*.md (packs in project.json)  >  .agents/rules/*.md
project.json → output.rules {"<topic>": "rules/<file>.md"} can also map a file without frontmatter.

Usage:
    python scripts/rules.py formatting          # files to read for this topic, highest priority first
    python scripts/rules.py --list              # every topic of the active project
    python scripts/rules.py --check             # rule files with no topic, broken paths, stale references
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, PACKS_DIR, PROJECTS_DIR, active_project, load_project_config, setup_utf8  # noqa: E402

ENGINE_RULES = ROOT / ".agents/rules"
LAYER_LABEL = {"project": "project", "pack": "pack", "engine": "engine"}


def read_meta(p: Path) -> dict:
    """topic / mode / description from a leading '---' block (flat key: value only)."""
    lines = p.read_text(encoding="utf-8", errors="replace").split("\n")
    meta: dict[str, str] = {}
    if lines and lines[0].strip() == "---":
        for line in lines[1:40]:
            if line.strip() == "---":
                break
            m = re.match(r"^([A-Za-z_-]+)\s*:\s*(.*)$", line)
            if m:
                meta[m.group(1)] = m.group(2).strip().strip('"')
    return meta


def layers(slug: str | None) -> list[tuple[str, Path, dict]]:
    """(layer, file, meta) for every rule file visible to the project, highest priority first."""
    cfg = load_project_config(PROJECTS_DIR / slug) if slug else {}
    mapped = {str((PROJECTS_DIR / slug / v).resolve()): k
              for k, v in ((cfg.get("output") or {}).get("rules") or {}).items()} if slug else {}
    out: list[tuple[str, Path, dict]] = []
    if slug:
        for f in sorted((PROJECTS_DIR / slug / "rules").glob("*.md")):
            meta = read_meta(f)
            if str(f.resolve()) in mapped and not meta.get("topic"):
                meta["topic"] = mapped[str(f.resolve())]
            out.append(("project", f, meta))
    for pack in cfg.get("packs") or []:
        for f in sorted((PACKS_DIR / pack / "rules").glob("*.md")):
            out.append(("pack", f, read_meta(f)))
    for f in sorted(ENGINE_RULES.glob("*.md")):
        out.append(("engine", f, read_meta(f)))
    return out


def resolve(topic: str, slug: str | None) -> tuple[list[tuple[str, Path, dict]], list[tuple[str, Path, dict]]]:
    """(files to read, files skipped because a higher layer overrides the topic)."""
    hits = [x for x in layers(slug) if x[2].get("topic") == topic]
    use, skipped = [], []
    cut = None
    for layer, f, meta in hits:
        if cut and layer != cut:
            skipped.append((layer, f, meta))
            continue
        use.append((layer, f, meta))
        if meta.get("mode") == "override":
            cut = layer
    return use, skipped


def topics(slug: str | None) -> dict[str, list[tuple[str, Path, dict]]]:
    out: dict[str, list] = {}
    for x in layers(slug):
        out.setdefault(x[2].get("topic") or "(chưa gắn topic)", []).append(x)
    return out


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT.resolve()))
    except ValueError:
        return str(p)


STALE_REFS = (r"\.agents/workflows/", r"\.claude/commands/", r"/seo-optimize\b", r"learning-loop\.md")


def check(slug: str | None) -> list[str]:
    issues = []
    for layer, f, meta in layers(slug):
        if not meta.get("topic"):
            issues.append(f"{rel(f)}: thiếu `topic:` trong frontmatter")
        if meta.get("mode") not in (None, "", "extend", "override"):
            issues.append(f"{rel(f)}: mode '{meta['mode']}' không hợp lệ (extend|override)")
        text = f.read_text(encoding="utf-8", errors="replace")
        for pat in STALE_REFS:
            m = re.search(pat, text)
            if m:
                issues.append(f"{rel(f)}: tham chiếu cũ `{m.group(0)}` (không còn trong engine)")
    if slug:
        cfg = load_project_config(PROJECTS_DIR / slug)
        for k, v in ((cfg.get("output") or {}).get("rules") or {}).items():
            if not (PROJECTS_DIR / slug / v).exists():
                issues.append(f"project.json output.rules.{k}: không thấy {v}")
    return issues


def brief_lines(slug: str | None) -> list[str]:
    """One line per topic that the project changes (used by session_brief)."""
    out = []
    for t, items in sorted(topics(slug).items()):
        own = [x for x in items if x[0] == "project"]
        if own:
            mode = "override" if any(x[2].get("mode") == "override" for x in own) else "extend"
            out.append(f"{t} ({mode}): " + ", ".join(rel(x[1]) for x in own))
    return out


def main() -> int:
    setup_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic", nargs="?")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    slug = active_project()
    if a.check:
        issues = check(slug)
        print("\n".join(issues) if issues else "OK — mọi rule file có topic, không có tham chiếu cũ.")
        return 1 if issues else 0
    if a.list or not a.topic:
        for t, items in sorted(topics(slug).items()):
            print(f"{t}: " + " > ".join(f"{rel(f)} [{layer}{'·override' if m.get('mode') == 'override' else ''}]"
                                       for layer, f, m in items))
        return 0
    use, skipped = resolve(a.topic, slug)
    if not use:
        known = ", ".join(sorted(t for t in topics(slug) if not t.startswith("(")))
        print(f"Không có rule nào cho topic '{a.topic}' (có: {known})")
        return 1
    print(f"# Rule '{a.topic}' — project {slug or '-'} · đọc theo thứ tự, file trên thắng khi mâu thuẫn")
    for layer, f, meta in use:
        desc = f" — {meta['description']}" if meta.get("description") else ""
        print(f"{rel(f)}  [{layer}{'·override' if meta.get('mode') == 'override' else ''}]{desc}")
    for layer, f, _ in skipped:
        print(f"(bỏ qua, bị override) {rel(f)}  [{layer}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
