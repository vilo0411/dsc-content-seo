"""Evidence-based next actions and topical coverage. Scores express local priority, not Google authority."""
from __future__ import annotations

from collections import defaultdict
import hashlib
from urllib.parse import urlsplit, unquote

import studio_data as sd
import studio_insights as si
import studio_workflow as wf


REPORTS = ("decay", "opportunities", "cannibalization", "clusters", "findings")


def reports(proot):
    cfg = sd.load(proot / "project.json", {})
    out = []
    for kind in REPORTS:
        wrapper = sd.load(proot / f"knowledge/raw/gsc/studio-reports/{kind}.json", {})
        if wrapper.get("property_url") != cfg.get("gsc_property") or not wrapper.get("property_url"): continue
        payload = wrapper.get("payload", {})
        meta = payload.get("meta", {})
        if meta.get("property_url") not in (None, cfg.get("gsc_property")): continue
        fetched_age=si.age(wrapper.get("fetched_at"))
        period_age=si.age(meta.get("end_date"))
        out.append(dict(kind=kind, fetched_at=wrapper.get("fetched_at"), meta=meta, payload=payload,
                        stale=fetched_age is None or fetched_age>7 or period_age is not None and period_age>7))
    return out


def plan_state(proot):
    return sd.load(proot / "knowledge/studio/plan.json", {"items": {}})["items"]


def slug_for(url, cfg):
    parsed = urlsplit(url or "")
    own = urlsplit(cfg.get("host", "")).hostname
    prefix = "/" + cfg.get("content_path", "/").strip("/") + "/"
    if prefix == "//": prefix = "/"
    if parsed.hostname != own or not parsed.path.startswith(prefix): return None
    slug = unquote(parsed.path[len(prefix):].strip("/"))
    return slug if slug and "/" not in slug else None


