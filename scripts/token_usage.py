#!/usr/bin/env python3
"""Token usage per session / skill / project, read from the agents' own transcripts (no API calls).

Sources (local files only):
    Claude Code  ~/.claude/projects/<repo path, non-alnum -> '-'>/<session>.jsonl  (+ <session>/subagents/*.jsonl)
    Codex        ~/.codex/sessions/**/*.jsonl   (only sessions whose cwd is this repo)
    Antigravity  no local transcript format known -> not counted

Usage:
    python scripts/token_usage.py scan                    # parse transcripts -> projects/<p>/knowledge/logs/usage/YYYY-MM.jsonl
    python scripts/token_usage.py stats [--month 2026-11] [--by skill|agent|model|project] [--all]
    python scripts/token_usage.py session <id-prefix>     # one session in detail

Fields per session: fresh = input + cache_write (new tokens the model had to read), cache_read, output,
startup = context of the first request (AGENTS.md + skill + system prompt), peak = largest request context,
compactions = times the context was summarised. On Max/Pro plans the limit is hit by fresh + output and by
long sessions (peak); cache_read is cheap but still counts toward the session window.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PROJECTS_DIR, ROOT, active_project, list_projects, setup_utf8  # noqa: E402

SKILLS_DIR = ROOT / ".agents/skills"
SKILL_PATH_RE = re.compile(r"\.agents/skills/([a-z0-9][a-z0-9-]*)/SKILL\.md")
COMMAND_RE = re.compile(r"<command-name>/?([a-z0-9][a-z0-9:-]*)</command-name>")
# Editing engine files = working on the workspace itself, not running a skill.
DEV_EDIT_RE = re.compile(r"(?:^|[/\s])(?:scripts|tests|\.agents|\.claude)/[^\s\"]+")
PATCH_FILE_RE = re.compile(r"\*\*\* (?:Add|Update|Delete) File: ([^\\\n\"]+)")
PROJECT_RE = re.compile(r"(?:projects/|MKT_PROJECT=|project\.py use )([a-z0-9][a-z0-9-]*)")


def _known_skills() -> set[str]:
    return {p.name for p in SKILLS_DIR.iterdir() if (p / "SKILL.md").exists()} if SKILLS_DIR.is_dir() else set()


def claude_dir(root: Path = ROOT) -> Path:
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    return base / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root))


def codex_dir() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "sessions"


def _empty(agent: str, sid: str) -> dict:
    return {"agent": agent, "session": sid, "start": "", "end": "", "requests": 0, "fresh": 0, "cache_read": 0,
            "output": 0, "startup": 0, "peak": 0, "compactions": 0, "subagent_tokens": 0,
            "models": {}, "skills": [], "dev": False, "project": "", "project_src": ""}


def _pick_project(hits: Counter, known: set[str]) -> str:
    hits = Counter({k: v for k, v in hits.items() if k in known})
    return hits.most_common(1)[0][0] if hits else ""


def _skills_read(rec: dict, s: str, known: set[str]) -> None:
    """SKILL.md paths inside one tool call; >2 at once is a listing / grep over skills, not running one."""
    names = set(SKILL_PATH_RE.findall(s))
    if len(names) <= 2:
        for name in names:
            _add_skill(rec, name, known)


def _add_skill(rec: dict, name: str, known: set[str], explicit: bool = False) -> None:
    """explicit = user typed /x or the Skill tool ran it (a SKILL.md read alone may be engine work)."""
    name = name.split(":")[-1]
    if name in known:
        if name not in rec["skills"]:
            rec["skills"].append(name)
        rec["explicit"] = rec.get("explicit") or explicit


def _sum_claude_usage(path: Path) -> tuple[dict[str, dict], list[str]]:
    """message id -> usage (dedup: one API response is written as several lines), plus timestamps."""
    by_id: dict[str, dict] = {}
    stamps: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("timestamp"):
            stamps.append(d["timestamp"])
        if d.get("type") != "assistant":
            continue
        m = d.get("message") or {}
        u = m.get("usage")
        if not u:
            continue
        by_id[m.get("id") or d.get("uuid", str(len(by_id)))] = {"usage": u, "model": m.get("model", ""),
                                                              "ts": d.get("timestamp", "")}
    return by_id, stamps


def parse_claude(path: Path, known_skills: set[str] | None = None, known_projects: set[str] | None = None) -> dict:
    known_skills = _known_skills() if known_skills is None else known_skills
    known_projects = set(list_projects()) if known_projects is None else known_projects
    rec = _empty("claude-code", path.stem)
    hits: Counter = Counter()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        t = d.get("type")
        if t == "system" and d.get("subtype") == "compact_boundary" or d.get("isCompactSummary"):
            rec["compactions"] += 1
        if t == "user":
            c = (d.get("message") or {}).get("content")
            s = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
            for name in COMMAND_RE.findall(s):
                _add_skill(rec, name, known_skills, explicit=True)
        elif t == "assistant":
            for block in (d.get("message") or {}).get("content") or []:
                if not isinstance(block, dict) or block.get("type") != "tool_use":
                    continue
                inp = block.get("input") or {}
                if block.get("name") == "Skill":
                    _add_skill(rec, str(inp.get("skill", "")), known_skills, explicit=True)
                s = json.dumps(inp, ensure_ascii=False)
                if block.get("name") in ("Edit", "Write", "MultiEdit", "NotebookEdit") and \
                        DEV_EDIT_RE.search(str(inp.get("file_path", ""))):
                    rec["dev"] = True
                _skills_read(rec, s, known_skills)
                hits.update(PROJECT_RE.findall(s))
    by_id, stamps = _sum_claude_usage(path)
    models: Counter = Counter()
    for item in sorted(by_id.values(), key=lambda x: x["ts"]):
        u = item["usage"]
        inp, cw, cr, out = (int(u.get(k) or 0) for k in
                            ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
        ctx = inp + cw + cr
        if not rec["requests"]:
            rec["startup"] = ctx
        rec["requests"] += 1
        rec["fresh"] += inp + cw
        rec["cache_read"] += cr
        rec["output"] += out
        rec["peak"] = max(rec["peak"], ctx)
        if item["model"]:
            models[item["model"]] += inp + cw + cr + out
    sub = path.with_suffix("") / "subagents"
    if sub.is_dir():
        for f in sub.glob("*.jsonl"):
            for item in _sum_claude_usage(f)[0].values():
                u = item["usage"]
                n = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                     "cache_read_input_tokens", "output_tokens"))
                rec["subagent_tokens"] += n
                if item["model"]:
                    models[item["model"]] += n
    rec["models"] = dict(models)
    if stamps:
        rec["start"], rec["end"] = min(stamps)[:19], max(stamps)[:19]
    rec["project"] = _pick_project(hits, known_projects)
    rec["project_src"] = "paths" if rec["project"] else ""
    return rec


def parse_codex(path: Path, root: Path = ROOT, known_skills: set[str] | None = None,
                known_projects: set[str] | None = None) -> dict | None:
    """None when the session did not run in this repo."""
    known_skills = _known_skills() if known_skills is None else known_skills
    known_projects = set(list_projects()) if known_projects is None else known_projects
    rec = None
    hits: Counter = Counter()
    models: Counter = Counter()
    last_total: dict = {}
    stamps: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        t, p = d.get("type"), d.get("payload") or {}
        if d.get("timestamp"):
            stamps.append(d["timestamp"])
        if t == "session_meta":
            cwd = str(p.get("cwd") or "")
            if not cwd.startswith(str(root)):
                return None
            rec = _empty("codex", str(p.get("id") or path.stem))
            continue
        if rec is None:
            continue
        if t == "turn_context" and p.get("model"):
            models[p["model"]] += 0
        if t == "compacted" or p.get("type") in ("compacted", "context_compacted"):
            rec["compactions"] += 1
        if p.get("type") == "token_count":
            info = p.get("info") or {}
            lu = info.get("last_token_usage") or {}
            ctx = int(lu.get("input_tokens") or 0)
            if ctx:
                if not rec["requests"]:
                    rec["startup"] = ctx
                rec["requests"] += 1
                rec["peak"] = max(rec["peak"], ctx)
            last_total = info.get("total_token_usage") or last_total
        if t == "response_item":
            s = json.dumps(p, ensure_ascii=False)
            if p.get("type") in ("function_call", "custom_tool_call", "local_shell_call"):
                _skills_read(rec, s, known_skills)
                hits.update(PROJECT_RE.findall(s))
                if any(DEV_EDIT_RE.search(" " + f) for f in PATCH_FILE_RE.findall(s)):
                    rec["dev"] = True
            if p.get("type") == "message" and p.get("role") == "user":
                # Codex injects AGENTS.md as a user message: only a message that *starts* with /x is a command.
                for part in p.get("content") or []:
                    m = re.match(r"\s*/([a-z0-9][a-z0-9-]*)\b", str((part or {}).get("text", "")))
                    if m:
                        _add_skill(rec, m.group(1), known_skills, explicit=True)
    if rec is None:
        return None
    inp, cached = int(last_total.get("input_tokens") or 0), int(last_total.get("cached_input_tokens") or 0)
    rec["fresh"] = inp - cached
    rec["cache_read"] = cached
    rec["output"] = int(last_total.get("output_tokens") or 0)
    total = inp + rec["output"]
    rec["models"] = {m: total for m in models} if models else {}
    if stamps:
        rec["start"], rec["end"] = min(stamps)[:19], max(stamps)[:19]
    rec["project"] = _pick_project(hits, known_projects)
    rec["project_src"] = "paths" if rec["project"] else ""
    return rec


def _activity_project(rec: dict, windows: dict[str, list[str]]) -> str:
    """Project whose activity log has events inside the session's time window."""
    if not rec["start"]:
        return ""
    best, n_best = "", 0
    for slug, stamps in windows.items():
        n = sum(1 for ts in stamps if rec["start"] <= ts <= rec["end"])
        if n > n_best:
            best, n_best = slug, n
    return best


