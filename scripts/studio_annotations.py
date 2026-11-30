"""Version-bound review comments for SEO documents."""
import re
import uuid

import studio_data as sd


def storage(proot):
    return sd.file_path(proot, "knowledge/studio/annotations.json", exists=False)


def all_comments(proot):
    return sd.load(storage(proot), [])


def document(proot, path):
    file = sd.file_path(proot, path)
    if not re.match(r"knowledge/3-seo/content/(1-outlines|2-drafts)/", sd.rel(proot, file)) or file.suffix != ".md":
        raise sd.StudioError("Nhận xét theo đoạn dành cho dàn ý và bản nháp SEO")
    return file


def normalized_markdown(text):
    text = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", text, flags=re.S)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"(?m)^\s*#{1,6}\s+|^\s*>\s?|^\s*[-*+]\s+|^\s*\d+[.)]\s+", "", text)
    text = re.sub(r"(?m)^\s*\|?\s*:?-{3,}.*$", "", text)
    return re.sub(r"[\s*_`|]", "", text)


def anchor_for(file, value):
    if value is None:
        return None
    if not isinstance(value, dict):
        raise sd.StudioError("Vị trí nhận xét không hợp lệ")
    exact = sd.text_field(value, "exact", required=True, limit=4000)
    start, end = value.get("start"), value.get("end")
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= 2000000:
        raise sd.StudioError("Vị trí đoạn chọn không hợp lệ")
    if end - start != len(exact.encode("utf-16-le")) // 2:
        raise sd.StudioError("Đoạn chọn không khớp vị trí nhận xét")
    if not normalized_markdown(exact) or normalized_markdown(exact) not in normalized_markdown(file.read_text(encoding="utf-8")):
        raise sd.StudioError("Không tìm thấy đoạn chọn trong phiên bản này. Chọn lại đoạn cần nhận xét.")
    return {"exact": exact, "start": start, "end": end,
            "prefix": sd.text_field(value, "prefix", limit=120), "suffix": sd.text_field(value, "suffix", limit=120)}


def for_document(proot, path):
    file = sd.file_path(proot, path)
    current = sd.sha(file)
    return [dict(row, anchor_status="current" if row["hash"] == current else "previous_version")
            for row in all_comments(proot) if row["path"] == path and row["state"] != "discarded"]


def add(proot, data):
    file = document(proot, data.get("path", ""))
    if not sd.editable(proot, file):
        raise sd.StudioError("Bản này chỉ xem")
    if sd.sha(file) != data.get("expected_hash"):
        raise sd.StudioError("Nội dung đã đổi. Mở bản mới trước khi ghi nhận xét.")
    row = {"id": "ANN-" + uuid.uuid4().hex[:12], "path": sd.rel(proot, file), "hash": sd.sha(file),
           "anchor": anchor_for(file, data.get("anchor")), "note": sd.text_field(data, "note", required=True, limit=2000),
           "reviewer": sd.text_field(data, "reviewer", limit=100) or "Người dùng Studio", "state": "open", "created": sd.now()}
    rows = all_comments(proot)
    rows.append(row)
    sd.save(storage(proot), rows)
    return row


def update(proot, data):
    file = document(proot, data.get("path", ""))
    if sd.sha(file) != data.get("expected_hash"):
        raise sd.StudioError("Nội dung đã đổi. Mở lại trước khi cập nhật nhận xét.")
    rows = all_comments(proot)
    row = next((r for r in rows if r["id"] == data.get("id") and r["path"] == sd.rel(proot, file)), None)
    if not row:
        raise sd.StudioError("Không tìm thấy nhận xét của tài liệu này")
    if row["state"] == "queued":
        raise sd.StudioError("Agent đang xử lý nhận xét này")
    action = data.get("operation")
    if action == "reanchor":
        anchor = anchor_for(file, data.get("anchor"))
        if anchor is None:
            raise sd.StudioError("Chọn đoạn mới trước khi gắn lại")
        row.setdefault("history", []).append({"hash": row["hash"], "anchor": row.get("anchor")})
        row.update(hash=sd.sha(file), anchor=anchor, state="open")
    elif action in ("resolve", "discard"):
        row.update(state="resolved" if action == "resolve" else "discarded", reviewed_hash=sd.sha(file))
    else:
        raise sd.StudioError("Thao tác nhận xét không hợp lệ")
    row["updated"] = sd.now()
    sd.save(storage(proot), rows)
    return row


