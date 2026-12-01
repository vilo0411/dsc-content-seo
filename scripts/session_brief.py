#!/usr/bin/env python3
"""Start-of-session brief (≤ 30 lines): active project, its config, packs, output profile, rule overrides,
work waiting for the user and the last handoff. Replaces opening project.json + pack README + topic_status
by hand. Every agent runs it first (AGENTS.md §0); Claude Code injects it through a SessionStart hook.

Usage:
    python scripts/session_brief.py            # human / agent text
    python scripts/session_brief.py --hook     # same text, never fails (exit 0 even without a project)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def _brief() -> list[str]:
    from _common import (ACTIVE_FILE, CFG, PACKS_DIR, PROJECT, PROJECT_ENV, list_projects,  # noqa: E402
                         output_profile)
    if not PROJECT:
        return ["Chưa có project nào trong projects/ — chạy: python scripts/project.py new <slug> …"]
    c = CFG
    src = f"env {PROJECT_ENV}" if os.environ.get(PROJECT_ENV) else ACTIVE_FILE.name
    out = [f"# Session — project `{PROJECT}` ({c.get('name', '')}) · nguồn: {src} · root projects/{PROJECT}/"]
    out.append(f"host {c.get('host', '?')} · bài {c.get('content_path', '?')} · CTA {c.get('primary_cta_path', '?')} · "
               f"GSC {c.get('gsc_property', '?')} · author {c.get('author', '?')} · brand {c.get('brand', '?')}")
    o = output_profile(c)
    out.append(f"Output: viết {o['format']} → xuất {o['publish']} · {o['language']}/{o['market'] or '-'} · "
               f"giọng {o['voice']}")
    lint = c.get("lint")
    if lint:
        out.append("Lint riêng: " + ", ".join(f"{k}={v}" for k, v in lint.items()))
    site = c.get("site")
    if site:
        out.append(f"Site repo: {site.get('repo')} ({site.get('adapter')}) — chỉ ghi qua site_sync.py push, "
                   f"không commit/deploy; readonly: {', '.join(site.get('readonly') or []) or '-'}")
    packs = c.get("packs") or []
    if packs:
        out.append("Packs: " + " · ".join(f"{p} → .agents/packs/{p}/README.md" for p in packs
                                           if (PACKS_DIR / p).is_dir()))
    try:
        import rules
        over = rules.brief_lines(PROJECT)
        if over:
            out.append("Rule riêng project (đọc qua `python scripts/rules.py <topic>`):")
            out += [f"  - {x}" for x in over]
    except Exception as e:  # never block the session on a rule parse error
        out.append(f"(rules.py lỗi: {e})")
    golden = Path(__file__).resolve().parents[1] / "projects" / PROJECT / o["golden"]
    if golden.is_file():
        try:
            n = len(json.loads(golden.read_text(encoding="utf-8")).get("articles", []))
            out.append(f"Golden: {n} bài mẫu → `golden_compare.py --brief` khi outline, `golden_compare.py <draft>` khi QA")
        except ValueError:
            out.append(f"Golden: {o['golden']} lỗi JSON")
    else:
        out.append("Golden: chưa có bài mẫu (`golden_compare.py --pick` để chọn)")
    try:
        import registry
        from topic_status import IN_PROGRESS
        rows = [r for r in registry.load() if r["status"] in IN_PROGRESS]
        if rows:
            shown = ", ".join(f"{r['slug']} ({r['status']})" for r in rows[:6])
            out.append(f"Đang làm {len(rows)} bài: {shown}{' …' if len(rows) > 6 else ''}")
    except BaseException:
        pass
    try:
        import model_hint
        agent = model_hint.detect_agent()
        if agent != "claude-code":  # Claude Code switches models itself; no need to spend a line
            out.append(model_hint.table_line(model_hint.load(), agent))
    except Exception:
        pass
    others = [p for p in list_projects() if p != PROJECT]
    if others:
        out.append(f"Project khác (không đọc/sửa trừ khi user yêu cầu): {', '.join(others)}")
    try:
        import handoff
        h = handoff.read(max_age_days=3)
        if h:
            out.append("")
            out += h.splitlines()[1:16]
            out.append("→ Có handoff: xác nhận với user việc đang dở trước khi làm việc mới.")
    except Exception:
        pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hook", action="store_true", help="Claude Code SessionStart: never fail")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        lines = _brief()
    except Exception as e:  # ProjectError: several projects, none selected
        if not a.hook:
            print(f"Lỗi: {e}", file=sys.stderr)
            return 1
        lines = [f"⚠️ {e}", "Hỏi user làm project nào rồi: python scripts/project.py use <slug>"]
    if a.hook:
        # SessionStart hook: stdout becomes context; JSON form lets Claude Code tag it as additionalContext
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": "\n".join(lines)}}, ensure_ascii=False))
    else:
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