def _activity_windows() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for slug in list_projects():
        stamps = []
        for f in (PROJECTS_DIR / slug / "knowledge/logs/activity").glob("*.jsonl"):
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                try:
                    stamps.append(json.loads(line).get("ts", ""))
                except ValueError:
                    pass
        out[slug] = stamps
    return out


def collect(claude: Path | None = None, codex: Path | None = None) -> list[dict]:
    known_s, known_p = _known_skills(), set(list_projects())
    recs: list[dict] = []
    cdir = claude or claude_dir()
    if cdir.is_dir():
        recs += [parse_claude(f, known_s, known_p) for f in sorted(cdir.glob("*.jsonl"))]
    xdir = codex or codex_dir()
    if xdir.is_dir():
        for f in sorted(xdir.rglob("*.jsonl")):
            r = parse_codex(f, ROOT, known_s, known_p)
            if r:
                recs.append(r)
    recs = [r for r in recs if r["requests"]]
    windows = _activity_windows()
    try:
        fallback = active_project() or ""
    except Exception:
        fallback = ""
    for r in recs:
        if not r["project"]:
            r["project"] = _activity_project(r, windows)
            r["project_src"] = "activity" if r["project"] else ""
        if not r["project"] and fallback:
            r["project"], r["project_src"] = fallback, "active"
    return recs