def build(proot, registry_rows, source, link_data):
    cfg = sd.load(proot / "project.json", {})
    reg = {r["slug"]:r for r in registry_rows}
    state = plan_state(proot)
    report_data = reports(proot)
    candidates = {}
    gsc = source["gsc"]
    period = f"{gsc.get('start_date') or '?'} → {gsc.get('end_date') or '?'}"
    def add(action, slug, title, evidence, score, origin="GSC pages", metrics=None, query="", window=None):
        key = hashlib.sha256(f"{proot.name}:{cfg.get('gsc_property')}:{action}:{slug or query}".encode()).hexdigest()[:18]
        if key in candidates:
            candidates[key]["evidence"].append(evidence); candidates[key]["score"] = max(score, candidates[key]["score"]); return
        row = reg.get(slug, {})
        saved = state.get(key, {})
        candidates[key] = dict(id=key, action=action, slug=slug, query=query, title=title, evidence=[evidence], score=round(score),
                               priority=saved.get("priority", "P1" if score >= 75 else "P2" if score >= 45 else "P3"),
                               source=origin, period=window or period, metrics=metrics or {},
                               skill="link" if action=="link" else "keyword-plan" if action in ("research","cluster") else "analytics-report" if action=="analytics" else "optimize",
                               cluster=row.get("subgroup_name") or row.get("cluster_name", ""),
                               active_status=row.get("status", ""), state=saved.get("state", "Inbox"),
                               notes=saved.get("notes", ""), due_date=saved.get("due_date", ""), request_id=saved.get("request_id", ""),
                               edited_title=saved.get("title", ""), etag=wf.token(saved),
                               stale=source["gsc"]["state"]=="stale")
    for r in gsc["rows"]:
        slug = slug_for(r.get("page"), cfg)
        if not slug: continue
        clicks, prev = float(r.get("clicks") or 0), r.get("prev_clicks")
        imp, ctr, pos = float(r.get("impressions") or 0), float(r.get("ctr") or 0), float(r.get("position") or 0)
        title = reg.get(slug, {}).get("title") or slug
        if prev is not None and float(prev) >= 20 and float(prev)-clicks >= 10 and clicks/float(prev) <= .8:
            loss = float(prev)-clicks
            add("optimize", slug, "Phục hồi traffic: " + title, f"Clicks giảm từ {prev} còn {r.get('clicks')}; mất {loss:g} clicks so với kỳ trước.", min(95, 60+loss/4), metrics=r)
        if imp >= 1000 and ctr < 3 and 1 <= pos <= 15:
            add("ctr", slug, "Cải thiện CTR: " + title, f"{imp:g} impressions, CTR {ctr:g}%, vị trí {pos:g}. Kiểm intent và title/meta trước khi sửa.", min(85, 45+imp/1000), metrics=r)
        if imp >= 500 and 8 <= pos <= 20:
            add("optimize", slug, "Đẩy trang gần top: " + title, f"Vị trí {pos:g}, {imp:g} impressions: kiểm độ phủ nội dung, intent và liên kết.", 55, metrics=r)
    for n in link_data["nodes"]:
        if n["clicks"] is not None and n["clicks"] > 0 and (n["missing"] or n["inbound"] == 0):
            reason = "Thiếu " + ", ".join(x["role"] for x in n["missing"]) if n["missing"] else "Không có link ngữ cảnh vào trong snapshot"
            add("link", n["slug"], "Củng cố liên kết: " + n["title"], f"{reason}; trang có {n['clicks']} clicks GSC. Kiểm snapshot trước khi tạo plan.", min(85, 50+n["clicks"]/5), origin="Snapshot + GSC", metrics={"clicks":n["clicks"],"inbound":n["inbound"],"missing":n["missing"]})
    for report in report_data:
        if report["stale"]:continue
        window = f"{report['meta'].get('start_date','?')} → {report['meta'].get('end_date','?')}"
        if report["kind"]=="clusters":
            for group in report["payload"].get("clusters",[]):
                if group.get("delta",0)<=-20 and group.get("clicks",0)>=50:
                    add("cluster",None,"Rà soát cụm đang giảm: "+group["name"],f"Cụm MCP toàn property có {group['clicks']} clicks, thay đổi {group['delta']}%. Đối chiếu taxonomy và URL trước khi lập nội dung mới.",70,"MCP topic clusters",group,group["name"],window)
        if report["kind"]=="findings":
            for finding in report["payload"].get("findings",[]):
                if finding.get("category")=="conversion":
                    add("analytics",None,"Kiểm tra chuyển đổi: "+finding.get("title",""),finding.get("detail","")+" Số thiếu chuyển đổi là ước tính của báo cáo; xác minh event, tracking và intent trước khi đề xuất CTA.",65,"MCP SEO findings",finding,finding.get("title",""),"Báo cáo toàn property · "+str(report["meta"].get("days",30))+" ngày")
                if finding.get("category")=="pruning":
                    for evidence in finding.get("evidence",[])[:8]:
                        slug=slug_for(evidence.get("label"),cfg)
                        if slug:add("review",slug,"Rà soát nội dung ít hiệu quả: "+(reg.get(slug,{}).get("title") or slug),f"SEO findings đánh dấu cần rà soát: {evidence}. Kiểm chất lượng, vai trò chủ đề và lịch sử traffic; không tự noindex, gộp hoặc xóa.",50,"MCP SEO findings",evidence,window="Báo cáo toàn property · "+str(report["meta"].get("days",30))+" ngày")
        for r in report["payload"].get("rows", []):
            if report["kind"] == "decay":
                slug = slug_for(r.get("page"), cfg)
                if slug and r.get("days_tracked", 0) >= 28 and r.get("pct_change", 0) <= -20 and r.get("total_clicks", 0) >= 20:
                    add("optimize", slug, "Kiểm tra suy giảm dài hạn: "+(reg.get(slug,{}).get("title") or slug), f"Decay {r.get('pct_change')}% trên {r['days_tracked']} ngày có theo dõi.", 80, "MCP content decay", r, window=window)
            if report["kind"] == "cannibalization":
                slug = slug_for(r.get("primary_page"), cfg)
                if slug and r.get("severity", "").lower() in ("high", "medium"):
                    add("cannibalization", slug, "Kiểm tra trùng intent: "+r.get("query", slug), f"{r.get('num_pages')} URL cùng có hiển thị; severity {r.get('severity')}. Đây là tín hiệu cần kiểm tra, không tự gộp/redirect.", 78 if r.get("severity","").lower()=="high" else 55, "MCP cannibalization", r, r.get("query", ""), window)
            if report["kind"] == "opportunities" and r.get("impressions",0) >= 300:
                query = r.get("query", "").strip()
                hits = [row for row in registry_rows if query.casefold() in (row.get("key_chinh", "").casefold(), row.get("title", "").casefold())]
                if hits:
                    row = hits[0]; add("ctr", row["slug"], "Xử lý query ít clicks: "+query, f"Query có {r.get('impressions')} impressions, CTR {r.get('ctr')}%. Xác minh query → URL trước khi sửa.", 60, "MCP opportunities", r, query, window)
    items = sorted(candidates.values(), key=lambda x:(x["priority"], -x["score"], x["id"]))
    return dict(items=items, reports=[{k:r[k] for k in ("kind","fetched_at","meta")} for r in report_data],
                limitations=["Điểm ưu tiên là quy tắc nội bộ, không phải dự báo traffic hay điểm authority của Google.",
                             "Dữ liệu chi tiết có giới hạn; thiếu số liệu không được hiểu là 0.",
                             "Việc tối ưu cần kiểm intent/SERP và QA; không tự publish hay gộp URL."])


