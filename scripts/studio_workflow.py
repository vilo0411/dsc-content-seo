"""Reversible project CRUD and review records for Studio; never changes a live site."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import uuid

import studio_data as sd


def token(row):
    return hashlib.sha256(json.dumps({k:v for k,v in row.items() if k not in ("etag", "path", "result_path", "suggested_formats", "production", "outcome")}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def decorate(rows):
    return [dict(r, etag=token(r)) for r in rows]


def check(row, data):
    if token(row) != data.get("expected_hash"):
        raise sd.StudioError("Dữ liệu đã thay đổi. Mở lại bản mới trước khi lưu.")


def trash_items(proot):
    return sorted((sd.load(f) for f in (proot / "cache/studio/trash").glob("*/entry.json")), key=lambda x:x["deleted_at"], reverse=True)


def reviews(proot):
    return sd.load(proot / "knowledge/studio/reviews.json", [])


def create_document(proot,data):
    domain=data.get("domain")
    if domain not in ("social","email","landing","ads"):raise sd.StudioError("Bản thủ công chỉ hỗ trợ social, email, landing, ads; bài SEO cần đi theo gate outline")
    title=sd.text_field(data,"title",required=True,limit=180)
    content=sd.text_field(data,"content",required=True,limit=60000)
    ident="DOC-"+uuid.uuid4().hex[:12]
    file=sd.file_path(proot,f"knowledge/4-channels/{domain}/studio/{ident}/copy.md",exists=False)
    file.parent.mkdir(parents=True)
    file.write_text(f"---\nCreated: {sd.now()[:10]}\nUpdated: {sd.now()[:10]}\nStatus: Draft\n---\n\n# {title}\n\n{content}\n",encoding="utf-8")
    return dict(id=ident,path=sd.rel(proot,file),hash=sd.sha(file))


def update_request(proot, data):
    file, row = sd.request_by_id(proot, data.get("id", ""))
    check(row, data)
    if row["status"] == "Agent đang làm": raise sd.StudioError("Dừng agent trước khi sửa brief")
    row.update(title=sd.text_field(data, "title", required=True, limit=180), brief=sd.text_field(data, "brief", required=True, limit=12000), updated=sd.now())
    status = data.get("status", row["status"])
    if status not in ("Chờ agent", "Chờ duyệt", "Cần sửa", "Đóng", row["status"]): raise sd.StudioError("Trạng thái công việc không hợp lệ")
    row["status"] = status
    brief = file.parent / "brief.md"
    backup = proot / "cache/studio/backups" / (sd.sha(brief) + ".md")
    backup.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(brief, backup)
    cfg = sd.load(proot / "project.json", {})
    brief.write_text(f"---\nCreated: {row['created'][:10]}\nUpdated: {sd.now()[:10]}\nStatus: {status}\n---\n\n# {row['title']}\n\n{row['brief']}\n\nProject: {proot.name}\nKênh: {row.get('channel_id', '')}\nNền tảng: {', '.join(row.get('platforms', []))}\nProperty: {cfg.get('gsc_property', '')}\n", encoding="utf-8")
    channel=next((c for c in sd.channels(proot) if c["id"]==row.get("channel_id")),None)
    if channel:
        with brief.open("a",encoding="utf-8") as stream:stream.write("\n## Hồ sơ kênh khi cập nhật brief\n```json\n"+json.dumps(channel,ensure_ascii=False,indent=2)+"\n```\n")
    sd.save(file, row)
    return dict(row, etag=token(row))


def remove(proot, data):
    kind, ident = data.get("kind"), data.get("id", "")
    note = sd.text_field(data, "note", required=True, limit=1000)
    original, payload = None, None
    if kind == "document":
        file = sd.file_path(proot, data.get("path", ""))
        if not sd.editable(proot, file) or "/work-requests/" in sd.rel(proot, file):
            raise sd.StudioError("Chỉ đưa bản đang làm vào thùng rác; quản lý brief qua công việc")
        if sd.sha(file) != data.get("expected_hash"): raise sd.StudioError("File đã đổi; mở lại trước khi xóa")
        original = sd.rel(proot, file)
    elif kind == "request":
        file, payload = sd.request_by_id(proot, ident); check(payload, data)
        if payload["status"] == "Agent đang làm": raise sd.StudioError("Dừng agent trước khi xóa công việc")
        original = sd.rel(proot, file.parent)
    elif kind == "channel":
        payload = next((x for x in sd.channels(proot) if x["id"] == ident), None)
        if not payload: raise sd.StudioError("Không tìm thấy kênh")
        check(payload, data)
        if any(x["channel_id"] == ident for x in sd.publications(proot)) or any(x.get("channel_id") == ident for x in sd.requests(proot)):
            raise sd.StudioError("Kênh đang có lịch hoặc công việc. Chuyển/xóa các mục liên quan trước.")
        original = f"knowledge/4-channels/channels/{ident}"
    elif kind == "publication":
        items = sd.publications(proot); payload = next((x for x in items if x["id"] == ident), None)
        if not payload: raise sd.StudioError("Không tìm thấy lịch đăng")
        check(payload, data)
    elif kind == "campaign":
        if not re.fullmatch(r"CMP-[a-z0-9-]{1,100}",ident):raise sd.StudioError("Mã campaign không hợp lệ")
        brief=sd.file_path(proot,f"knowledge/6-campaigns/{ident}/brief.md")
        if sd.sha(brief)!=data.get("expected_hash"):raise sd.StudioError("Brief campaign đã đổi; mở lại trước khi xóa")
        if any(r.get("campaign_id")==ident and r["status"]!="Đóng" for r in sd.requests(proot)):raise sd.StudioError("Đóng các công việc của chiến dịch trước khi lưu trữ")
        if any(p.get("target_path","").startswith(f"knowledge/6-campaigns/{ident}/") and p["status"]!="Posted" for p in sd.publications(proot)):raise sd.StudioError("Xử lý lịch chưa đăng của chiến dịch trước khi lưu trữ")
        original=f"knowledge/6-campaigns/{ident}"
    elif kind == "topic":
        if not re.fullmatch(r"[a-z0-9-]{1,180}", ident): raise sd.StudioError("Slug không hợp lệ")
        previous=next((x for x in trash_items(proot) if x["kind"]==kind and x["entity_id"]==ident and x["status"]=="deleted"),None)
        if previous:return previous
        payload = {"id": ident}
    else: raise sd.StudioError("Loại dữ liệu không hỗ trợ xóa")
    tid = "TRASH-" + uuid.uuid4().hex[:16]
    folder = proot / "cache/studio/trash" / tid
    folder.mkdir(parents=True)
    row = dict(id=tid, project=proot.name, kind=kind, entity_id=ident, original=original, payload=payload, note=note, deleted_at=sd.now(), status="deleted")
    if original:
        target = (proot / original).resolve()
        if not target.is_relative_to(proot.resolve() / "knowledge"): raise sd.StudioError("Ngoài phạm vi project")
        shutil.move(str(target), folder / "content")
    if kind == "publication":
        sd.save(sd.file_path(proot, "knowledge/4-channels/publishing.json"), {"version": 1, "items": [x for x in items if x["id"] != ident]})
    sd.save(folder / "entry.json", row)
    return row


def restore(proot, data):
    tid = data.get("id", "")
    if not re.fullmatch(r"TRASH-[a-f0-9]{16}", tid): raise sd.StudioError("Mã thùng rác không hợp lệ")
    file = proot / "cache/studio/trash" / tid / "entry.json"
    row = sd.load(file)
    if not row or row.get("project") != proot.name or row["status"] != "deleted": raise sd.StudioError("Mục không còn trong thùng rác của project")
    if row["original"]:
        target = sd.file_path(proot, row["original"], exists=False)
        if target.exists(): raise sd.StudioError("Đường dẫn đã có dữ liệu mới; không khôi phục đè")
        target.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(file.parent / "content"), target)
    elif row["kind"] == "publication":
        items = sd.publications(proot)
        if any(x["id"] == row["entity_id"] for x in items): raise sd.StudioError("Lịch đã tồn tại")
        if not any(x["id"] == row["payload"]["channel_id"] for x in sd.channels(proot)): raise sd.StudioError("Khôi phục kênh trước khi khôi phục lịch")
        items.append(row["payload"]); sd.save(sd.file_path(proot, "knowledge/4-channels/publishing.json", exists=False), {"version": 1, "items": items})
    row.update(status="restored", restored_at=sd.now()); sd.save(file, row)
    return row


def request_changes(proot, data):
    file = sd.file_path(proot, data.get("path", ""))
    if sd.sha(file) != data.get("expected_hash"): raise sd.StudioError("Bản đang xem đã đổi; mở lại trước khi phản hồi")
    if not sd.editable(proot, file): raise sd.StudioError("Chọn bản đang làm để yêu cầu sửa")
    note = sd.text_field(data, "note", required=True, limit=2000)
    reviewer = sd.text_field(data, "reviewer", required=True, limit=100)
    row = dict(id="REV-"+uuid.uuid4().hex[:12], path=sd.rel(proot, file), hash=sd.sha(file), state="changes_requested", note=note, reviewer=reviewer, created=sd.now())
    items = reviews(proot); items.append(row)
    sd.save(sd.file_path(proot, "knowledge/studio/reviews.json", exists=False), items)
    return row
