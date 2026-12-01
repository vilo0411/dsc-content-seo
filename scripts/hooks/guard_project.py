"""Claude Code PreToolUse hook - keep the agent inside the active project (AGENTS.md §0.5).

Blocks Read / Edit / Write / Grep / Glob / Bash that touch projects/<other>/ or another project's site repo.
Always allowed: projects/*/project.json (project.py list / portfolio read them), the active project.
Escape hatch when the user explicitly asks for cross-project work:
    python scripts/project.py allow <slug> [--minutes 60]     (writes .cross-project, gitignored)
or switch:  python scripts/project.py use <slug>

Exit 2 + stderr = block the call and show the message to the model. Any internal error = allow (exit 0).
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
CROSS_FILE = ROOT / ".cross-project"
PATH_KEYS = ("file_path", "path", "notebook_path")


def allowed_extra() -> set[str]:
    try:
        d = json.loads(CROSS_FILE.read_text(encoding="utf-8"))
        return {d["slug"]} if float(d.get("until", 0)) > time.time() else set()
    except (OSError, ValueError, KeyError):
        return set()


def site_repos(slugs: list[str]) -> dict[str, Path]:
    out = {}
    for s in slugs:
        try:
            cfg = json.loads((ROOT / "projects" / s / "project.json").read_text(encoding="utf-8"))
            repo = (cfg.get("site") or {}).get("repo")
            if repo:
                out[s] = Path(os.path.expanduser(repo)).resolve()
        except (OSError, ValueError):
            pass
    return out


def owner(path: Path, slugs: list[str], repos: dict[str, Path]) -> str | None:
    """Project slug a path belongs to (projects/<slug>/… or its site repo), None = engine / outside."""
    try:
        p = path.resolve()
    except OSError:
        p = path.absolute()
    try:
        parts = p.relative_to((ROOT / "projects").resolve()).parts
        if parts and parts[0] in slugs:
            return None if len(parts) == 2 and parts[1] == "project.json" else parts[0]
    except ValueError:
        pass
    for s, repo in repos.items():
        if p == repo or repo in p.parents:
            return s
    return None


def paths_of(tool: str, inp: dict, cwd: Path) -> list[Path]:
    out = []
    for k in PATH_KEYS:
        if inp.get(k):
            p = Path(os.path.expanduser(str(inp[k])))
            out.append(p if p.is_absolute() else cwd / p)
    if tool == "Glob" and inp.get("pattern"):
        pat = str(inp["pattern"]).split("*")[0]
        if pat:
            p = Path(os.path.expanduser(pat))
            out.append(p if p.is_absolute() else (out[0] if out else cwd) / p)
    if tool == "Bash":
        cmd = str(inp.get("command", ""))
        for m in re.finditer(r"(?:^|[\s\"'=(])((?:\.?/|~/)?[\w./~-]*projects/[a-z0-9-]+/[^\s\"';|&)]*)", cmd):
            p = Path(os.path.expanduser(m.group(1)))
            out.append(p if p.is_absolute() else cwd / p)
        for m in re.finditer(r"(~/[^\s\"';|&)]+)", cmd):
            out.append(Path(os.path.expanduser(m.group(1))))
    return out


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        data = json.load(sys.stdin)
        from _common import active_project, list_projects
        slugs = list_projects()
        if len(slugs) < 2:
            return 0
        active = active_project()
    except Exception:
        return 0
    tool = data.get("tool_name", "")
    cwd = Path(data.get("cwd") or ROOT)
    ok = {active} | allowed_extra()
    repos = site_repos(slugs)
    for p in paths_of(tool, data.get("tool_input") or {}, cwd):
        o = owner(p, slugs, repos)
        if o and o not in ok:
            print(f"Blocked: {p} thuộc project '{o}', project active là '{active}' (AGENTS.md §0.5 không trộn project). "
                  f"Chỉ khi user yêu cầu rõ việc trên '{o}': chạy `python scripts/project.py allow {o}` "
                  f"(mở 60 phút) hoặc `python scripts/project.py use {o}`, rồi làm lại.", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
