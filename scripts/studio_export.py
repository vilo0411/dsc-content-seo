"""Build one portable HTML reader. No server, credentials, API or production tools required."""
from __future__ import annotations

import base64
import copy
import io
import json
from pathlib import Path
import re
import zipfile

import studio_data as sd


def json_script(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


REVIEW_IMAGE_EDGE = 1200          # px, long edge for images awaiting approval
REVIEW_IMAGE_BUDGET = 40_000_000  # bytes of review-resolution images per export


def review_keys(data):
    """Slugs and folders of work waiting for a decision: SEO outlines/drafts, channel drafts, video jobs."""
    keys = {r["id"] for r in data.get("seo", []) if r.get("stage") in ("outline", "draft")}
    for a in data.get("approvals", []):
        if a.get("slug"): keys.add(a["slug"])
        if a.get("path"): keys.add(str(Path(a["path"]).parent))
    for v in data.get("video_jobs", []):
        if not (v.get("workflow") or {}).get("video_approved") and v.get("path"): keys.add(v["path"])
    return {k for k in keys if k and len(k) > 3}


def needs_review(path, keys):
    return any(k in path for k in keys)


def build(proot, snapshot):
    root = Path(__file__).resolve().parents[1]
    static = root / "studio"
    out = sd.file_path(proot, "knowledge/0-dashboard/studio-html/index.html", exists=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = copy.deepcopy(snapshot)
    docs, assets, warnings = {}, {}, []
    paths = set()
    for row in data["seo"]:
        paths.update(d["path"] for d in row["docs"])
    for row in [*data["posts"], *data["reports"], *data["brand_files"], *data["requests"]]:
        if row.get("path"): paths.add(row["path"])
        if row.get("result_path"): paths.add(row["result_path"])
    for row in data["campaigns"]: paths.add(f"knowledge/6-campaigns/{row['id']}/brief.md")
    for row in data["video_jobs"]:
        for name in ("script.json","storyboard.md","brief.md"):paths.add(row["path"]+"/"+name)
    for path in paths:
        try:
            file = sd.file_path(proot, path)
            if file.suffix not in (".md", ".json", ".txt") or file.stat().st_size > 1000000: continue
            import studio_annotations
            import studio_quality
            channel = "landing" if "/landing/" in path else "meta-ad" if "/ads/" in path else "facebook"
            content = file.read_text(encoding="utf-8-sig")
            docs[path] = dict(path=path, content=content, frontmatter=sd.frontmatter(content) if file.suffix == ".md" else None,
                              hash=sd.sha(file), editable=False,
                              annotations=studio_annotations.for_document(proot, path), quality=studio_quality.read(proot, path, channel))
        except (sd.StudioError, OSError): continue
    fonts = data.get("brand", {}).get("fonts", {})
    for key in ("regular", "semibold", "bold"):
        path = fonts.get(key)
        if path:
            try:
                file = sd.file_path(proot, path)
                assets[path] = "data:font/ttf;base64," + base64.b64encode(file.read_bytes()).decode()
            except (sd.StudioError, OSError): pass
    try:
        from PIL import Image, ImageOps
        pending = review_keys(data)
        budget, over = REVIEW_IMAGE_BUDGET, 0
        for row in data["media"]:
            path = row.get("poster") if row["kind"] == "video" else row["path"]
            if not path or path in assets: continue
            review = needs_review(path, pending)
            try:
                with Image.open(sd.file_path(proot, path)) as image:
                    image = ImageOps.exif_transpose(image).convert("RGB")
                    stream = io.BytesIO()
                    if review and budget > 0:
                        # Items waiting for approval keep enough resolution to judge text, crop and detail.
                        image.thumbnail((REVIEW_IMAGE_EDGE, REVIEW_IMAGE_EDGE)); image.save(stream, format="WEBP", quality=74, method=4)
                        budget -= stream.tell(); row["review_preview"] = True
                    else:
                        over += bool(review)
                        image.thumbnail((320, 320)); image.save(stream, format="WEBP", quality=48, method=4)
                    assets[path] = "data:image/webp;base64," + base64.b64encode(stream.getvalue()).decode()
            except (OSError, ValueError): continue
        if over:
            warnings.append(f"{over} ảnh chờ duyệt chỉ có thumbnail vì vượt trần {REVIEW_IMAGE_BUDGET // 1_000_000} MB ảnh độ phân giải duyệt.")
    except ImportError:
        warnings.append("Chưa có Pillow: ảnh chỉ có metadata; xem bản gốc trong Studio.")
    # The native graph and topical views are embedded; old generated HTML files are not dependencies.
    data["internal_links"]["artifacts"] = []
    data["internal_links"]["plans"] = []
    data["galleries"] = []; data["exports"] = []; data["trash"] = []
    data["html_export"] = dict(created_at=sd.now(), warnings=warnings, mode="read-only", documents=len(docs), previews=len(assets))
    bootstrap = dict(active_project=proot.name, projects=[dict(id=proot.name, name=data["project"]["name"], brand=data["project"]["brand"])], kinds=sd.KINDS, platforms=sd.PLATFORMS, capabilities={"codex":False,"video":False},mode="html",publishing="manual")
    payload = dict(bootstrap=bootstrap, snapshot=data, documents=docs, assets=assets)
    html = (static / "index.html").read_text(encoding="utf-8")
    html = html.replace('<link rel="icon" href="/favicon.svg" type="image/svg+xml">', '')
    html = html.replace('<link rel="stylesheet" href="/styles.css">', '<style>'+ (static/"styles.css").read_text(encoding="utf-8") +'</style>')
    html = html.replace('<script src="/advanced.js"></script>', '').replace('<script src="/production.js"></script>', '').replace('<script src="/editor.js"></script>', '').replace('<script src="/review-views.js"></script>', '')
    js = (static/"review-views.js").read_text(encoding="utf-8") + "\n" + (static/"editor.js").read_text(encoding="utf-8") + "\n" + (static/"advanced.js").read_text(encoding="utf-8") + "\n" + (static/"production.js").read_text(encoding="utf-8") + "\n" + (static/"app.js").read_text(encoding="utf-8")
    inline = '<script>window.STUDIO_HTML=' + json_script(payload) + ';</script><script type="module">' + re.sub(r'</script', r'<\\/script', js, flags=re.I) + '</script>'
    html = html.replace('<script type="module" src="/app.js"></script>', inline)
    temporary=out.with_suffix(".html.tmp");temporary.write_text(html,encoding="utf-8");temporary.replace(out)
    archive = out.with_name("marketing-html.zip")
    temporary_zip=archive.with_suffix(".zip.tmp")
    with zipfile.ZipFile(temporary_zip,"w",zipfile.ZIP_DEFLATED) as z:
        z.write(out,"index.html")
        z.writestr("HUONG-DAN.txt", f"Marketing HTML — {proot.name}\nMở index.html bằng Chrome/Edge, không cần Python hay server.\nSnapshot: {data['html_export']['created_at']}. Chỉ xem/tra cứu; dữ liệu không tự cập nhật.\nẢnh là thumbnail, không kèm MP4. Dùng Studio để sửa, duyệt, render và tải bản gốc.\n")
    temporary_zip.replace(archive)
    return dict(path=sd.rel(proot,out), zip_path=sd.rel(proot,archive), url=f"/files/{proot.name}/"+sd.rel(proot,out), size=out.stat().st_size, message="Đã xuất HTML độc lập; mở bằng trình duyệt trên máy công ty. Dữ liệu được đóng gói tại thời điểm xuất.", warnings=warnings)


if __name__ == "__main__":
    # CLI: rebuild the portable HTML for one project. The snapshot is built by the Studio worker in its own
    # process (it reads MKT_PROJECT-scoped modules), exactly as the "Xuất bản HTML mới" button does.
    import argparse
    import os
    import subprocess
    import sys
    ap = argparse.ArgumentParser(description="Export the read-only HTML reader for a project")
    ap.add_argument("--project", help="project slug (default: active project)")
    a = ap.parse_args()
    slug = a.project
    if not slug:
        from _common import PROJECT as slug
    try:
        sd.project(slug or "")
    except sd.StudioError as e:
        print(f"Lỗi: {e}", file=sys.stderr); sys.exit(1)
    worker = Path(__file__).resolve().parent / "studio_worker.py"
    r = subprocess.run([sys.executable, str(worker)], input=json.dumps({"action": "export_html", "data": {}}),
                       capture_output=True, text=True, encoding="utf-8",
                       env=dict(os.environ, MKT_PROJECT=slug, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
    try:
        out = json.loads(r.stdout[r.stdout.index("{"):])
    except ValueError:
        print((r.stderr or r.stdout)[-2000:], file=sys.stderr); sys.exit(1)
    if not out.get("ok"):
        print(f"Lỗi: {out.get('error')}", file=sys.stderr); sys.exit(1)
    res = out["result"]
    print(f"HTML Reader: projects/{slug}/{res['path']} ({res['size'] / 1_000_000:.1f} MB) · ZIP: projects/{slug}/{res['zip_path']}")
    for w in res.get("warnings", []):
        print(f"  ⚠ {w}")
