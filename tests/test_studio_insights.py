"""Studio insights must join only the selected project's snapshot, architecture and GSC."""
import csv
from datetime import datetime
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_data as sd
import studio_insights as si


class InsightsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.p = self.root / "projects/alpha"
        sd.save(self.p / "project.json", {"host": "https://alpha.example", "gsc_property": "sc-domain:alpha.example", "content_path": "/guides/"})
        self.live = self.p / "knowledge/raw/live"
        self.write_csv("pages.csv", ["slug", "title"], [{"slug": "hub", "title": "Hub"}, {"slug": "spoke", "title": "Spoke"}])
        self.write_csv("links.csv", ["from", "to", "anchor", "kind", "section"], [])
        sd.save(self.live / "_meta.json", {"last_run": sd.now(), "mode": "partial"})
        self.cache = self.p / "knowledge/raw/gsc/dashboard/pages.json"
        self.payload = {"_cached_at": sd.now(), "meta": {"property_url": "sc-domain:alpha.example", "start_date": "2026-01-01", "end_date": sd.now()[:10], "totals": {"clicks": 999}, "total_rows": 10, "truncated": True}, "rows": [{"page": "https://alpha.example/guides/spoke", "clicks": 12}]}
        sd.save(self.cache, self.payload)
        sd.save(self.p / "knowledge/3-seo/strategy/taxonomy.json", {"clusters": [{"pillar": "hub", "pillar_hubs_only": True, "groups": [{"hub": "hub", "name": "Guides", "spokes": ["spoke"]}]}]})
        self.registry = [{"slug": "hub", "role": "pillar", "title": "Hub"}, {"slug": "spoke", "role": "spoke", "hub": "hub", "title": "Spoke"}]

    def write_csv(self, name, fields, rows):
        self.live.mkdir(parents=True, exist_ok=True)
        with (self.live / name).open("w", encoding="utf-8-sig", newline="") as stream:
            w = csv.DictWriter(stream, fieldnames=fields); w.writeheader(); w.writerows(rows)

    def test_totals_come_from_mcp_and_unmatched_metrics_remain_unknown(self):
        sources = si.sources(self.p)
        self.assertEqual(sources["gsc"]["totals"]["clicks"], 999)
        self.assertTrue(sources["gsc"]["truncated"])
        rows = {n["slug"]: n for n in si.links(self.p, self.registry, sources)["nodes"]}
        self.assertEqual(rows["spoke"]["clicks"], 12)
        self.assertIsNone(rows["hub"]["clicks"])
        self.assertEqual(rows["spoke"]["missing"], [{"role": "hub", "slug": "hub"}])

    def test_different_property_cache_is_never_joined_or_displayed(self):
        self.payload["meta"]["property_url"] = "sc-domain:beta.example"
        sd.save(self.cache, self.payload)
        sources = si.sources(self.p)
        self.assertEqual(sources["gsc"]["state"], "mismatch")
        self.assertEqual(sources["gsc"]["rows"], [])
        self.assertEqual(sources["gsc"]["totals"], {})
        self.assertEqual(si.links(self.p, self.registry, sources)["stats"]["gsc_matched"], 0)

    def test_external_same_slug_and_related_links_do_not_satisfy_hub(self):
        base = {"from": "spoke", "anchor": "hub", "section": "Intro"}
        self.write_csv("links.csv", ["from", "to", "anchor", "kind", "section"], [
            {**base, "to": "https://beta.example/guides/hub", "kind": "contextual"},
            {**base, "to": "https://alpha.example/guides/hub", "kind": "xem-them"}])
        result = si.links(self.p, self.registry)
        self.assertEqual(result["stats"]["contextual"], 0)
        self.assertEqual(result["stats"]["missing_parent"], 1)
        self.assertEqual(len(result["edges"]), 1)

    def test_contextual_parent_link_resolves_warning(self):
        self.write_csv("links.csv", ["from", "to", "anchor", "kind", "section"], [{"from": "spoke", "to": "https://alpha.example/guides/hub?ref=nav#intro", "anchor": "Hub", "kind": "contextual", "section": "Intro"}])
        result = si.links(self.p, self.registry)
        self.assertEqual(result["stats"]["missing_parent"], 0)
        self.assertEqual(result["stats"]["contextual"], 1)

    def test_missing_link_file_is_not_reported_as_zero_links(self):
        (self.live / "links.csv").unlink()
        result = si.links(self.p, self.registry)
        self.assertIsNone(result["stats"]["orphan"])
        self.assertTrue(all(n["inbound"] is None for n in result["nodes"]))
        self.assertEqual(result["stats"]["missing_parent"], None)

    def test_empty_other_project_does_not_borrow_alpha(self):
        other = self.root / "projects/beta"
        sd.save(other / "project.json", {"host": "https://beta.example"})
        sources = si.sources(other)
        self.assertEqual(sources["gsc"]["state"], "unconfigured")
        self.assertFalse(sources["crawl"]["exists"])
        self.assertEqual(si.links(other, [])["nodes"], [])

    def test_data_period_old_even_with_recent_download_is_stale(self):
        self.payload["meta"]["end_date"] = "2000-01-01"
        sd.save(self.cache, self.payload)
        self.assertEqual(si.sources(self.p)["gsc"]["state"], "stale")

    def test_cache_import_rejects_wrong_property_before_writing(self):
        import dashboard_cache
        wrong = {**self.payload, "meta": {"property_url": "sc-domain:beta.example"}}
        with patch.object(dashboard_cache, "CFG", {"gsc_property": "sc-domain:alpha.example"}), patch.object(dashboard_cache, "load_payload", return_value=wrong), patch.object(dashboard_cache, "cache_path") as path:
            with self.assertRaises(SystemExit): dashboard_cache.cmd_save(SimpleNamespace(kind="pages", slug=None, file="unused"))
            path.assert_not_called()


if __name__ == "__main__": unittest.main()
