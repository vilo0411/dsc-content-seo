"""Store automatic check results against the exact document hash."""
import hashlib
import re
import time

import studio_data as sd


def key(proot, path, channel):
    file = sd.file_path(proot, path)
    digest = hashlib.sha256((path + "\0" + sd.sha(file) + "\0" + channel).encode()).hexdigest()
    target = (proot / "cache/studio/quality" / (digest + ".json")).resolve()
    if not target.is_relative_to(proot.resolve()):
        raise sd.StudioError("Kết quả kiểm tra vượt phạm vi project")
    return file, target


def read(proot, path, channel="facebook"):
    file, target = key(proot, path, channel)
    try:
        value = sd.load(target, None)
    except (ValueError, OSError):
        return None
    if isinstance(value, dict) and value.get("hash") == sd.sha(file) and value.get("path") == path and time.time() - value.get("checked_epoch", 0) < 3600:
        return value
    return None


def save(proot, path, channel, result, expected_hash):
    file, target = key(proot, path, channel)
    if sd.sha(file) != expected_hash:
        raise sd.StudioError("Nội dung đổi trong lúc kiểm tra. Cần kiểm tra bản mới.")
    value = {**result, "path": path, "hash": expected_hash, "checked_at": sd.now(), "checked_epoch": time.time()}
    sd.save(target, value)
    return value


def latest_seo_document(proot, slug):
    if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,119}", slug):
        return None
    candidates = []
    for folder, prefixes in (("1-outlines", ("", "Outline-")), ("2-drafts", ("Draft-", "Optimize-"))):
        for prefix in prefixes:
            file = sd.file_path(proot, f"knowledge/3-seo/content/{folder}/{prefix}{slug}.md", exists=False)
            if file.is_file():
                candidates.append(file)
    return max(candidates, key=lambda f: f.stat().st_mtime) if candidates else None
