"""Token / output / isolation layer: rules resolution, handoff, token usage parsing, project guard,
golden compare, model tiers. Fixtures only; never touches real projects or transcripts."""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "hooks"))
import golden_compare  # noqa: E402
import guard_project  # noqa: E402
import handoff  # noqa: E402
import link_agent_dirs  # noqa: E402
import rules  # noqa: E402
import token_usage  # noqa: E402


def write(p: Path, text: str) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)


class RulesTest(Tmp):
    def setUp(self):
        super().setUp()
        b = self.base
        write(b / "projects/a/project.json", json.dumps({"packs": ["pk"]}))
        write(b / "projects/b/project.json", json.dumps({"packs": [], "output": {"rules": {"cta": "rules/cta.md"}}}))
        write(b / "engine/fmt.md", "---\ntopic: formatting\n---\nengine")
        write(b / "packs/pk/rules/comp.md", "---\ntopic: compliance\n---\n")
        write(b / "projects/a/rules/fmt-json.md", "---\ntopic: formatting\nmode: override\n---\n")
        write(b / "projects/a/rules/old.md", "Áp dụng cho `.agents/workflows/`")
        write(b / "projects/b/rules/cta.md", "no frontmatter")
        for name, val in (("PROJECTS_DIR", b / "projects"), ("PACKS_DIR", b / "packs"),
                          ("ENGINE_RULES", b / "engine"), ("ROOT", b)):
            p = patch.object(rules, name, val)
            p.start()
            self.addCleanup(p.stop)

    def test_project_override_hides_engine(self):
        use, skipped = rules.resolve("formatting", "a")
        self.assertEqual([f.name for _, f, _ in use], ["fmt-json.md"])
        self.assertEqual([f.name for _, f, _ in skipped], ["fmt.md"])

    def test_extend_reads_all_layers_and_pack_only_for_its_project(self):
        self.assertEqual([f.name for _, f, _ in rules.resolve("formatting", "b")[0]], ["fmt.md"])
        self.assertTrue(rules.resolve("compliance", "a")[0])
        self.assertFalse(rules.resolve("compliance", "b")[0])

    def test_output_rules_maps_file_without_frontmatter(self):
        self.assertEqual([f.name for _, f, _ in rules.resolve("cta", "b")[0]], ["cta.md"])

    def test_check_reports_missing_topic_and_stale_refs(self):
        issues = "\n".join(rules.check("a"))
        self.assertIn("old.md: thiếu `topic:`", issues)
        self.assertIn(".agents/workflows/", issues)


class HandoffTest(Tmp):
    def test_manual_and_auto_sections_coexist(self):
        f = self.base / "handoff.md"
        with patch.object(handoff, "HANDOFF", f), patch.object(handoff, "_status", return_value="Outline-Approved"):
            handoff._write({"Manual": handoff.manual_section("/write x", slug="x", gate="Gate 1")})
            secs = handoff._sections(handoff.read())
            secs["Auto"] = "## Auto · now\n- Việc cuối: a"
            handoff._write(secs)
            text = handoff.read()
        self.assertIn("## Manual", text)
        self.assertIn("Bước tiếp: /drafting", text)
        self.assertIn("## Auto", text)

    def test_old_handoff_is_hidden(self):
        f = write(self.base / "h.md", "# Handoff\n\n## Manual · x")
        old = time.time() - 5 * 86400
        import os
        os.utime(f, (old, old))
        with patch.object(handoff, "HANDOFF", f):
            self.assertEqual(handoff.read(max_age_days=3), "")
            self.assertTrue(handoff.read())


