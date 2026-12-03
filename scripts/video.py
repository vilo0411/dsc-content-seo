#!/usr/bin/env python3
"""Video marketing theo project. Agent viết kịch bản/cảnh; LumReels preview/render, không tự publish.

    python3 scripts/video.py setup
    python3 scripts/video.py doctor
    python3 scripts/video.py new slug --title "Tiêu đề" --source knowledge/path.md
    python3 scripts/video.py qa VID-id --stage script
    python3 scripts/video.py approve VID-id --stage script --reviewer "Tên người duyệt"
    python3 scripts/video.py prepare VID-id
    python3 scripts/video.py preview VID-id
    python3 scripts/video.py render VID-id
    python3 scripts/video.py qa VID-id --stage video
    python3 scripts/video.py approve VID-id --stage video --reviewer "Tên người duyệt"
    python3 scripts/video.py export VID-id
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata
from urllib.parse import urlsplit

from _common import ROOT, PROOT, PROJECT, CFG, slugify
from activity_log import emit
from video_tts import synthesize, python_path

ENGINE_SPEC = ROOT / ".agents/domains/video/engine.json"
BRIDGE = ROOT / "scripts/video_bridge.mjs"
STYLES = ("explainer", "list", "product")


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read_json(file):
    return json.loads(Path(file).read_text(encoding="utf-8"))


def write_json(file, data):
    file = Path(file)
    temporary = file.with_suffix(file.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(file)


def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def contained(file, root):
    file, root = Path(file).resolve(), Path(root).resolve()
    if not file.is_relative_to(root):
        raise ValueError(f"Đường dẫn nằm ngoài phạm vi: {file}")
    return file


def input_file(value):
    file = Path(value)
    if not file.is_absolute():
        file = PROOT / value if str(value).startswith("knowledge/") else ROOT / value
    return contained(file, PROOT)


def engine_root():
    return Path(os.environ.get("MKT_VIDEO_ENGINE", ROOT / "scratch/video-runtime/lumreels")).resolve()


def roots():
    yield PROOT / "knowledge/4-channels/video"
    yield from (PROOT / "knowledge/6-campaigns").glob("CMP-*/video")


def jobs():
    for root in roots():
        for file in sorted(root.glob("VID-*/job.json")):
            yield contained(file, PROOT).parent


def find(ref):
    matches = [j for j in jobs() if j.name == ref or j.name.endswith("-" + ref)]
    if len(matches) != 1:
        raise ValueError(f"Cần khớp đúng một video trong project {PROJECT}: {ref} (khớp {len(matches)})")
    job = matches[0]
    if read_json(job / "job.json")["project"] != PROJECT:
        raise ValueError("Job thuộc project khác")
    return job


def version_dir(job, manifest=None):
    manifest = manifest or read_json(job / "job.json")
    return contained(job / f"v{manifest['version']}", job)


@contextmanager
def locked(job):
    """An exclusive per-job lock; recover only when its owner is no longer alive."""
    file = job / ".lock"
    for _ in range(2):
        try:
            fd = os.open(file, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "w") as stream:
                stream.write(str(os.getpid()))
            break
        except FileExistsError:
            try:
                pid = int(file.read_text())
                if pid <= 0:
                    raise ValueError("Lock PID không hợp lệ; kiểm tra .lock trước khi xoá")
                os.kill(pid, 0)
            except ProcessLookupError:
                file.unlink(missing_ok=True)
                continue
            raise ValueError("Video đang có tiến trình chạy hoặc lock cần kiểm tra")
    else:
        raise ValueError("Không lấy được khóa job")
    try:
        yield
    finally:
        file.unlink(missing_ok=True)


def save(job, manifest, action="status"):
    manifest["updated"] = now()
    write_json(job / "job.json", manifest)
    emit("video", action, job.name, skill="video", status_to=manifest["status"], path=job / "job.json")


def ensure_editable(job):
    m = read_json(job / "job.json")
    if m.get("video_approval"):
        raise ValueError("Bản video đã duyệt bất biến. Dùng revise để tạo phiên bản mới.")
    return m, version_dir(job, m)


def new_job(slug, title, source, duration=30, style="explainer", campaign=None, tts_provider="edge", voice=None):
    if not 15 <= duration <= 90 or style not in STYLES:
        raise ValueError("Video v1: 15–90 giây; style explainer/list/product")
    source = input_file(source)
    if not source.is_file():
        raise ValueError("Không thấy file nguồn trong project")
    slug = slugify(slug)
    if not slug:
        raise ValueError("Slug trống")
    base = PROOT / "knowledge/4-channels/video"
    if campaign:
        import campaign as campaign_module
        base = contained(campaign_module.find(campaign), PROOT) / "video"
    job = contained(base / f"VID-{datetime.now():%y%m%d}-{slug}", PROOT)
    job.mkdir(parents=True, exist_ok=False)
    v = job / "v1"
    v.mkdir()
    (v / "scene").mkdir()
    shutil.copyfile(source, job / ("source" + source.suffix))
    m = dict(schema_version=1, id=job.name, project=PROJECT, title=title, campaign=campaign,
             source=str(source.relative_to(PROOT.resolve())), source_sha256=digest(source), duration=duration,
             style=style, aspect="9:16", fps=30, version=1, status="Brief", created=now(),
             tts={"provider": tts_provider, "voice": voice or ("vi-VN-NamMinhNeural" if tts_provider == "edge" else ("vi-VN-Neural2-D" if tts_provider == "gcp" else "translate-default")), "language": "vi"},
             script_approval=None, video_approval=None, qa_rounds={"script": 0, "video": 0})
    save(job, m, "create")
    (v / "brief.md").write_text(f"# {title}\n\nCreated: {now()[:10]}\nUpdated: {now()[:10]}\n\n"
        f"Nguồn: {m['source']}\nThời lượng: {duration}s · {style}\n\n"
        "Mục tiêu: [điền]\nPersona: [điền]\nCTA: [điền theo project]\n"
        "Fact/nguồn được phép: [điền]\nTheme mùa vụ: không\n", encoding="utf-8")
    write_json(v / "script.json", {"title": title, "cta_url": CFG.get("host", "").rstrip("/") + CFG.get("primary_cta_path", ""),
        "scenes": [{"duration": duration, "heading": "", "text": "", "narration": "", "sources": []}]})
    return job


def script_issues(job):
    import mkt_lint
    m = read_json(job / "job.json")
    v = version_dir(job, m)
    s = read_json(v / "script.json")
    errors = []
    if not isinstance(s, dict):
        return ["Kịch bản phải là JSON object"], {}
    if not isinstance(s.get("title"), str) or not s["title"].strip() or not isinstance(s.get("scenes"), list) or not s["scenes"]:
        return ["Thiếu title hoặc scenes"], s
    total = 0
    blocks = []
    for i, scene in enumerate(s["scenes"], 1):
        if not isinstance(scene, dict):
            errors.append(f"Cảnh {i}: phải là JSON object")
            continue
        d = scene.get("duration", 0)
        if isinstance(d, bool) or not isinstance(d, (float, int)) or not math.isfinite(d) or d < 2:
            errors.append(f"Cảnh {i}: duration phải ≥ 2 giây")
        else:
            total += d
        if any(not isinstance(scene.get(k, ""), str) for k in ("heading", "text", "narration")):
            errors.append(f"Cảnh {i}: heading/text/narration phải là chuỗi")
            continue
        if not scene.get("heading", "").strip() or not scene.get("narration", "").strip():
            errors.append(f"Cảnh {i}: thiếu heading hoặc narration")
        block = "\n".join(str(scene.get(k, "")) for k in ("heading", "text", "narration"))
        blocks.append(block)
        if unicodedata.normalize("NFC", block) != block:
            errors.append(f"Cảnh {i}: chữ cần chuẩn hóa NFC")
        if re.search(r"\d", block) and not scene.get("sources"):
            errors.append(f"Cảnh {i}: nội dung có số cần nguồn trong sources")
        if not isinstance(scene.get("sources", []), list):
            errors.append(f"Cảnh {i}: sources phải là danh sách")
            continue
        whitelist = PROOT / "knowledge/1-brand/source-whitelist.md"
        domains = set(CFG.get("own_domains", []))
        if whitelist.exists():
            domains.update(re.findall(r"(?m)^- ([a-z0-9.-]+\.[a-z]{2,})\b", whitelist.read_text()))
        for source in scene.get("sources", []):
            if not isinstance(source, str):
                errors.append(f"Cảnh {i}: nguồn phải là URL hoặc đường dẫn file")
                continue
            if source.startswith("https://"):
                host = urlsplit(source).hostname or ""
                if not any(host == d or host.endswith("." + d) for d in domains):
                    errors.append(f"Cảnh {i}: nguồn ngoài whitelist: {host}")
            else:
                try:
                    if not input_file(source.split("#", 1)[0]).is_file():
                        errors.append(f"Cảnh {i}: nguồn không tồn tại: {source}")
                except ValueError:
                    errors.append(f"Cảnh {i}: nguồn nằm ngoài project")
    if abs(total - m["duration"]) > .01:
        errors.append(f"Tổng thời lượng {total}s khác brief {m['duration']}s")
    expected = CFG.get("host", "").rstrip("/") + CFG.get("primary_cta_path", "")
    if not expected or s.get("cta_url") != expected:
        errors.append("CTA URL phải đúng host + primary_cta_path của project")
    report = mkt_lint.Report(str(v / "script.json"), "video")
    hard, _, _ = mkt_lint.ql.load_blacklist()
    block = "\n".join(blocks)
    mkt_lint.check_compliance(report, "Video", block, "video")
    mkt_lint.check_anti_ai(report, "Video", block, hard, mkt_lint.ql.load_forbidden_terms())
    errors += [f"{issue.rule}: {issue.msg}" for issue in report.issues if issue.severity in ("CRITICAL", "MAJOR")]
    return errors, s


def script_hash(v):
    return digest(v / "script.json")


def require_script(job):
    m = read_json(job / "job.json")
    v = version_dir(job, m)
    if not m.get("script_approval") or m["script_approval"]["hash"] != script_hash(v):
        raise ValueError("Kịch bản chưa duyệt hoặc đã thay đổi. Chạy QA và duyệt lại kịch bản.")
    if script_issues(job)[0]:
        raise ValueError("Kịch bản không còn đạt QA")
    return m, v


def tree_hash(v, *, output=False):
    """Bind approvals to every render input, not just index.html."""
    files = [v / "script.json", v / "prepared.json", v / "brand.json", v / "font-manifest.json"]
    files += sorted((v / "scene").rglob("*"))
    if output:
        files += [v / "out.mp4", v / "render.json"]
    h = hashlib.sha256()
    for file in files:
        if file.is_file() and not any(x in file.parts for x in ("lib", ".hyperframes")):
            contained(file, v)
            h.update(str(file.relative_to(v)).encode())
            h.update(file.read_bytes())
    return h.hexdigest()


def bridge(action, v, **kwargs):
    engine = engine_root()
    expected = read_json(ENGINE_SPEC)["revision"]
    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=engine, text=True).strip()
    if actual != expected or "project-fonts-v1" not in (engine / "engine/lib.mjs").read_text():
        raise ValueError("Engine không khớp commit/bản vá đã pin; chạy doctor/setup")
    request = dict(action=action, engine=str(engine_root()), version_dir=str(v.resolve()), **kwargs)
    file = v / f"request-{action}.json"
    write_json(file, request)
    log = v / f"{action}.log"
    env = {**os.environ, "LUMREELS_HF_SLOTS": "1", "LUMREELS_SKIP_UPDATE": "1"}
    with log.open("w", encoding="utf-8") as stream:
        proc = subprocess.Popen(["node", str(BRIDGE), str(file)], stdout=stream, stderr=subprocess.STDOUT,
                                env=env, start_new_session=os.name != "nt")
        try:
            code = proc.wait(timeout=1200)
        except subprocess.TimeoutExpired:
            if os.name != "nt":
                import signal
                os.killpg(proc.pid, signal.SIGTERM)
            else:
                proc.terminate()
            proc.wait(timeout=20)
            raise RuntimeError(f"Engine quá 20 phút. Xem {log}")
    result = v / f"{action}.json"
    if code or not result.exists():
        raise RuntimeError(f"Engine {action} lỗi. Xem {log}: " + log.read_text()[-1000:])
    r = read_json(result)
    if not r.get("ok"):
        raise RuntimeError(f"Engine {action} FAIL: {r.get('errors', r)}")
    return r


def brand_assets(v):
    brand = read_json(PROOT / "knowledge/1-brand/brand.json")
    assets = v / "scene/assets"
    assets.mkdir(parents=True, exist_ok=True)
    fonts = brand["fonts"]
    family = fonts["family"]
    css = []
    weights = []
    for key, weight in (("regular", 400), ("semibold", 600), ("bold", 700), ("extrabold", 800)):
        if not fonts.get(key):
            continue
        src = input_file(fonts[key])
        if not src.is_file():
            raise ValueError(f"Thiếu font brand: {src}")
        shutil.copyfile(src, assets / src.name)
        weights.append(weight)
        css.append(f"@font-face{{font-family:'{family}';src:url('./{src.name}');font-weight:{weight};font-display:block;}}")
    if not css:
        raise ValueError("Brand kit chưa có file font")
    (assets / "brand.css").write_text("\n".join(css), encoding="utf-8")
    for key in ("dark_bg", "light_bg"):
        src = input_file(brand["logo"][key])
        shutil.copyfile(src, assets / (key + src.suffix))
    write_json(v / "brand.json", brand)
    write_json(v / "font-manifest.json", [{"family": family, "kind": "sans", "weights": weights, "italic": []}])
    return brand


def prepare(job):
    ensure_editable(job)
    m, v = require_script(job)
    if m["qa_rounds"]["video"] >= 2:
        raise ValueError("Đã hết hai vòng QA video; cần user điều chỉnh brief và revise")
    brand_assets(v)
    s = read_json(v / "script.json")
    segments, t = [], 0
    for scene in s["scenes"]:
        audio = synthesize(scene["narration"], PROOT / "cache/video/tts", **m["tts"])
        if audio["duration"] > scene["duration"] - .3:
            raise ValueError(f"Lời đọc dài {audio['duration']:.2f}s, cảnh {scene['duration']}s: rút gọn hoặc sửa thời lượng và duyệt lại")
        target = v / "scene/assets" / f"voice-{len(segments)}.mp3"
        shutil.copyfile(audio["file"], target)
        segments.append({**audio, "file": str(target.relative_to(v)), "t": t, "end": t + audio["duration"]})
        t += scene["duration"]
    prepared = {"script_hash": script_hash(v), "engine": read_json(ENGINE_SPEC),
                "duration": m["duration"], "segments": segments}
    write_json(v / "prepared.json", prepared)
    if not (v / "scene/index.html").exists():
        from video_scene import starter
        (v / "scene/index.html").write_text(starter(s, prepared, read_json(v / "brand.json"), m["style"]), encoding="utf-8")
    (v / "storyboard.md").write_text("# " + s["title"] + "\n\n" + "\n\n".join(
        f"## {i+1}. {scene['heading']}\n\nThời lượng: {scene['duration']}s\n\n{scene.get('text', '')}\n\n"
        f"Lời đọc: {scene['narration']}" for i, scene in enumerate(s["scenes"])), encoding="utf-8")
    (v / "PROMPT.md").write_text(
        "# Viết cảnh video theo kịch bản đã duyệt\n\n"
        "Đọc script.json, prepared.json, brand.json và engine/AUTHORING.md trong engine đã pin. "
        "Viết scene/index.html bằng VideoScene.define({duration,fps:30,width:1080,height:1920,render(t)}). "
        "Root khai báo data-composition-id=main, data-duration, data-width, data-height, data-fps. "
        "Nạp ./lib/runtime/scene.js và ./lib/vendor/gsap.min.js. CSS brand: ./assets/brand.css. "
        "Chỉ dùng màu, gradient, font brand; không dùng palette/font của guidance. "
        "Giữ nguyên lời và chữ trong script, không thêm claim. Mỗi heading/text/caption đặt data-video-text. "
        "Mỗi caption là một đoạn narration đầy đủ, hiển thị trong [t,end] từ prepared.segments. "
        "Chừa vùng an toàn: trái 80px, phải 180px, trên 180px, dưới 300px. "
        "Logo có data-video-logo, dùng đúng biến thể brand. CTA ở cảnh cuối có chữ và URL trong script. "
        "Mỗi khung là hàm thuần theo t; không network, random không seed hay đồng hồ thật. "
        "Không tạo audio.json voice; audio provider do adapter quản lý. "
        "Có thể tạo scene/audio.json chỉ chứa music, sfx; mặc định nhạc chill và không SFX. "
        "Không render bằng CLI trực tiếp: dùng video.py preview/render để giữ gate và log.\n",
        encoding="utf-8")
    m.update(status="Đang dựng", video_approval=None)
    save(job, m, "run")
    return v


def require_prepared(job):
    m, v = require_script(job)
    p = read_json(v / "prepared.json")
    if p["script_hash"] != script_hash(v):
        raise ValueError("prepared.json cũ; chạy prepare lại")
    if p["engine"] != read_json(ENGINE_SPEC):
        raise ValueError("Engine lock đổi; prepare và kiểm chứng lại")
    if read_json(v / "brand.json") != read_json(PROOT / "knowledge/1-brand/brand.json"):
        raise ValueError("Brand kit đã đổi; prepare và QA lại")
    return m, v


def run_media(job, action):
    ensure_editable(job)
    m, v = require_prepared(job)
    if m["qa_rounds"]["video"] >= 2:
        raise ValueError("Đã hết hai vòng QA video; cần user điều chỉnh brief và revise")
    m.update(status="Đang render" if action == "render" else "Đang preview", video_approval=None)
    save(job, m, "run")
    try:
        r = bridge(action, v)
        if action == "render":
            write_json(v / "render-input.json", {"hash": tree_hash(v)})
        m.update(status="Chờ QA video" if action == "render" else "Đang dựng", video_approval=None)
        save(job, m, "run")
        return r
    except Exception:
        m["status"] = "Lỗi engine"
        save(job, m)
        raise


def qa(job, stage):
    m, v = ensure_editable(job)
    stamp = script_hash(v) if stage == "script" else tree_hash(v, output=True)
    report = v / f"qa-{stage}.json"
    if report.exists() and read_json(report).get("hash") == stamp:
        return read_json(report)
    if m["qa_rounds"][stage] >= 2:
        raise ValueError("⚠️ Remaining issues: đã chạy hai vòng QA. Cần user điều chỉnh brief và revise.")
    errors, _ = script_issues(job)
    if stage == "video":
        try:
            require_prepared(job)
            if read_json(v / "render-input.json")["hash"] != tree_hash(v):
                errors.append("Cảnh/asset đã đổi sau render; cần render lại")
            r = bridge("inspect", v)
            errors += r.get("issues", [])
        except (ValueError, RuntimeError, OSError) as e:
            errors.append(str(e))
    r = dict(passed=not errors, errors=errors, hash=stamp, stage=stage, checked=now(),
             limits="Máy không xác nhận độ đúng fact, quyền asset, chất lượng thiết kế hoặc phát âm; cần xem/nghe thủ công.")
    write_json(report, r)
    m["qa_rounds"][stage] += 1
    m["status"] = ("Chờ duyệt kịch bản" if stage == "script" else "Chờ duyệt video") if r["passed"] else "QA FAIL"
    save(job, m, "qa")
    return r


def approve(job, stage, reviewer, note):
    m, v = ensure_editable(job)
    stamp = script_hash(v) if stage == "script" else tree_hash(v, output=True)
    report = read_json(v / f"qa-{stage}.json")
    if not report["passed"] or report["hash"] != stamp:
        raise ValueError("QA chưa PASS hoặc báo cáo đã cũ")
    if stage == "video":
        require_prepared(job)
        if read_json(v / "render-input.json")["hash"] != tree_hash(v):
            raise ValueError("Render đã cũ")
        if not note.strip():
            raise ValueError("Cần --note ghi nhận người duyệt đã xem hình/nghe tiếng và kiểm fact/brand")
    m[stage + "_approval"] = dict(hash=stamp, reviewer=reviewer, note=note, at=now())
    m["status"] = "Kịch bản đã duyệt" if stage == "script" else "Video đã duyệt"
    approved = v / "approved"
    approved.mkdir(exist_ok=True)
    write_json(approved / f"{stage}.json", m[stage + "_approval"])
    if stage == "video":
        shutil.copyfile(v / "out.mp4", approved / "out.mp4")
    save(job, m, "approve")
    return m


def revise(job, note):
    m = read_json(job / "job.json")
    previous = version_dir(job, m)
    v = job / f"v{m['version'] + 1}"
    v.mkdir(exist_ok=False)
    (v / "scene").mkdir()
    for name in ("brief.md", "script.json"):
        shutil.copyfile(previous / name, v / name)
    m.update(version=m["version"] + 1, status="Brief", script_approval=None, video_approval=None,
             qa_rounds={"script": 0, "video": 0}, revision_note=note)
    save(job, m, "revise")
    return v


def export(job):
    m, v = require_prepared(job)
    a = m.get("video_approval")
    if not a or a["hash"] != tree_hash(v, output=True):
        raise ValueError("Video chưa duyệt hoặc đã thay đổi")
    if digest(v / "out.mp4") != digest(v / "approved/out.mp4"):
        raise ValueError("Bản MP4 đã duyệt bị thay đổi")
    dest = v / "delivery"
    dest.mkdir(exist_ok=True)
    for name in ("out.mp4", "script.json", "storyboard.md", "qa-video.json"):
        shutil.copyfile(v / name, dest / name)
    shutil.copyfile(engine_root() / "LICENSE", dest / "LUMREELS-LICENSE.txt")
    shutil.copyfile(engine_root() / "THIRD_PARTY_NOTICES.md", dest / "THIRD_PARTY_NOTICES.md")
    emit("video", "export", job.name, skill="video", path=dest)
    return dest


def summary():
    rows = []
    for job in jobs():
        try:
            m = read_json(job / "job.json")
            v = version_dir(job, m)
            status = m["status"]
            if m.get("script_approval") and m["script_approval"]["hash"] != script_hash(v):
                status = "Kịch bản đã đổi — cần duyệt lại"
            if m.get("video_approval") and m["video_approval"]["hash"] != tree_hash(v, output=True):
                status = "Video đã đổi — cần duyệt lại"
            stage = "script" if status == "Chờ duyệt kịch bản" else "video" if status == "Chờ duyệt video" else ""
            rows.append(dict(id=job.name, title=m["title"], version=m["version"], status=status,
                             stage=stage, updated=m["updated"], path=v.relative_to(PROOT.resolve()).as_posix(),
                             review=(v / "review.html").relative_to(PROOT.resolve()).as_posix()))
        except (OSError, ValueError, KeyError) as e:
            rows.append(dict(id=job.name, status="Job lỗi: " + str(e), stage="", path=job.resolve().relative_to(PROOT.resolve()).as_posix()))
    return rows


def review_page(job):
    m = read_json(job / "job.json")
    v = version_dir(job, m)
    s = read_json(v / "script.json")
    if not isinstance(s, dict) or not isinstance(s.get("scenes"), list) or any(not isinstance(x, dict) for x in s["scenes"]):
        (v / "review.html").write_text('<!doctype html><meta charset="utf-8"><p>Kịch bản sai schema; xem qa-script.json và sửa trước khi duyệt.</p>', encoding="utf-8")
        return
    (v / "storyboard.md").write_text("# " + s["title"] + "\n\n" + "\n\n".join(
        f"## {i+1}. {x.get('heading', '')}\n\n{x.get('duration')}s · {x.get('text', '')}\n\n"
        f"Lời đọc: {x.get('narration', '')}\n\nNguồn: {json.dumps(x.get('sources', []), ensure_ascii=False)}"
        for i, x in enumerate(s["scenes"])), encoding="utf-8")
    h = html.escape
    scenes = "".join(f"<li><h3>{h(str(x.get('heading', '')))}</h3><p>{h(str(x.get('text', '')))}</p>"
                     f"<p>Lời đọc ({x.get('duration')}s): {h(str(x.get('narration', '')))}</p>"
                     f"<p>Nguồn: {h(json.dumps(x.get('sources', []), ensure_ascii=False))}</p></li>" for x in s["scenes"])
    body = f"<h1>{h(m['title'])} · v{m['version']}</h1><p>{h(m['status'])}</p>"
    body += f"<p>TTS: {h(m['tts']['provider'])} · {h(m['tts']['voice'])}</p><ol>{scenes}</ol>"
    for stage in ("script", "video"):
        f = v / f"qa-{stage}.json"
        if f.exists():
            body += f"<h2>QA {stage}</h2><pre>{h(f.read_text())}</pre>"
    if (v / "preview.jpg").exists():
        body += '<p><img src="preview.jpg" width="720" alt="16 khung hình kiểm tra"></p>'
    if (v / "out.mp4").exists():
        body += '<video controls preload="metadata" src="out.mp4" width="360"></video>'
    body += f"<p>CTA: {h(s.get('cta_url', ''))}</p><p>Duyệt qua chat: /video approve {h(job.name)} --stage script|video</p>"
    (v / "review.html").write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Video review</title>'
        '<body>' + body + '</body></html>', encoding="utf-8")


def setup():
    spec = read_json(ENGINE_SPEC)
    engine = engine_root()
    if not engine.exists():
        engine.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", spec["repository"], str(engine)], check=True)
        subprocess.run(["git", "checkout", spec["revision"]], cwd=engine, check=True)
    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=engine, text=True).strip()
    if actual != spec["revision"]:
        raise ValueError("Engine khác commit đã pin; không tự ghi đè checkout hiện có")
    subprocess.run([shutil.which("npm") or "npm", "ci", "--no-audit", "--no-fund"], cwd=engine, check=True)
    patch_engine(engine)
    import venv
    tts_env = ROOT / "scratch/video-runtime/tts-venv"
    if not tts_env.exists():
        venv.EnvBuilder(with_pip=True).create(tts_env)
    subprocess.run([python_path(), "-m", "pip", "install", "-r", str(ROOT / ".agents/domains/video/requirements.txt")], check=True)
    return dict(engine=str(engine), revision=actual)


def patch_engine(engine):
    """A narrow, version-checked additive patch; never alter shared fonts per project."""
    file = engine / "engine/lib.mjs"
    text = file.read_text()
    old = "try { return JSON.parse(fs.readFileSync(path.join(ENGINE, 'fonts', 'fonts.json'), 'utf8')); } catch { return []; }"
    new = """// project-fonts-v1: register local project families without replacing engine fonts.
  const extra = process.env.MKT_VIDEO_FONT_MANIFEST
    ? JSON.parse(fs.readFileSync(process.env.MKT_VIDEO_FONT_MANIFEST, 'utf8')) : [];
  try { return [...JSON.parse(fs.readFileSync(path.join(ENGINE, 'fonts', 'fonts.json'), 'utf8')), ...extra]; }
  catch { return extra; }"""
    if old in text:
        file.write_text(text.replace(old, new))
    elif "project-fonts-v1" not in text:
        raise ValueError("Không khớp bản vá font; cần kiểm tra engine")


def doctor():
    checks = {}
    for name in ("node", "npm", "ffmpeg", "ffprobe"):
        checks[name] = shutil.which(name)
    if checks["node"]:
        major = int(subprocess.check_output(["node", "--version"], text=True).strip().lstrip("v").split(".")[0])
        checks["node>=22"] = major >= 22
    candidates = [os.environ.get("CHROME_PATH", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  shutil.which("google-chrome") or "", shutil.which("chromium") or "",
                  r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    checks["chrome"] = next((p for p in candidates if p and Path(p).is_file()), None)
    engine = engine_root()
    checks["engine"] = (engine / "node_modules/hyperframes/bin/hyperframes.mjs").is_file()
    checks["font_patch"] = (engine / "engine/lib.mjs").exists() and "project-fonts-v1" in (engine / "engine/lib.mjs").read_text()
    checks["brand"] = (PROOT / "knowledge/1-brand/brand.json").exists()
    py = python_path()
    r = subprocess.run([py, "-c", "import edge_tts, gtts"], capture_output=True, timeout=30)
    checks["tts_dependencies"] = r.returncode == 0
    if engine.exists():
        actual = subprocess.run(["git", "rev-parse", "HEAD"], cwd=engine, capture_output=True, text=True)
        checks["pinned_revision"] = actual.stdout.strip() == read_json(ENGINE_SPEC)["revision"]
    return {"passed": all(checks.values()), "checks": checks, "engine_path": str(engine),
            "tts_python": py, "note": "Edge/gTTS cần mạng; doctor chỉ kiểm dependency, chưa gọi dịch vụ. Google Cloud/Gemini bằng API key chưa bật."}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("setup", "doctor", "status"):
        sub.add_parser(cmd)
    p = sub.add_parser("new")
    p.add_argument("slug"); p.add_argument("--title", required=True); p.add_argument("--source", required=True)
    p.add_argument("--duration", type=int, default=30); p.add_argument("--style", choices=STYLES, default="explainer")
    p.add_argument("--campaign")
    p.add_argument("--tts-provider", choices=("edge", "gtts", "gcp"), default="edge")
    p.add_argument("--voice", help="Edge voice ID; gtts dùng giọng mặc định theo ngôn ngữ")
    for cmd in ("prepare", "preview", "render", "qa", "approve", "revise", "export"):
        p = sub.add_parser(cmd); p.add_argument("ref")
        if cmd in ("qa", "approve"):
            p.add_argument("--stage", choices=("script", "video"), required=True)
        if cmd == "approve":
            p.add_argument("--reviewer", required=True); p.add_argument("--note", default="")
        if cmd == "revise":
            p.add_argument("--note", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "new":
            result = new_job(a.slug, a.title, a.source, a.duration, a.style, a.campaign, a.tts_provider, a.voice)
            review_page(result)
        elif a.cmd in ("setup", "doctor", "status"):
            result = {"setup": setup, "doctor": doctor, "status": summary}[a.cmd]()
        else:
            job = find(a.ref)
            with locked(job):
                if a.cmd == "qa": result = qa(job, a.stage)
                elif a.cmd == "approve": result = approve(job, a.stage, a.reviewer, a.note)
                elif a.cmd == "revise": result = revise(job, a.note)
                elif a.cmd == "export": result = export(job)
                elif a.cmd == "prepare": result = prepare(job)
                else: result = run_media(job, a.cmd)
                review_page(job)
        print(json.dumps(str(result) if isinstance(result, Path) else result, ensure_ascii=False, indent=2))
        if isinstance(result, dict) and result.get("passed") is False:
            return 1
        return 0
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as e:
        print(f"Video: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
