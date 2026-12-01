"""Claude Code PreCompact hook: save an automatic handoff, then steer the compaction summary.

stdout of a PreCompact hook (exit 0) becomes extra instructions for the summary, so the facts the
workspace needs to resume (project, article slug, gate, files, user decisions) survive compaction.
After compaction the SessionStart hook (source=compact) prints session_brief, which includes the handoff.
Never blocks compaction.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.stdin.read()
    except Exception:
        pass
    try:
        subprocess.run([sys.executable, str(ROOT / "scripts/handoff.py"), "save", "--auto"], cwd=ROOT,
                       capture_output=True, timeout=20)
    except Exception:
        pass
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        from _common import PROJECT
    except Exception:
        PROJECT = "?"
    print(f"""Workspace marketing — bản tóm tắt BẮT BUỘC giữ nguyên văn:
- Project active: {PROJECT}. Không lẫn với project khác.
- Mỗi bài / job đang làm: slug, trạng thái registry, gate hiện tại (Gate 1 outline / Gate 2 draft / proposal), bước kế tiếp.
- Đường dẫn đầy đủ mọi file đã tạo / sửa và lệnh QA cuối cùng + kết quả (PASS/FAIL, điểm).
- Mọi yêu cầu sửa và quyết định của user (nguyên văn nếu ngắn), việc user đã duyệt / chưa duyệt.
- Rule hoặc context đã đọc thì chỉ ghi tên file, không chép nội dung.
Sau khi tóm tắt: chạy `python scripts/handoff.py show` trước khi làm tiếp.""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