class TokenUsageTest(Tmp):
    def claude_fixture(self) -> Path:
        lines = [
            {"type": "user", "timestamp": "2026-11-20T01:00:00Z",
             "message": {"content": "<command-name>/write</command-name>"}},
            # one API response written as two lines (same message id) must count once
            {"type": "assistant", "timestamp": "2026-11-20T01:00:05Z", "message": {
                "id": "m1", "model": "claude-x", "content": [{"type": "text", "text": "a"}],
                "usage": {"input_tokens": 10, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 0,
                          "output_tokens": 50}}},
            {"type": "assistant", "timestamp": "2026-11-20T01:00:06Z", "message": {
                "id": "m1", "model": "claude-x", "content": [{"type": "tool_use", "name": "Bash", "input": {
                    "command": "cat projects/b/context.md"}}],
                "usage": {"input_tokens": 10, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 0,
                          "output_tokens": 50}}},
            {"type": "system", "subtype": "compact_boundary", "timestamp": "2026-11-20T01:10:00Z"},
            {"type": "assistant", "timestamp": "2026-11-20T01:10:05Z", "message": {
                "id": "m2", "model": "claude-x", "content": [],
                "usage": {"input_tokens": 5, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 3000,
                          "output_tokens": 20}}},
        ]
        return write(self.base / "s1.jsonl", "\n".join(json.dumps(x) for x in lines))

    def test_claude_dedup_skill_project_compaction(self):
        r = token_usage.parse_claude(self.claude_fixture(), {"write"}, {"a", "b"})
        self.assertEqual(r["requests"], 2)
        self.assertEqual(r["fresh"], 1015)
        self.assertEqual(r["cache_read"], 3000)
        self.assertEqual(r["output"], 70)
        self.assertEqual(r["startup"], 1010)
        self.assertEqual(r["peak"], 3005)
        self.assertEqual(r["compactions"], 1)
        self.assertEqual(r["skills"], ["write"])
        self.assertEqual(r["project"], "b")

    def test_dev_session_and_skill_listing_not_counted_as_skill_use(self):
        lines = [{"type": "assistant", "timestamp": "2026-11-20T01:00:00Z", "message": {
            "id": "m", "content": [
                {"type": "tool_use", "name": "Bash", "input": {"command": "head .agents/skills/write/SKILL.md "
                                                                         ".agents/skills/cro/SKILL.md .agents/skills/link/SKILL.md"}},
                {"type": "tool_use", "name": "Edit", "input": {"file_path": "/r/scripts/x.py"}}],
            "usage": {"input_tokens": 1, "output_tokens": 1}}}]
        f = write(self.base / "s2.jsonl", json.dumps(lines[0]))
        r = token_usage.parse_claude(f, {"write", "cro", "link"}, set())
        self.assertEqual(r["skills"], [])
        self.assertTrue(r["dev"])
        self.assertEqual(token_usage.aggregate([r], "skill")[0][0], "(dev engine)")

    def test_codex_only_this_repo_and_agents_md_is_not_a_command(self):
        repo = self.base / "repo"
        lines = [
            {"type": "session_meta", "timestamp": "2026-11-20T01:00:00Z", "payload": {"id": "c1", "cwd": str(repo)}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "# AGENTS.md\nLệnh /write = …"}]}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "/optimize vwap"}]}},
            {"type": "event_msg", "timestamp": "2026-11-20T01:01:00Z", "payload": {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 20000}, "total_token_usage": {
                    "input_tokens": 50000, "cached_input_tokens": 40000, "output_tokens": 900}}}},
        ]
        f = write(self.base / "c.jsonl", "\n".join(json.dumps(x) for x in lines))
        r = token_usage.parse_codex(f, repo, {"write", "optimize"}, set())
        self.assertEqual(r["skills"], ["optimize"])
        self.assertEqual((r["fresh"], r["cache_read"], r["output"], r["startup"]), (10000, 40000, 900, 20000))
        self.assertIsNone(token_usage.parse_codex(f, self.base / "other", set(), set()))


