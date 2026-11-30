"""Which model a skill should run on, for the coding agent in use (.agents/model-tiers.json).

Claude Code switches by itself (`model:` in SKILL.md). Other agents (Gemini CLI, Codex, Antigravity…)
cannot switch mid-session, so the agent prints this hint and the user changes the model by hand.

  python scripts/model_hint.py <skill>        # 1 line: tier + recommended model for the detected agent
  python scripts/model_hint.py --table        # tier table for the detected agent
  MKT_AGENT=codex python scripts/model_hint.py write   # force the agent name
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

TIERS_FILE = Path(__file__).resolve().parents[1] / ".agents" / "model-tiers.json"


def load() -> dict:
    return json.loads(TIERS_FILE.read_text(encoding="utf-8")) if TIERS_FILE.exists() else {}


def detect_agent() -> str:
    """Best-effort agent name; MKT_AGENT wins. Returns '' when unknown."""
    env = os.environ
    if env.get("MKT_AGENT"):
        return env["MKT_AGENT"].strip().lower()
    if env.get("CLAUDECODE") or env.get("CLAUDE_CODE_ENTRYPOINT"):
        return "claude-code"
    if env.get("GEMINI_CLI") == "1":  # set by Gemini CLI for its shell tool (IDE vars alone are not enough)
        return "gemini-cli"
    if any(k.startswith("CODEX_") for k in env):
        return "codex"
    ai = env.get("AI_AGENT", "").lower()
    for name in ("claude-code", "gemini", "codex", "antigravity", "cursor"):
        if name in ai:
            return "gemini-cli" if name == "gemini" else name
    if "antigravity" in env.get("__CFBundleIdentifier", "").lower() or env.get("ANTIGRAVITY_AGENT"):
        return "antigravity"
    return ""


def tier_of(cfg: dict, skill: str) -> str:
    return cfg.get("skills", {}).get(skill, cfg.get("default", "standard"))


def table_line(cfg: dict, agent: str) -> str:
    m = cfg.get("agents", {}).get(agent)
    if agent == "claude-code":
        return "Model theo tier: Claude Code tự đổi theo `model:` của SKILL.md (haiku/sonnet/opus)."
    if not m:
        names = ", ".join(cfg.get("agents", {}))
        return (f"Model theo tier: không nhận ra agent — đặt MKT_AGENT=<{names}> hoặc tra bảng `agents` "
                f"trong .agents/model-tiers.json; mở skill nặng (write/outlining/drafting/optimize) thì nhắc user đổi model.")
    return (f"Model theo tier ({agent}, phải đổi tay): light {m.get('light') or '?'} · standard {m.get('standard') or '?'} · "
            f"heavy {m.get('heavy') or '?'} → khi mở skill chạy `python scripts/model_hint.py <skill>`.")


def hint(cfg: dict, skill: str, agent: str) -> str:
    tier = tier_of(cfg, skill)
    if agent == "claude-code":
        model = cfg.get("agents", {}).get("claude-code", {}).get(tier, "")
        return f"/{skill}: tier {tier} → {model} (Claude Code tự đổi, không cần làm gì)."
    model = cfg.get("agents", {}).get(agent, {}).get(tier, "")
    if not model:
        return f"/{skill}: tier {tier} — chưa có model cho agent '{agent or '?'}' trong model-tiers.json; tự chọn model tương ứng."
    return (f"⚙️ /{skill}: tier {tier} → nên chạy bằng **{model}**. Nếu model hiện tại khác, "
            f"nhắc user đổi (vd `/model`) trước khi làm tiếp.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill", nargs="?")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--agent", help="override detection (same as MKT_AGENT)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cfg, agent = load(), (a.agent or detect_agent())
    if a.table or not a.skill:
        print(table_line(cfg, agent))
    if a.skill:
        print(hint(cfg, a.skill.lstrip("/"), agent))
    return 0


if __name__ == "__main__":
    sys.exit(main())