def usage_dir(slug: str) -> Path:
    return PROJECTS_DIR / slug / "knowledge/logs/usage"


def load_usage(slugs: list[str]) -> list[dict]:
    out = []
    for slug in slugs:
        for f in sorted(usage_dir(slug).glob("*.jsonl")):
            out += [json.loads(line) for line in f.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
    return out


def save(recs: list[dict]) -> dict[str, int]:
    """Merge into per-project monthly files keyed by (agent, session): transcripts get pruned, history stays."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in recs:
        if r["project"]:
            groups[(r["project"], (r["start"] or "0000-00")[:7])].append(r)
    written: dict[str, int] = {}
    for (slug, month), items in groups.items():
        f = usage_dir(slug) / f"{month}.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        old = {}
        if f.exists():
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip():
                    o = json.loads(line)
                    old[(o["agent"], o["session"])] = o
        for r in items:
            old[(r["agent"], r["session"])] = r
        rows = sorted(old.values(), key=lambda x: x["start"])
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        written[f"{slug}/{month}"] = len(items)
    # A session whose project changed (better attribution) must not stay in the old file.
    keys = {(r["agent"], r["session"], r["project"]) for r in recs}
    for slug in list_projects():
        for f in usage_dir(slug).glob("*.jsonl"):
            rows = [json.loads(line) for line in f.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
            keep = [o for o in rows if not any(k[0] == o["agent"] and k[1] == o["session"] and k[2] != slug
                                              for k in keys)]
            if len(keep) != len(rows):
                f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    return written


def _k(n: float) -> str:
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(int(n))


def aggregate(recs: list[dict], by: str) -> list[tuple[str, dict]]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in recs:
        if by == "skill":
            keys = r["skills"] or ["(dev engine)" if r.get("dev") else "(không skill)"]
            if r.get("dev") and not r.get("explicit"):
                keys = ["(dev engine)"]
        elif by == "model":
            keys = list(r["models"]) or ["?"]
        else:
            keys = [r.get(by) or "?"]
        for k in keys:
            groups[k].append(r)
    rows = []
    for k, items in groups.items():
        n = len(items)
        fresh = sum(i["fresh"] for i in items)
        cr = sum(i["cache_read"] for i in items)
        rows.append((k, {"sessions": n, "fresh": fresh, "cache_read": cr, "output": sum(i["output"] for i in items),
                         "sub": sum(i["subagent_tokens"] for i in items),
                         "startup": sum(i["startup"] for i in items) / n, "peak": max(i["peak"] for i in items),
                         "compactions": sum(i["compactions"] for i in items),
                         "cache_pct": 100 * cr / (cr + fresh) if cr + fresh else 0}))
    return sorted(rows, key=lambda x: -(x[1]["fresh"] + x[1]["output"]))


def cmd_stats(a) -> int:
    slugs = list_projects() if a.all else [active_project()]
    recs = load_usage(slugs)
    if a.month:
        recs = [r for r in recs if r["start"].startswith(a.month)]
    if not recs:
        print("Chưa có dữ liệu. Chạy: python scripts/token_usage.py scan")
        return 1
    print(f"{len(recs)} session · project: {', '.join(slugs)}{' · tháng ' + a.month if a.month else ''}")
    print(f"{a.by:<22} {'sess':>4} {'fresh':>7} {'out':>6} {'cache%':>6} {'đầu/ss':>7} {'peak':>6} {'nén':>3} {'sub':>6}")
    for k, s in aggregate(recs, a.by):
        print(f"{k[:22]:<22} {s['sessions']:>4} {_k(s['fresh']):>7} {_k(s['output']):>6} {s['cache_pct']:>5.0f}% "
              f"{_k(s['startup']):>7} {_k(s['peak']):>6} {s['compactions']:>3} {_k(s['sub']):>6}")
    print("fresh = input mới + cache write · đầu/ss = context TB ở request đầu (AGENTS.md + skill) · "
          "nén = số lần compaction · sub = token subagent")
    return 0


def cmd_scan(a) -> int:
    recs = collect(Path(a.claude_dir) if a.claude_dir else None, Path(a.codex_dir) if a.codex_dir else None)
    written = save(recs)
    by_src = Counter(r["project_src"] or "none" for r in recs)
    print(f"{len(recs)} session (claude-code {sum(r['agent'] == 'claude-code' for r in recs)}, "
          f"codex {sum(r['agent'] == 'codex' for r in recs)}) · gán project theo: {dict(by_src)}")
    for k, n in sorted(written.items()):
        print(f"  {k}: {n}")
    print("Antigravity: chưa đọc được transcript, không tính.")
    return 0


def cmd_session(a) -> int:
    for r in load_usage(list_projects()):
        if r["session"].startswith(a.id):
            print(json.dumps(r, ensure_ascii=False, indent=2))
            return 0
    print(f"Không thấy session {a.id} (đã scan chưa?)")
    return 1


def main() -> int:
    setup_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("scan", help="đọc transcript, ghi usage log")
    s.add_argument("--claude-dir")
    s.add_argument("--codex-dir")
    s.set_defaults(fn=cmd_scan)
    s = sp.add_parser("stats", help="tổng hợp")
    s.add_argument("--month")
    s.add_argument("--by", choices=("skill", "agent", "model", "project"), default="skill")
    s.add_argument("--all", action="store_true", help="mọi project (mặc định: project active)")
    s.set_defaults(fn=cmd_stats)
    s = sp.add_parser("session", help="1 session chi tiết")
    s.add_argument("id")
    s.set_defaults(fn=cmd_session)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
