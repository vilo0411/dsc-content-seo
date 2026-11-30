"""Connect agent requests to verified production artifacts in one project."""
import re
import time

import studio_data as sd


def outcome(proot, req):
    base = "knowledge/work-requests/" + req["id"]
    try:
        manifest = sd.load(sd.file_path(proot, base + "/outputs.json", exists=False), {})
        result = sd.file_path(proot, base + "/result.md", exists=False)
        text = result.read_text(encoding="utf-8")[:60000] if result.is_file() else ""
    except (ValueError, OSError):
        manifest, text = {}, ""
    structured = manifest.get("outcome", {}) if isinstance(manifest, dict) else {}
    if isinstance(structured, dict) and structured.get("state") in ("blocked", "waiting_review", "completed"):
        return {"state": structured["state"], "message": str(structured.get("message", ""))[:1000],
                "code": str(structured.get("code", ""))[:80]}
    status = re.search(r"^Status:\s*(.+)$", text[:1500], re.M | re.I)
    if status and re.search(r"chờ bổ sung|blocked|cần (?:thông tin|bổ sung)|bị chặn", status[1], re.I):
        missing_serp = "DATAFORSEO_LOGIN" in text or "DATAFORSEO_PASSWORD" in text
        return {"state": "blocked", "code": "serp_config_missing" if missing_serp else "needs_input",
                "message": "Chưa cấu hình kết nối nghiên cứu Google (DataForSEO)." if missing_serp else "Agent cần bổ sung thông tin hoặc nguồn dữ liệu trước khi tiếp tục."}
    if text:
        return {"state": "finished", "message": "Lượt xử lý đã kết thúc. Kiểm tra đầu ra và bước tiếp theo."}
    return {}


def needs_serp(proot, req):
    if req.get("kind") != "seo" or req.get("skill") not in ("write", "outlining", "optimize") or "--no-serp" in req.get("brief", ""):
        return False
    slug = req.get("target") or sd.slugify(req.get("title", ""))
    for folder, prefix in (("1-outlines", "Outline-"), ("1-outlines", ""), ("2-drafts", "Draft-"), ("2-drafts", "Optimize-")):
        if sd.file_path(proot, f"knowledge/3-seo/content/{folder}/{prefix}{slug}.md", exists=False).is_file():
            return False
    # Match the research script's cache expiry and legacy corruption checks.
    cache = proot / "knowledge/raw/serp" / (slug + ".json")
    try:
        data = sd.load(cache, {})
        valid = "serp_features" in data or data.get("serp_source") or len(data.get("organic") or []) >= 5
        if valid and time.time() - cache.stat().st_mtime <= 30 * 86400:
            return False
    except (ValueError, OSError, TypeError):
        pass
    return True


def attach(proot, requests, seo, videos):
    for req in requests:
        req["outcome"] = outcome(proot, req)
        try:
            manifest_file = sd.file_path(proot, str(req["path"].rsplit("/", 1)[0]) + "/outputs.json", exists=False)
            manifest = sd.load(manifest_file, {})
        except (ValueError, OSError):
            manifest = {}
        if not isinstance(manifest, dict):
            manifest = {}
        target = req.get("target", "") or manifest.get("seo_slug" if req["kind"] == "seo" else "video_job_id", "")
        rows = seo if req["kind"] == "seo" else videos if req["kind"] == "video" else []
        matched = [r for r in rows if target and target in (r.get("id"), r.get("slug"))]
        # Legacy results only bind through an exact artifact path, never title similarity.
        if not matched and req.get("result_path"):
            try:
                content = sd.file_path(proot, req["result_path"]).read_text(encoding="utf-8")[:60000]
                paths = set(re.findall(r"knowledge/[\w./-]+", content))
                matched = [r for r in rows if any(d["path"] in paths for d in r.get("docs", []))
                           or r.get("path", "") + "/script.json" in paths]
            except (OSError, ValueError):
                pass
        if len(matched) == 1:
            req["production"] = {"kind": req["kind"], "id": matched[0]["id"]}
            if req.get("outcome", {}).get("code") == "qa_failed" and req["kind"] == "seo":
                import studio_quality
                doc = studio_quality.latest_seo_document(proot, matched[0].get("slug") or matched[0]["id"])
                current = studio_quality.read(proot, sd.rel(proot, doc)) if doc else None
                if current and current.get("passed"):
                    req["outcome"] = {"state": "waiting_review", "message": "Phiên bản hiện tại đã qua kiểm tra tự động; chờ bạn xem và duyệt."}