def pending(proot, path, ids, expected_hash):
    file = document(proot, path)
    if not sd.editable(proot, file) or sd.sha(file) != expected_hash:
        raise sd.StudioError("Bản đang xem đã đổi hoặc chỉ xem. Mở lại trước khi gửi sửa.")
    if not isinstance(ids, list) or not 1 <= len(ids) <= 50 or any(not isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
        raise sd.StudioError("Chọn từ 1 đến 50 nhận xét để gửi sửa")
    rows = [r for r in all_comments(proot) if r["id"] in ids and r["path"] == path]
    if len(rows) != len(ids) or any(r["state"] != "open" or r["hash"] != expected_hash for r in rows):
        raise sd.StudioError("Có nhận xét đã gửi hoặc thuộc bản cũ. Gắn lại đoạn hoặc đánh dấu đã xử lý trước khi tiếp tục.")
    return rows


def set_state(proot, ids, state, **extra):
    rows = all_comments(proot)
    for row in rows:
        if row["id"] in ids:
            row.update(state=state, updated=sd.now(), **extra)
    sd.save(storage(proot), rows)


def release_cancelled(proot, ids):
    rows = all_comments(proot)
    queued = [r for r in rows if r["id"] in ids and r["state"] == "queued"]
    for rid in {r.get("request_id") for r in queued if r.get("request_id")}:
        try:
            file, req = sd.request_by_id(proot, rid)
            if req["status"] in ("Agent đang làm", "Chờ agent"):
                req.update(status="Đã dừng lượt sửa", updated=sd.now()); sd.save(file, req)
        except (ValueError, OSError):
            pass
    for row in queued:
        row.update(state="open", updated=sd.now())
    sd.save(storage(proot), rows)


def import_offline(proot, payload):
    """Merge comments made in the read-only HTML export. Keeps their original hash: if the file changed since
    the export, they show as previous-version comments and must be re-anchored, never silently moved."""
    if not isinstance(payload, dict) or payload.get("format") != "studio-offline-comments":
        raise sd.StudioError("File không phải nhận xét xuất từ bản HTML Studio")
    if payload.get("project") != proot.name:
        raise sd.StudioError(f"File nhận xét thuộc project '{payload.get('project')}', không phải '{proot.name}'")
    incoming = payload.get("comments")
    if not isinstance(incoming, list) or len(incoming) > 500:
        raise sd.StudioError("Danh sách nhận xét không hợp lệ")
    added, skipped, previous = [], [], 0
    with sd.data_lock(proot):
        rows = all_comments(proot)
        known = {r["id"] for r in rows}
        for item in incoming:
            try:
                if not isinstance(item, dict):
                    raise sd.StudioError("Dòng không hợp lệ")
                rid = str(item.get("id", ""))
                if not re.fullmatch(r"OFF-[a-z0-9]{6,32}", rid):
                    raise sd.StudioError("Mã nhận xét không hợp lệ")
                if rid in known:
                    skipped.append((rid, "đã nhập trước đó")); continue
                file = document(proot, str(item.get("path", "")))
                digest = str(item.get("hash", ""))
                if not re.fullmatch(r"[0-9a-f]{64}", digest):
                    raise sd.StudioError("Thiếu hash phiên bản")
                anchor = item.get("anchor")
                if digest == sd.sha(file):
                    anchor = anchor_for(file, anchor)
                elif anchor is not None:
                    previous += 1
                    if not isinstance(anchor, dict):
                        raise sd.StudioError("Vị trí nhận xét không hợp lệ")
                    anchor = {"exact": sd.text_field(anchor, "exact", required=True, limit=4000),
                              "start": int(anchor.get("start", 0)), "end": int(anchor.get("end", 0)),
                              "prefix": sd.text_field(anchor, "prefix", limit=120), "suffix": sd.text_field(anchor, "suffix", limit=120)}
                row = {"id": rid, "path": sd.rel(proot, file), "hash": digest, "anchor": anchor,
                       "note": sd.text_field(item, "note", required=True, limit=2000),
                       "reviewer": sd.text_field(item, "reviewer", limit=100) or "Người duyệt (bản HTML)",
                       "state": "open", "created": sd.text_field(item, "created", limit=40) or sd.now(),
                       "source": "html-export", "imported": sd.now()}
                rows.append(row); known.add(rid); added.append(row)
            except (sd.StudioError, ValueError, TypeError) as e:
                skipped.append((str(item.get("id", "?")) if isinstance(item, dict) else "?", str(e)))
        if added:
            sd.save(storage(proot), rows)
    return {"added": len(added), "previous_version": previous, "skipped": skipped,
            "paths": sorted({r["path"] for r in added})}


if __name__ == "__main__":
    import argparse
    import json
    import sys
    ap = argparse.ArgumentParser(description="Review comments for SEO outlines/drafts")
    sub = ap.add_subparsers(dest="cmd", required=True)
    imp = sub.add_parser("import", help="merge a comments JSON downloaded from the HTML export")
    imp.add_argument("file")
    imp.add_argument("--project", help="project slug (default: active project)")
    a = ap.parse_args()
    try:
        slug = a.project
        if not slug:
            from _common import PROJECT as slug
        proot = sd.project(slug or "")
        result = import_offline(proot, json.loads(open(a.file, encoding="utf-8").read()))
    except (sd.StudioError, OSError, ValueError) as e:
        print(f"Lỗi: {e}", file=sys.stderr); sys.exit(1)
    print(f"Đã nhập {result['added']} nhận xét vào project {proot.name}.")
    if result["previous_version"]:
        print(f"  {result['previous_version']} nhận xét thuộc bản trước (file đã đổi sau lúc xuất HTML) → mở Studio, bôi đen đoạn mới và 'Gắn vào đoạn đang chọn'.")
    for p in result["paths"]:
        print(f"  · {p}")
    for rid, why in result["skipped"]:
        print(f"  Bỏ qua {rid}: {why}")
