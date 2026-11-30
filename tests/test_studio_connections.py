"""Local credentials are project scoped and never serialized in public results."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_connections as connections
import studio_data as sd
import marketing_studio as ms
import studio_worker as worker
import studio_production as production


class ConnectionsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.p = self.root / "projects/alpha"
        self.other = self.root / "projects/beta"
        for p in (self.p, self.other):
            sd.save(p / "project.json", {})

    def test_save_is_private_and_does_not_return_credentials(self):
        result = connections.save(self.p, {"login": "fixture-login", "password": "fixture-password"})
        self.assertNotIn("fixture-password", json.dumps(result))
        file = connections.settings_file(self.p)
        self.assertEqual(file.stat().st_mode & 0o777, 0o600)
        status = connections.status(self.p, self.root, {})
        self.assertTrue(status["configured"])
        self.assertNotIn("fixture-login", json.dumps(status))
        self.assertFalse(connections.status(self.other, self.root, {})["configured"])

    def test_agent_can_research_without_removing_workspace_sandbox(self):
        command = worker.agent_command("codex")
        self.assertIn("sandbox_workspace_write.network_access=true", command)
        self.assertEqual(command[command.index("--sandbox") + 1], "workspace-write")
        self.assertNotIn("danger-full-access", command)
        self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", command)

    def test_env_is_loaded_as_data_and_project_setting_wins(self):
        (self.root / ".env").write_text("DATAFORSEO_LOGIN='root-user'\nexport DATAFORSEO_PASSWORD='$(touch forbidden)'\nOTHER_KEY=ignored\n")
        env = connections.environment(self.p, self.root, {"DATAFORSEO_LOGIN": "process-user"})
        self.assertEqual(env["DATAFORSEO_LOGIN"], "process-user")
        self.assertEqual(env["DATAFORSEO_PASSWORD"], "$(touch forbidden)")
        self.assertNotIn("OTHER_KEY", env)
        connections.save(self.p, {"login": "project-user", "password": "project-password"})
        self.assertEqual(connections.environment(self.p, self.root, {})["DATAFORSEO_LOGIN"], "project-user")
        self.assertFalse((self.root / "forbidden").exists())

    def test_explicit_ca_configuration_is_preserved(self):
        env = connections.environment(self.p, self.root, {"SSL_CERT_FILE": "/custom/trusted.pem"})
        self.assertEqual(env["SSL_CERT_FILE"], "/custom/trusted.pem")
        env = connections.environment(self.p, self.root, {"SSL_CERT_DIR": "/custom/trusted"})
        self.assertNotIn("SSL_CERT_FILE", env)

    def test_saving_credentials_never_enters_task_queue_or_runner(self):
        app = ms.App(self.root, runner=lambda *args: self.fail("Credentials reached a worker"))
        self.addCleanup(lambda: app.pool.shutdown(wait=True))
        result = app.enqueue("alpha", "save_serp_connection", {"login": "fixture-login", "password": "fixture-password"})
        self.assertTrue(result["result"]["configured"])
        self.assertEqual(app.tasks("alpha"), [])

    def test_symlink_escape_rejected(self):
        (self.p / "cache").mkdir()
        (self.other / "cache").mkdir()
        (self.p / "cache/studio").symlink_to(self.other / "cache", target_is_directory=True)
        with self.assertRaises(sd.StudioError):
            connections.save(self.p, {"login": "user", "password": "password"})

    def test_missing_connection_blocks_before_any_agent_process(self):
        req = sd.create_request(self.p, {"kind": "seo", "title": "Keyword chưa có cache", "brief": "Lên dàn ý"})
        with patch.dict(os.environ, {}, clear=True), patch.object(worker, "ROOT", self.root), patch.object(worker.subprocess, "Popen") as spawn:
            result = worker.run_agent(self.p, req["id"])
        spawn.assert_not_called()
        self.assertTrue(result["blocked"])
        self.assertEqual(result["outcome"]["code"], "serp_config_missing")
        _, row = sd.request_by_id(self.p, req["id"])
        self.assertEqual(row["status"], "Chờ bổ sung")

    def test_cache_and_drafting_do_not_need_new_serp_connection(self):
        req = dict(kind="seo", skill="write", title="Bài", target="bai", brief="Viết")
        self.assertTrue(production.needs_serp(self.p, req))
        cache = self.p / "knowledge/raw/serp/bai.json"
        sd.save(cache, {"serp_features": {}, "organic": [{"url": "https://example.com"}]})
        self.assertFalse(production.needs_serp(self.p, req))
        cache.unlink()
        outline = self.p / "knowledge/3-seo/content/1-outlines/Outline-bai.md"
        outline.parent.mkdir(parents=True)
        outline.write_text("# Outline")
        self.assertFalse(production.needs_serp(self.p, req))
        self.assertFalse(production.needs_serp(self.p, {**req, "skill": "approve"}))

    def test_legacy_blocked_result_is_not_reported_as_success(self):
        req = sd.create_request(self.p, {"kind": "seo", "title": "Keyword", "brief": "Lên dàn ý"})
        (self.p / "knowledge/work-requests" / req["id"] / "result.md").write_text("---\nStatus: Chờ bổ sung dữ liệu\n---\nThiếu DATAFORSEO_LOGIN.")
        report = production.outcome(self.p, req)
        self.assertEqual(report["state"], "blocked")
        app = ms.App(self.root)
        self.addCleanup(lambda: app.pool.shutdown(wait=True))
        file = app.task_file("alpha", "op-1234567890abcdef")
        sd.save(file, {"id": "op-1234567890abcdef", "action": "run_agent", "status": "done", "request_id": req["id"], "created": sd.now(), "result": {}})
        task = app.tasks("alpha")[0]
        self.assertEqual(task["status"], "blocked")
        self.assertTrue(task["result"]["blocked"])


if __name__ == "__main__":
    unittest.main()
