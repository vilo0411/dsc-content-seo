"""Studio editing, reversible deletes, report actions and portable HTML boundaries."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import studio_data as sd
import studio_workflow as wf
import studio_strategy as strategy
import studio_worker as worker
import studio_export
import studio_reports


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/"projects/alpha"
        sd.save(self.p/"project.json",{"slug":"alpha","host":"https://alpha.example","content_path":"/guides/","gsc_property":"sc-domain:alpha.example"})
        self.copy=self.p/"knowledge/4-channels/social/copy.md"
        self.copy.parent.mkdir(parents=True);self.copy.write_text("# Original")

    def test_delete_restore_does_not_overwrite_new_work(self):
        entry=wf.remove(self.p,{"kind":"document","path":sd.rel(self.p,self.copy),"expected_hash":sd.sha(self.copy),"note":"Bỏ bản cũ"})
        self.assertFalse(self.copy.exists())
        self.copy.write_text("New file")
        with self.assertRaises(sd.StudioError):wf.restore(self.p,{"id":entry["id"]})
        self.assertEqual(self.copy.read_text(),"New file")
        self.copy.unlink();wf.restore(self.p,{"id":entry["id"]})
        self.assertEqual(self.copy.read_text(),"# Original")

    def test_delete_final_rejected(self):
        file=self.p/"knowledge/3-seo/content/3-finalized/Final-bai.md"
        file.parent.mkdir(parents=True);file.write_text("Final")
        with self.assertRaises(sd.StudioError):wf.remove(self.p,{"kind":"document","path":sd.rel(self.p,file),"expected_hash":sd.sha(file),"note":"Delete"})
        self.assertTrue(file.exists())

    def test_request_edit_requires_current_version_and_can_restore(self):
        row=sd.create_request(self.p,{"kind":"social","title":"Bài social","brief":"Brief gốc"})
        update={"id":row["id"],"expected_hash":wf.token(row),"title":"Tên mới","brief":"Brief mới","status":"Chờ duyệt"}
        edited=wf.update_request(self.p,update)
        with self.assertRaises(sd.StudioError):wf.update_request(self.p,update)
        entry=wf.remove(self.p,{"kind":"request","id":row["id"],"expected_hash":edited["etag"],"note":"Dọn"})
        self.assertEqual(sd.requests(self.p),[])
        wf.restore(self.p,{"id":entry["id"]})
        self.assertEqual(sd.requests(self.p)[0]["title"],"Tên mới")

    def test_channel_dependencies_and_schedule_restore(self):
        ch=sd.save_channel(self.p,{"name":"Channel","goal":"Education","platforms":[{"platform":"facebook"}]})
        pub=sd.schedule(self.p,{"title":"Bài","channel_id":ch["id"],"platform":"facebook","scheduled_at":"2026-12-01T09:00:00+07:00"})
        with self.assertRaises(sd.StudioError):wf.remove(self.p,{"kind":"channel","id":ch["id"],"expected_hash":wf.token(ch),"note":"Dọn"})
        entry=wf.remove(self.p,{"kind":"publication","id":pub["id"],"expected_hash":wf.token(pub),"note":"Dọn"})
        self.assertEqual(sd.publications(self.p),[])
        wf.restore(self.p,{"id":entry["id"]})
        self.assertEqual(sd.publications(self.p)[0]["id"],pub["id"])

    def test_review_is_bound_to_exact_document(self):
        data={"path":sd.rel(self.p,self.copy),"expected_hash":sd.sha(self.copy),"note":"Rút gọn CTA","reviewer":"Editor"}
        wf.request_changes(self.p,data)
        self.assertEqual(wf.reviews(self.p)[0]["state"],"changes_requested")
        self.copy.write_text("Changed")
        with self.assertRaises(sd.StudioError):wf.request_changes(self.p,data)

    def test_restore_cannot_cross_project(self):
        other=Path(self.tmp.name)/"projects/beta";sd.save(other/"project.json",{})
        entry=wf.remove(self.p,{"kind":"document","path":sd.rel(self.p,self.copy),"expected_hash":sd.sha(self.copy),"note":"Dọn"})
        with self.assertRaises(sd.StudioError):wf.restore(other,{"id":entry["id"]})

    def test_report_rules_ignore_external_urls_and_short_decay(self):
        payload={"meta":{"property_url":"sc-domain:alpha.example"},"rows":[{"page":"https://beta.example/guides/bai","days_tracked":90,"pct_change":-60,"total_clicks":100},{"page":"https://alpha.example/guides/bai","days_tracked":3,"pct_change":-100,"total_clicks":100}]}
        sd.save(self.p/"knowledge/raw/gsc/studio-reports/decay.json",{"property_url":"sc-domain:alpha.example","payload":payload})
        source={"gsc":{"rows":[],"state":"cached","start_date":"2026-01-01","end_date":"2026-01-30"}}
        result=strategy.build(self.p,[],source,{"nodes":[]})
        self.assertEqual(result["items"],[])

    def test_plan_preserves_evidence_and_uses_relative_priority(self):
        source={"gsc":{"rows":[{"page":"https://alpha.example/guides/bai","clicks":20,"prev_clicks":100,"impressions":2000,"ctr":1,"position":10}],"state":"cached","start_date":"2026-01-01","end_date":"2026-01-30"}}
        result=strategy.build(self.p,[],source,{"nodes":[]});item=result["items"][0]
        self.assertTrue(item["evidence"])
        saved=strategy.update_plan(self.p,{"id":item["id"],"expected_hash":item["etag"],"state":"Planned","priority":"P1","notes":"Làm tuần tới","title":"Tên riêng"})
        updated=strategy.build(self.p,[],source,{"nodes":[]})
        row=next(x for x in updated["items"] if x["id"]==item["id"])
        self.assertEqual(row["evidence"],item["evidence"])
        self.assertEqual(row["edited_title"],"Tên riêng")
        self.assertEqual(row["state"],"Planned")

    def test_task_creation_from_same_signal_is_idempotent(self):
        item={"id":"signal1","skill":"link","title":"Bổ sung link","slug":"bai","query":"","source":"GSC","period":"A → B","evidence":["12 clicks"],"notes":""}
        data={"id":item["id"],"expected_hash":wf.token({})}
        with patch.object(worker,"snapshot",return_value={"strategy":{"items":[item]}}),patch("activity_log.emit"):
            one=worker.action(self.p,"create_plan_request",data)
            two=worker.action(self.p,"create_plan_request",data)
        self.assertEqual(one["request_id"],two["request_id"])
        self.assertEqual(len(sd.requests(self.p)),1)

    def test_approved_video_script_requires_new_version(self):
        job=self.p/"knowledge/4-channels/video/VID-example"
        file=job/"v1/script.json";sd.save(file,{"scenes":[]})
        sd.save(job/"job.json",{"project":"alpha","version":1,"script_approval":None})
        self.assertTrue(sd.editable(self.p,file))
        sd.save(job/"job.json",{"project":"alpha","version":1,"script_approval":{"hash":"a"}})
        self.assertFalse(sd.editable(self.p,file))

    def test_html_payload_escapes_script_breakout(self):
        text=studio_export.json_script({"content":"</script><script>alert(1)</script>"})
        self.assertNotIn("</script>",text)
        self.assertEqual(json.loads(text)["content"],"</script><script>alert(1)</script>")

    def test_manual_document_creation_is_scoped_and_does_not_bypass_seo(self):
        row=wf.create_document(self.p,{"domain":"social","title":"Post","content":"User content"})
        self.assertTrue(sd.file_path(self.p,row["path"]).is_file())
        with self.assertRaises(sd.StudioError):wf.create_document(self.p,{"domain":"seo","title":"Post","content":"Bypass outline"})

    def test_running_request_cannot_be_changed_or_deleted(self):
        row=sd.create_request(self.p,{"kind":"social","title":"Test","brief":"Brief"})
        f,raw=sd.request_by_id(self.p,row["id"]);raw["status"]="Agent đang làm";sd.save(f,raw)
        with self.assertRaises(sd.StudioError):wf.update_request(self.p,{"id":row["id"],"expected_hash":wf.token(raw),"title":"New","brief":"New"})
        with self.assertRaises(sd.StudioError):wf.remove(self.p,{"kind":"request","id":row["id"],"expected_hash":wf.token(raw),"note":"Delete"})

    def test_report_import_preserves_full_payload_and_rejects_other_brand(self):
        report={"meta":{"property_url":"sc-domain:alpha.example"},"findings":[{"title":"Finding"}],"narrative":{"headline":"Report"}}
        file=studio_reports.save(self.p,"findings",[{"type":"text","text":json.dumps(report)}])
        self.assertEqual(sd.load(file)["payload"],report)
        report["meta"]["property_url"]="sc-domain:beta.example"
        with self.assertRaises(sd.StudioError):studio_reports.save(self.p,"findings",report)
        self.assertEqual(sd.load(file)["payload"]["meta"]["property_url"],"sc-domain:alpha.example")

    def test_campaign_can_be_archived_and_restored_with_its_files(self):
        folder=self.p/"knowledge/6-campaigns/CMP-261129-test";folder.mkdir(parents=True)
        brief=folder/"brief.md";brief.write_text("# Campaign")
        (folder/"social.md").write_text("Draft")
        item=wf.remove(self.p,{"kind":"campaign","id":folder.name,"expected_hash":sd.sha(brief),"note":"Archive"})
        self.assertFalse(folder.exists())
        wf.restore(self.p,{"id":item["id"]})
        self.assertEqual((folder/"social.md").read_text(),"Draft")


if __name__=="__main__":unittest.main()
