#!/usr/bin/env python3
"""Handoff note: what the agent was doing, so work survives context compaction, /clear or a switch of agent.

One file per project: projects/<p>/memory/handoff.md (gitignored, per machine). Two sections:
    ## Manual  — written by the agent after each gate / when the context is getting long (save)
    ## Auto    — rebuilt from the activity log + registry (save --auto; Claude Code PreCompact hook)

Usage:
    python scripts/handoff.py save --task "/write lai suat vcb" --slug lai-suat-vcb --gate "Gate 1 chờ duyệt" \
        --next "/approve outline rồi /drafting" [--note "user muốn bỏ H2 so sánh"] [--files a.md,b.md]
    python scripts/handoff.py save --auto [--hours 6]
    python scripts/handoff.py show [--max-age-days 3]     # nothing printed when there is no (recent) handoff
    python scripts/handoff.py clear
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PROJECT, PROJECT_MEMORY, setup_utf8  # noqa: E402

HANDOFF = Path(os.environ.get("MKT_HANDOFF_FILE") or PROJECT_MEMORY / "handoff.md")
SECTION_RE = re.compile(r"^## (Manual|Auto)\b.*$", re.M)
# registry status -> next step of the SEO pipeline (AGENTS.md §2.1)
NEXT_STEP = {
    "Planned": "/outlining (hoặc /write)",
    "Outlining": "viết tiếp outline → outline_lint → Gate 1",
    "Outline-Pending": "chờ user /approve outline (Gate 1)",
    "Outline-Approved": "/drafting",
    "In Progress": "draft → qa_gate.py → Gate 2",
    "Optimizing": "/optimize: proposal → duyệt → rewrite → qa_gate",
    "Draft-Approved": "/approve mục B (finalize)",
    "Finalized": "user dán CMS → /link backfill → /syndicate",
}


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _agent() -> str:
    if os.environ.get("CLAUDECODE") or os.environ.get("CLAUDE_PROJECT_DIR"):
        return "claude-code"
    if os.environ.get("CODEX_HOME") or os.environ.get("CODEX_SANDBOX"):
        return "codex"
    return os.environ.get("MKT_AGENT", "agent")


def _sections(text: str) -> dict[str, str]:
    out, marks = {}, list(SECTION_RE.finditer(text))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out[m.group(1)] = text[m.start():end].strip()
    return out


def _write(sections: dict[str, str]) -> None:
    HANDOFF.parent.mkdir(parents=True, exist_ok=True)
    body = "\n\n".join(sections[k] for k in ("Manual", "Auto") if sections.get(k))
    HANDOFF.write_text(f"# Handoff — {PROJECT or '-'}\n\n{body}\n", encoding="utf-8")


def _status(slug: str) -> str:
    try:
        import registry
        row = next((r for r in registry.load() if slug in (r["slug"], r.get("file_slug", ""))), None)
        return row["status"] if row else ""
    except BaseException:
        return ""


def manual_section(task: str, slug: str = "", gate: str = "", nxt: str = "", note: str = "", files: str = "") -> str:
    st = _status(slug) if slug else ""
    lines = [f"## Manual · {_now()} · {_agent()}", f"- Việc: {task}"]
    if slug:
        lines.append(f"- Bài: `{slug}`" + (f" (registry: {st})" if st else ""))
    if gate:
        lines.append(f"- Gate: {gate}")
    lines.append(f"- Bước tiếp: {nxt or NEXT_STEP.get(st, '?')}")
    if files:
        lines.append("- File: " + ", ".join(f"`{f.strip()}`" for f in files.split(",") if f.strip()))
    if note:
        lines.append(f"- Ghi chú: {note}")
    return "\n".join(lines)


def auto_section(hours: int = 6) -> str | None:
    """From the activity log: last target touched in the window, its status, files, next step."""
    try:
        import activity_log
        events = activity_log.read_events(since=(datetime.now() - timedelta(hours=hours)).isoformat(timespec="seconds"))
    except BaseException:
        events = []
    events = [e for e in events if e.get("target")]
    if not events:
        return None
    last = events[-1]
    target = last["target"]
    same = [e for e in events if e.get("target") == target]
    files = list(dict.fromkeys(e["path"] for e in same if e.get("path")))[-5:]
    st = _status(target) or last.get("status_to", "")
    lines = [f"## Auto · {_now()} · từ activity log {hours}h",
             f"- Việc cuối: {last.get('skill') or '?'} · {last.get('action')} · `{target}`" + (f" ({st})" if st else ""),
             f"- Bước tiếp (suy từ trạng thái): {NEXT_STEP.get(st, 'xem lại yêu cầu cuối của user')}"]
    if files:
        lines.append("- File: " + ", ".join(f"`{f}`" for f in files))
    others = list(dict.fromkeys(e["target"] for e in events if e["target"] != target))[-3:]
    if others:
        lines.append("- Cũng chạm: " + ", ".join(f"`{t}`" for t in others))
    return "\n".join(lines)


def read(max_age_days: float | None = None) -> str:
    if not HANDOFF.exists():
        return ""
    age = datetime.now() - datetime.fromtimestamp(HANDOFF.stat().st_mtime)
    if max_age_days is not None and age > timedelta(days=max_age_days):
        return ""
    return HANDOFF.read_text(encoding="utf-8").strip()


def main() -> int:
    setup_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("save")
    s.add_argument("--task")
    s.add_argument("--slug", default="")
    s.add_argument("--gate", default="")
    s.add_argument("--next", default="")
    s.add_argument("--note", default="")
    s.add_argument("--files", default="")
    s.add_argument("--auto", action="store_true")
    s.add_argument("--hours", type=int, default=6)
    s = sp.add_parser("show")
    s.add_argument("--max-age-days", type=float)
    sp.add_parser("clear")
    a = ap.parse_args()

    if a.cmd == "show":
        text = read(a.max_age_days)
        if text:
            print(text)
        return 0
    if a.cmd == "clear":
        HANDOFF.unlink(missing_ok=True)
        print("Đã xoá handoff.")
        return 0
    sections = _sections(read())
    if a.auto:
        auto = auto_section(a.hours)
        if not auto:
            print("Không có hoạt động nào gần đây — giữ nguyên handoff.")
            return 0
        sections["Auto"] = auto
    else:
        if not a.task:
            ap.error("save cần --task (hoặc --auto)")
        sections["Manual"] = manual_section(a.task, a.slug, a.gate, a.next, a.note, a.files)
    _write(sections)
    print(f"Đã lưu {HANDOFF}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