def topical(proot, registry_rows, link_data):
    taxonomy = sd.load(proot / "knowledge/3-seo/strategy/taxonomy.json", {})
    by_slug = {n["slug"]:n for n in link_data["nodes"]}
    groups = []
    cluster_report=next((r for r in reports(proot) if r["kind"]=="clusters" and not r["stale"]),None)
    metrics={}
    if cluster_report:
        for r in [*cluster_report["payload"].get("clusters",[]),*cluster_report["payload"].get("topical_groups",[])]:metrics[r["name"].strip().casefold()]=r
    for ci,c in enumerate(taxonomy.get("clusters", [])):
        for gi,g in enumerate(c.get("groups", [])):
            expected = list(dict.fromkeys(x for x in [g.get("hub"), *g.get("spokes", [])] if x))
            live = [by_slug[s] for s in expected if s in by_slug]
            performance=metrics.get(g.get("name","").strip().casefold()) or metrics.get(c.get("name","").strip().casefold())
            groups.append(dict(id=f"{ci}-{gi}", name=g.get("name", ""), cluster=c.get("name", ""), pillar=c.get("pillar"), hub=g.get("hub"),gsc=performance,
                               expected=expected, live=[n["slug"] for n in live], absent=[s for s in expected if s not in by_slug],
                               linked=sum(not n["missing"] for n in live) if link_data["stats"]["contextual"] is not None else None,
                               traffic_measured=sum(n["clicks"] is not None for n in live),
                               missing_parent=sum(bool(n["missing"]) for n in live), orphan=sum(n["inbound"]==0 for n in live)))
    return dict(groups=groups, note="Độ phủ và liên kết được đo từ taxonomy + snapshot; không phải điểm topical authority của Google. Không cộng clicks các trang để thay thế tổng MCP.")


def update_plan(proot, data):
    ident = sd.text_field(data, "id", required=True, limit=32)
    store = sd.load(proot / "knowledge/studio/plan.json", {"items": {}})
    old = store["items"].get(ident, {})
    wf.check(old, data)
    state = data.get("state", "Inbox")
    if state not in ("Inbox", "Planned", "Doing", "Done", "Dismissed"): raise sd.StudioError("Trạng thái kế hoạch không hợp lệ")
    priority = data.get("priority", "P2")
    if priority not in ("P1", "P2", "P3"): raise sd.StudioError("Ưu tiên không hợp lệ")
    old.update(state=state, priority=priority, title=sd.text_field(data,"title",limit=200), notes=sd.text_field(data,"notes",limit=2000), due_date=sd.text_field(data,"due_date",limit=20), updated=sd.now())
    store["items"][ident] = old; sd.save(sd.file_path(proot,"knowledge/studio/plan.json",exists=False),store)
    return dict(old, etag=wf.token(old))