class GuardProjectTest(Tmp):
    def setUp(self):
        super().setUp()
        self.root = self.base / "ws"
        for s in ("a", "b"):
            write(self.root / f"projects/{s}/project.json", "{}")
        p = patch.object(guard_project, "ROOT", self.root)
        p.start()
        self.addCleanup(p.stop)
        self.repos = {"b": (self.base / "site-b").resolve()}

    def owner_of(self, tool, inp):
        return [guard_project.owner(p, ["a", "b"], self.repos)
                for p in guard_project.paths_of(tool, inp, self.root)]

    def test_owner_detection(self):
        self.assertEqual(self.owner_of("Read", {"file_path": "projects/b/context.md"}), ["b"])
        self.assertEqual(self.owner_of("Read", {"file_path": "projects/b/project.json"}), [None])
        self.assertEqual(self.owner_of("Grep", {"path": str(self.base / "site-b/src")}), ["b"])
        self.assertEqual(self.owner_of("Read", {"file_path": "scripts/x.py"}), [None])
        self.assertIn("b", self.owner_of("Bash", {"command": "wc -l projects/b/knowledge/x.md | head"}))
        self.assertEqual(self.owner_of("Bash", {"command": "ls projects/*/rules"}), [])

    def test_allow_file_expires(self):
        f = self.base / ".cross"
        with patch.object(guard_project, "CROSS_FILE", f):
            f.write_text(json.dumps({"slug": "b", "until": time.time() + 60}))
            self.assertEqual(guard_project.allowed_extra(), {"b"})
            f.write_text(json.dumps({"slug": "b", "until": time.time() - 1}))
            self.assertEqual(guard_project.allowed_extra(), set())


class GoldenTest(Tmp):
    ART = """---
title: x
---

# Tiêu đề

Đoạn mở đầu có [link nội bộ](/kien-thuc/a) và [nguồn](https://sbv.gov.vn/x). Câu thứ hai ngắn gọn.

## Mục một

- ý một
- ý hai

| a | b |
|---|---|
| 1 | 2 |

## FAQ

### Câu hỏi một?

Trả lời một câu đầy đủ ở đây.
"""

    def test_stats_and_compare(self):
        s = golden_compare.stats(self.ART)
        self.assertEqual((s["h2"], s["h3"], s["faq"], s["tables"], s["lists"]), (2, 1, 1, 1, 2))
        self.assertEqual((s["links_internal"], s["links_external"]), (1, 1))
        draft = write(self.base / "d.md", self.ART + "\n## Thêm 1\n\nA.\n\n## Thêm 2\n\nB.\n\n## Thêm 3\n\nC.\n")
        res = {m["metric"]: m["status"] for m in golden_compare.compare(draft, {"articles": [{"stats": s}]})}
        self.assertEqual(res["h2"], "cao")
        self.assertEqual(res["tables"], "ok")
        self.assertEqual(golden_compare.compare(draft, {"articles": []}), [])


class ModelTierTest(unittest.TestCase):
    def test_frontmatter_model_replaced_not_duplicated(self):
        t = "---\nname: x\nmodel: haiku\ndescription: d\n---\nbody\n---\n"
        out = link_agent_dirs.set_frontmatter_model(t, "opus")
        self.assertEqual(out.count("model:"), 1)
        self.assertIn("model: opus", out)
        self.assertTrue(out.endswith("body\n---\n"))
        self.assertNotIn("model:", link_agent_dirs.set_frontmatter_model(t, ""))

    def test_tiers_file_covers_known_skills_and_roles(self):
        cfg = link_agent_dirs.load_tiers()
        skills = {p.parent.name for p in (ROOT / ".agents/skills").glob("*/SKILL.md")}
        self.assertFalse(set(cfg["skills"]) - skills, "tier for a skill that does not exist")
        for name, role in cfg["roles"].items():
            self.assertTrue((ROOT / role["file"]).exists(), name)
            self.assertIn(role["tier"], cfg["tiers"])
        self.assertEqual(link_agent_dirs.skill_model(cfg, "write"), cfg["agents"]["claude-code"]["heavy"])


if __name__ == "__main__":
    unittest.main()
