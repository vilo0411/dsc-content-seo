"""Project-scoped storage for Marketing Studio. Does not import active-project globals."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import time
import unicodedata
import uuid

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"seo": "write", "social": "social-post", "creative": "creative", "video": "video",
         "google-ad": "ads-copy", "meta-ad": "meta-ads-copy", "email": "email-sequence",
         "landing": "landing", "analytics": "analytics-report", "campaign": "campaign-brief", "brand": "setup",
         "internal-link": "link", "gsc-sync": "gsc-sync"}
PLATFORMS = ("website", "facebook", "instagram", "tiktok", "youtube", "linkedin", "zalo", "email", "google-ads", "meta-ads")
IGNORE_DIRS = {"lib", ".hyperframes", ".audio", "node_modules", ".git", "__pycache__", "raw", "archive"}


class StudioError(ValueError):
    pass


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def slugify(text):
    text = unicodedata.normalize("NFKD", str(text).replace("đ", "d").replace("Đ", "D"))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:65]


def load(file, default=None):
    try:
        return json.loads(Path(file).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return default


def save(file, data):
    file = Path(file)
    file.parent.mkdir(parents=True, exist_ok=True)
    tmp = file.with_name(file.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        os.replace(tmp, file)
    finally:
        tmp.unlink(missing_ok=True)


def project(slug, root=ROOT):
    if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,64}", slug):
        raise StudioError("Project không hợp lệ")
    base = (Path(root) / "projects").resolve()
    dest = (base / slug).resolve()
    if not dest.is_relative_to(base) or not (dest / "project.json").is_file():
        raise StudioError("Không tìm thấy project")
    return dest


def file_path(proot, value, *, exists=True):
    if not isinstance(value, str) or not value.startswith("knowledge/") or "\x00" in value:
        raise StudioError("Chỉ được truy cập tài liệu trong knowledge của project")
    p = (proot / value).resolve()
    if not p.is_relative_to((proot / "knowledge").resolve()) or not p.is_relative_to(proot.resolve()):
        raise StudioError("Đường dẫn vượt phạm vi project")
    parts = p.relative_to(proot.resolve()).parts
    if any(x.startswith(".") or x in {"raw", "node_modules", "__pycache__"} for x in parts):
        raise StudioError("File nội bộ không được mở qua Studio")
    if exists and not p.is_file():
        raise StudioError("Không tìm thấy file")
    return p


def rel(proot, p):
    return Path(p).resolve().relative_to(proot.resolve()).as_posix()


def sha(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def frontmatter(text):
    """Parsed YAML front matter of a Markdown document for review views; None when absent or invalid."""
    m = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", text, flags=re.S)
    if not m:
        return None
    try:
        import yaml
        value = yaml.safe_load(m.group(1))
        # Dates and other YAML types become plain strings so the value is JSON-safe.
        return json.loads(json.dumps(value, ensure_ascii=False, default=str)) if isinstance(value, dict) else None
    except Exception:  # invalid YAML or PyYAML missing: the view falls back to plain Markdown
        return None


def review_hash(proot, file):
    """Bind a creative review to the source, spec, QA and rendered files."""
    if file.name != "design.json":
        return sha(file)
    data = load(file)
    version = int(data.get("version", 1))
    folder = file_path(proot, rel(proot, file.parent / f"v{version}" / "qa.json"), exists=False).parent
    source = file_path(proot, rel(proot, file.parent.parent / data.get("source", "copy.md")), exists=False)
    files = [file, source, *sorted(walk(folder))]
    return hashlib.sha256("\n".join(rel(proot, f) + ":" + (sha(f) if f.is_file() else "missing") for f in files).encode()).hexdigest()


def text_field(data, key, *, required=False, limit=6000):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > limit:
        raise StudioError(f"{key}: nội dung không hợp lệ hoặc quá {limit} ký tự")
    if required and not value.strip():
        raise StudioError(f"Cần nhập {key}")
    return value.strip()


@contextmanager
def data_lock(proot):
    """Serialize small metadata writes across request and worker processes."""
    lock = proot / "cache/studio/data.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "w") as f:
                f.write(str(os.getpid()))
            break
        except FileExistsError:
            try:
                pid = int(lock.read_text())
                os.kill(pid, 0)
            except ProcessLookupError:
                lock.unlink(missing_ok=True)
                continue
            except (OSError, ValueError):
                pass
            if time.monotonic() - started > 10:
                raise StudioError("Dữ liệu đang được cập nhật; thử lại sau")
            time.sleep(.05)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


def walk(base):
    if not base.exists():
        return
    for current, dirs, files in os.walk(base):
        dirs[:] = [x for x in dirs if x not in IGNORE_DIRS and not x.startswith(".") and not (Path(current) / x).is_symlink()]
        for name in files:
            p = Path(current) / name
            if not p.is_symlink() and not name.startswith("."):
                yield p


def requests(proot):
    out = []
    for f in (proot / "knowledge/work-requests").glob("REQ-*/request.json"):
        try:
            row = load(f)
            row["path"] = rel(proot, f.parent / "brief.md")
            row["result_path"] = rel(proot, f.parent / "result.md") if (f.parent / "result.md").is_file() else ""
            out.append(row)
        except (ValueError, OSError, TypeError):
            pass
    return sorted(out, key=lambda x: x["created"], reverse=True)


def channels(proot):
    return [load(f) for f in sorted((proot / "knowledge/4-channels/channels").glob("*/channel.json"))]


def create_request(proot, data):
    kind = data.get("kind")
    if kind not in KINDS:
        raise StudioError("Loại công việc chưa hỗ trợ")
    title = text_field(data, "title", required=True, limit=180)
    brief = text_field(data, "brief", required=True, limit=12000)
    target_id = text_field(data, "target", limit=120)
    if target_id and (kind not in ("seo", "video") or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,119}", target_id)):
        raise StudioError("Bài hoặc video cần tiếp tục không hợp lệ")
    cid = text_field(data, "channel_id", limit=65)
    if cid and not any(c["id"] == cid for c in channels(proot)):
        raise StudioError("Kênh không thuộc project")
    platforms = data.get("platforms", [])
    if not isinstance(platforms, list) or any(p not in PLATFORMS for p in platforms):
        raise StudioError("Nền tảng không hợp lệ")
    campaign_id = text_field(data, "campaign_id", limit=100)
    if campaign_id and (not re.fullmatch(r"CMP-[a-z0-9-]{1,90}", campaign_id) or not sd_campaign_file(proot, campaign_id).is_file()):
        raise StudioError("Campaign không thuộc project")
    rid = f"REQ-{datetime.now():%y%m%d}-{slugify(title)[:38]}-{uuid.uuid4().hex[:6]}"
    target = proot / "knowledge/work-requests" / rid
    file_path(proot, f"knowledge/work-requests/{rid}/request.json", exists=False)
    target.mkdir(parents=True)
    row = dict(id=rid, project=proot.name, title=title, kind=kind, skill=KINDS[kind], brief=brief,
               channel_id=cid, platforms=platforms, campaign_id=campaign_id, target=target_id, status="Chờ agent", created=now(), updated=now())
    save(target / "request.json", row)
    (target / "brief.md").write_text(f"---\nCreated: {now()[:10]}\nUpdated: {now()[:10]}\nStatus: Chờ agent\n---\n\n# {title}\n\n{brief}\n\n"
        f"Kênh: {cid or 'chưa chọn'}\nNền tảng: {', '.join(platforms) or 'chưa chọn'}\nCampaign: {campaign_id or 'không'}\n", encoding="utf-8")
    if cid:
        channel = next(c for c in channels(proot) if c["id"] == cid)
        with (target / "brief.md").open("a", encoding="utf-8") as stream:
            stream.write("\n## Hồ sơ kênh tại lúc giao việc\n\n```json\n" + json.dumps(channel, ensure_ascii=False, indent=2) + "\n```\n")
    return row


def request_by_id(proot, rid):
    if not isinstance(rid, str) or not re.fullmatch(r"REQ-[a-z0-9-]{1,100}", rid):
        raise StudioError("Request ID không hợp lệ")
    file = file_path(proot, f"knowledge/work-requests/{rid}/request.json")
    row = load(file)
    if not row or row.get("project") != proot.name:
        raise StudioError("Request không thuộc project")
    return file, row


def save_channel(proot, data):
    name = text_field(data, "name", required=True, limit=100)
    cid = text_field(data, "id", limit=65) or slugify(name)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,64}", cid):
        raise StudioError("Mã kênh không hợp lệ")
    platforms = data.get("platforms", [])
    if not isinstance(platforms, list):
        raise StudioError("Danh sách nền tảng không hợp lệ")
    result = []
    for p in platforms:
        if not isinstance(p, dict) or p.get("platform") not in PLATFORMS:
            raise StudioError("Nền tảng chưa hỗ trợ")
        url = text_field(p, "url", limit=500)
        if url and not url.startswith("https://"):
            raise StudioError("URL tài khoản phải dùng https")
        result.append(dict(platform=p["platform"], account=text_field(p, "account", limit=120), url=url))
    formats = data.get("formats", [])
    if not isinstance(formats, list) or any(not isinstance(x, str) or len(x) > 100 for x in formats):
        raise StudioError("Format không hợp lệ")
    row = dict(id=cid, name=name, goal=text_field(data, "goal", required=True, limit=200),
               audience=text_field(data, "audience", limit=1000), tone=text_field(data, "tone", limit=1000),
               platforms=result, formats=formats, updated=now())
    save(file_path(proot, f"knowledge/4-channels/channels/{cid}/channel.json", exists=False), row)
    return row


def sd_campaign_file(proot, cid):
    return file_path(proot, f"knowledge/6-campaigns/{cid}/brief.md", exists=False)


def publications(proot):
    return load(proot / "knowledge/4-channels/publishing.json", {"version": 1, "items": []})["items"]


def schedule(proot, data):
    items = publications(proot)
    pid = text_field(data, "id", limit=80)
    previous = next((p for p in items if p["id"] == pid), None) if pid else None
    if pid and not previous:
        raise StudioError("Không tìm thấy lịch đăng")
    cid = text_field(data, "channel_id", required=True, limit=65)
    ch = next((c for c in channels(proot) if c["id"] == cid), None)
    if not ch:
        raise StudioError("Cần chọn kênh của project")
    platform = data.get("platform")
    if platform not in [p["platform"] for p in ch["platforms"]]:
        raise StudioError("Nền tảng chưa được cấu hình trong kênh")
    when = text_field(data, "scheduled_at", required=True, limit=50)
    try:
        d = datetime.fromisoformat(when.replace("Z", "+00:00"))
        if d.tzinfo is None:
            raise ValueError()
    except ValueError:
        raise StudioError("Ngày giờ phải có múi giờ")
    status = data.get("status", "Planned")
    if status not in ("Planned", "Ready", "Posted"):
        raise StudioError("Trạng thái lịch đăng không hợp lệ")
    url = text_field(data, "published_url", limit=1000)
    if status == "Posted" and not url.startswith("https://"):
        raise StudioError("Đánh dấu đã đăng cần URL bài đã đăng")
    target = text_field(data, "target_path", limit=1000)
    if target:
        file_path(proot, target)
    row = dict(id=pid or "PUB-" + uuid.uuid4().hex[:12], title=text_field(data, "title", required=True, limit=200),
               channel_id=cid, platform=platform, scheduled_at=when, status=status, target_path=target,
               caption=text_field(data, "caption", limit=12000), published_url=url, updated=now())
    if previous:
        items[items.index(previous)] = row
    else:
        items.append(row)
    save(file_path(proot, "knowledge/4-channels/publishing.json", exists=False), {"version": 1, "items": items})
    return row


def editable(proot, file):
    path = rel(proot, file)
    if any(x in Path(path).parts for x in ("approved", "delivery", "3-finalized", "4-cms", "archive")):
        return False
    if file.name == "script.json" and re.fullmatch(r"v\d+",file.parent.name) and file.parent.parent.name.startswith("VID-"):
        manifest = load(file.parent.parent/"job.json",{})
        return manifest.get("project")==proot.name and file.parent.name==f"v{manifest.get('version')}" and not manifest.get("script_approval")
    if file.name=="design.json" and path.startswith(("knowledge/4-channels/","knowledge/6-campaigns/")):
        design=load(file,{})
        return design.get("version",1) not in [x.get("v") for x in design.get("approved",[])]
    return file.suffix == ".md" and (path.startswith("knowledge/3-seo/content/1-outlines/") or
        path.startswith("knowledge/3-seo/content/2-drafts/") or
        path.startswith("knowledge/work-requests/") or
        (path.startswith(("knowledge/4-channels/", "knowledge/6-campaigns/")) and "video/" not in path and file.name != "README.md"))


def suggested_formats(channel, catalog):
    text = unicodedata.normalize("NFD", " ".join(str(channel.get(k, "")) for k in ("goal", "audience", "name"))).lower()
    text = "".join(c for c in text if not unicodedata.combining(c))
    patterns = {"009": ("so lieu", "ban tin", "tai chinh", "tin tuc"), "042": ("san pham", "quang cao", "chuyen doi"),
                "011": ("giai thich", "kien thuc", "giao duc"), "109": ("ban tin", "tin tuc", "tre"),
                "113": ("quy trinh", "huong dan", "checklist"), "007": ("ke chuyen", "cong dong"),
                "120": ("hoc", "kien thuc", "giao duc"), "016": ("san pham", "ban hang")}
    ranked = []
    for t in catalog:
        hits = [w for w in patterns.get(t["id"], ()) if w in text]
        if hits:
            ranked.append({"id": t["id"], "name": t["name"], "reason": "Phù hợp chủ đề: " + ", ".join(hits), "score": len(hits)})
    return sorted(ranked, key=lambda x: -x["score"])[:6]
