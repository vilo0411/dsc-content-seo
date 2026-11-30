#!/usr/bin/env python3
"""Marketing Studio local app. Start: python3 scripts/marketing_studio.py --port 4310.

Serves only loopback; project scripts run in separate processes with MKT_PROJECT.
No CMS/social/Ads publishing endpoints. Agent jobs start only after an explicit UI action.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
from urllib.parse import parse_qs, unquote, urlsplit
import uuid

import studio_data as sd
import studio_connections as connections
import studio_production as production

STATIC = Path(__file__).resolve().parents[1] / "studio"
ACTIONS = {"create_request", "save_channel", "schedule", "run_agent", "refresh", "qa", "create_campaign",
           "render_creative", "init_creative", "approve_creative", "prepare_video", "render_video", "qa_video",
           "approve_video", "save_document", "approve_seo", "start_video_studio", "audit_links", "suggest_links", "verify_link_plan",
           "update_request", "trash", "restore", "request_changes", "update_plan", "create_plan_request", "export_html", "revise_video", "create_document", "save_serp_connection", "add_annotation", "update_annotation", "revise_annotations"}
FAST = {"create_request", "save_channel", "schedule", "update_request", "trash", "restore", "request_changes", "update_plan", "create_plan_request", "create_document", "save_serp_connection", "add_annotation", "update_annotation"}
FILE_TYPES = {".md", ".json", ".html", ".css", ".js", ".mjs", ".svg", ".png", ".jpg", ".jpeg", ".webp",
              ".mp4", ".mp3", ".wav", ".woff", ".woff2", ".ttf", ".txt", ".csv", ".zip"}


class App:
    def __init__(self, root=sd.ROOT, runner=None):
        self.root = Path(root).resolve()
        self.token = secrets.token_urlsafe(32)
        self.runner = runner
        self.pool = ThreadPoolExecutor(max_workers=3, thread_name_prefix="studio")
        self.lock = threading.RLock()
        self.project_locks = {}
        self.processes = {}
        self.cache = {}

    def bootstrap(self):
        active_file = self.root / ".active-project"
        active = os.environ.get("MKT_PROJECT") or (active_file.read_text().strip() if active_file.exists() else "")
        projects = []
        for p in sorted((self.root / "projects").glob("*/project.json")):
            try:
                cfg = sd.load(p)
                projects.append({"id": p.parent.name, "name": cfg.get("name", p.parent.name), "brand": cfg.get("brand", ""),
                                 "host": cfg.get("host", ""), "industry": cfg.get("industry", "")})
            except (ValueError, OSError):
                continue
        import shutil
        return dict(token=self.token, active_project=active, projects=projects, platforms=sd.PLATFORMS,
                    kinds=sd.KINDS, capabilities={"codex": bool(shutil.which("codex")),
                    "video": (self.root / "scratch/video-runtime/lumreels/engine/render.mjs").exists()},
                    mode="local", publishing="manual")

    def worker(self, project, action, data, *, task=None):
        proot = sd.project(project, self.root)
        if self.runner:
            return self.runner(project, action, data)
        env = {**connections.environment(proot, self.root), "MKT_PROJECT": project, "PYTHONIOENCODING": "utf-8"}
        args = [sys.executable, str(self.root / "scripts/studio_worker.py")]
        payload = json.dumps({"action": action, "data": data}, ensure_ascii=False)
        if task:
            proot = sd.project(project, self.root)
            log = proot / "cache/studio/tasks" / (task + ".log")
            with log.open("w", encoding="utf-8") as stream:
                proc = subprocess.Popen(args, cwd=self.root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=stream, text=True, encoding="utf-8", start_new_session=os.name != "nt")
                with self.lock: self.processes[(project, task)] = proc
                try:
                    stdout, _ = proc.communicate(payload, timeout=2700)
                except subprocess.TimeoutExpired:
                    self.terminate(proc)
                    raise sd.StudioError("Tác vụ quá 45 phút; đã dừng tiến trình")
                finally:
                    with self.lock: self.processes.pop((project, task), None)
        else:
            r = subprocess.run(args, input=payload, env=env, cwd=self.root, capture_output=True,
                               text=True, encoding="utf-8", timeout=90)
            stdout = r.stdout
        try:
            result = json.loads(stdout)
        except ValueError:
            raise sd.StudioError("Worker chưa trả kết quả hợp lệ: " + stdout[-800:])
        if not result.get("ok"):
            raise sd.StudioError(result.get("error", "Worker lỗi"))
        return result["result"]

    @staticmethod
    def terminate(proc):
        if proc.poll() is not None: return
        try:
            if os.name == "nt": proc.terminate()
            else: os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass

    def snapshot(self, project):
        with self.lock:
            old = self.cache.get(project)
            if old and time.monotonic() - old[0] < 5:
                return old[1]
        value = self.worker(project, "snapshot", {})
        value["connections"] = {"serp": connections.status(sd.project(project, self.root), self.root)}
        with self.lock: self.cache[project] = (time.monotonic(), value)
        return value

    def task_file(self, project, tid):
        if not re.fullmatch(r"op-[a-f0-9]{16}", tid):
            raise sd.StudioError("Task ID không hợp lệ")
        return sd.project(project, self.root) / "cache/studio/tasks" / (tid + ".json")

    def tasks(self, project):
        proot = sd.project(project, self.root)
        rows = []
        for file in sorted((proot / "cache/studio/tasks").glob("op-*.json"), reverse=True):
            row = sd.load(file)
            if not row: continue
            if row.get("status") == "done" and row.get("action") == "run_agent" and row.get("request_id") and not row.get("result", {}).get("outcome"):
                try:
                    _, req = sd.request_by_id(proot, row["request_id"])
                    report = production.outcome(proot, req)
                    if report.get("state") == "blocked":
                        row.update(status="blocked", result={**row.get("result", {}), "blocked": True, "outcome": report, "message": report["message"]})
                        sd.save(file, row)
                except (ValueError, OSError):
                    pass
            if row.get("status") in ("running", "queued") and row.get("owner_pid") != os.getpid():
                try: os.kill(row.get("owner_pid", -1), 0)
                except (ProcessLookupError, TypeError, ValueError):
                    row.update(status="failed", error="Phiên Studio trước đã dừng; xem kết quả trước khi chạy lại", finished=sd.now())
                    sd.save(file, row)
                    if row.get("action") == "revise_annotations":
                        import studio_annotations
                        with sd.data_lock(proot): studio_annotations.release_cancelled(proot, row.get("annotation_ids", []))
                except PermissionError: pass
            log = file.with_suffix(".log")
            if log.exists():
                with log.open("rb") as f:
                    f.seek(max(0, log.stat().st_size - 7000)); row["log"] = f.read().decode("utf-8", "replace")
            rows.append(row)
        return sorted(rows, key=lambda r: (r["created"], r.get("finished", r.get("started", ""))), reverse=True)[:40]

    def enqueue(self, project, action, data):
        if action not in ACTIONS:
            raise sd.StudioError("Thao tác chưa hỗ trợ")
        sd.project(project, self.root)
        with self.lock:
            self.cache.pop(project, None)
        if action in FAST:
            # Connection credentials never enter task files, fingerprints or worker logs.
            result = connections.save(sd.project(project, self.root), data) if action == "save_serp_connection" else self.worker(project, action, data)
            with self.lock: self.cache.pop(project, None)
            return {"result": result}
        fingerprint = hashlib.sha256(json.dumps([action, data], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        with self.lock:
            for old in self.tasks(project):
                if old.get("fingerprint") == fingerprint and old["status"] in ("queued", "running"):
                    return {"task": old, "duplicate": True}
            tid = "op-" + uuid.uuid4().hex[:16]
            row = dict(id=tid, project=project, action=action, status="queued", created=datetime.now().astimezone().isoformat(timespec="microseconds"),
                       fingerprint=fingerprint, owner_pid=os.getpid(), request_id=data.get("request_id", ""),
                       context={k: data[k] for k in ("path", "ref", "subject_kind", "subject_id") if isinstance(data.get(k), str)})
            if action == "revise_annotations" and isinstance(data.get("annotation_ids"), list):
                row["annotation_ids"] = [v for v in data["annotation_ids"] if isinstance(v, str)][:50]
            sd.save(self.task_file(project, tid), row)
            self.project_locks.setdefault(project, threading.Lock())
            self.pool.submit(self.execute, project, tid, action, data)
        return {"task": row}

    def execute(self, project, tid, action, data):
        with self.project_locks[project]:
            file = self.task_file(project, tid)
            row = sd.load(file)
            if row["status"] == "cancelled": return
            row.update(status="running", started=sd.now()); sd.save(file, row)
            try:
                result = self.worker(project, action, data, task=tid)
                qa_failed = isinstance(result, dict) and (result.get("passed") is False or isinstance(result.get("qa"), dict) and result["qa"].get("passed") is False)
                row.update(status="blocked" if isinstance(result, dict) and result.get("blocked") else "qa-failed" if qa_failed else "done", result=result)
            except Exception as e:
                row.update(status="failed", error=str(e))
            with self.lock:
                if sd.load(file).get("status") == "cancelled": row["status"] = "cancelled"
                row["finished"] = sd.now(); sd.save(file, row); self.cache.pop(project, None)

    def cancel(self, project, tid):
        with self.lock:
            file = self.task_file(project, tid)
            row = sd.load(file)
            if not row: raise sd.StudioError("Không tìm thấy task")
            if row["status"] not in ("running", "queued"): return row
            row.update(status="cancelled", finished=sd.now()); sd.save(file, row)
            proc = self.processes.get((project, tid))
            if proc: self.terminate(proc)
            if row.get("action") == "revise_annotations":
                import studio_annotations
                proot = sd.project(project, self.root)
                with sd.data_lock(proot):
                    studio_annotations.release_cancelled(proot, row.get("annotation_ids", []))
            if row.get("request_id"):
                proot = sd.project(project, self.root)
                request_file, req = sd.request_by_id(proot, row["request_id"])
                req.update(status="Đã dừng lượt agent", updated=sd.now()); sd.save(request_file, req)
        return row


class Handler(BaseHTTPRequestHandler):
    server_version = "MarketingStudio/1"

    @property
    def app(self): return self.server.app

    def log_message(self, fmt, *args):
        if args and str(args[1:2]) != "('200',)":
            pass

    def host_ok(self):
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False, allow_nan=False).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def serve_file(self, file, *, project_file=False):
        if not file.is_file() or file.suffix.lower() not in FILE_TYPES:
            raise sd.StudioError("File không được hỗ trợ")
        size = file.stat().st_size
        start, end = 0, size - 1
        range_header = self.headers.get("Range")
        if range_header:
            m = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header)
            if not m or not any(m.groups()):
                self.send_error(416); return
            if m[1]:
                start = int(m[1]); end = min(int(m[2]), end) if m[2] else end
            else:
                start = max(0, size - int(m[2]))
            if start > end or start >= size:
                self.send_response(416); self.send_header("Content-Range", f"bytes */{size}"); self.end_headers(); return
        self.send_response(206 if range_header else 200)
        mime = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        if file.suffix in (".js", ".mjs"): mime = "text/javascript"
        self.send_header("Content-Type", mime + ("; charset=utf-8" if mime.startswith("text/") else ""))
        self.send_header("X-Content-Type-Options", "nosniff"); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache"); self.send_header("Content-Length", str(max(0, end-start+1)))
        if range_header: self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        if project_file:
            self.send_header("Content-Security-Policy", "default-src 'self' data: blob:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'none'; frame-ancestors 'self'")
            if file.suffix in (".ttf", ".woff", ".woff2"): self.send_header("Access-Control-Allow-Origin", "*")
        else:
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; frame-src 'self' blob:; connect-src 'self'; object-src 'none'")
        self.end_headers()
        with file.open("rb") as stream:
            stream.seek(start); remaining = end-start+1
            while remaining > 0:
                chunk = stream.read(min(65536, remaining))
                if not chunk: break
                self.wfile.write(chunk); remaining -= len(chunk)

    def do_GET(self):
        try:
            if not self.host_ok(): self.json({"error": "Host không hợp lệ"}, 403); return
            u = urlsplit(self.path); path = unquote(u.path); query = parse_qs(u.query)
            if path == "/api/bootstrap": self.json(self.app.bootstrap()); return
            m = re.fullmatch(r"/api/projects/([a-z0-9-]+)/([a-z-]+)", path)
            if m:
                p, what = m.groups(); proot = sd.project(p, self.app.root)
                if what == "snapshot": self.json(self.app.snapshot(p)); return
                if what == "tasks": self.json({"tasks": self.app.tasks(p)}); return
                if what == "file-info":
                    file = sd.file_path(proot, query.get("path", [""])[0])
                    self.json({"path": sd.rel(proot, file), "hash": sd.review_hash(proot, file), "size": file.stat().st_size}); return
                if what == "document":
                    file = sd.file_path(proot, query.get("path", [""])[0])
                    if file.suffix not in (".md", ".json", ".txt", ".csv") or file.stat().st_size > 1000000:
                        raise sd.StudioError("Tài liệu quá lớn hoặc cần mở bằng trình xem")
                    import studio_annotations
                    import studio_quality
                    channel = "landing" if "/landing/" in str(file) else "meta-ad" if "/ads/" in str(file) else "facebook"
                    content = file.read_text(encoding="utf-8-sig")
                    self.json({"path": sd.rel(proot, file), "content": content,
                               "frontmatter": sd.frontmatter(content) if file.suffix == ".md" else None,
                               "hash": sd.sha(file), "editable": sd.editable(proot, file),
                               "annotations": studio_annotations.for_document(proot, sd.rel(proot, file)),
                               "quality": studio_quality.read(proot, sd.rel(proot, file), channel)}); return
                raise sd.StudioError("API chưa hỗ trợ")
            if path.startswith("/files/"):
                parts = path.split("/", 3)
                if len(parts) != 4: raise sd.StudioError("Đường dẫn file không hợp lệ")
                proot = sd.project(parts[2], self.app.root)
                self.serve_file(sd.file_path(proot, parts[3]), project_file=True); return
            asset = "index.html" if path in ("/", "/index.html") else path.lstrip("/")
            file = (STATIC / asset).resolve()
            if not file.is_relative_to(STATIC.resolve()): raise sd.StudioError("Đường dẫn không hợp lệ")
            self.serve_file(file)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (ValueError, OSError, KeyError, subprocess.SubprocessError) as e:
            self.json({"error": str(e)}, 400)

    def do_POST(self):
        try:
            port = self.server.server_address[1]
            origin = self.headers.get("Origin")
            if not self.host_ok() or origin not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}") or not secrets.compare_digest(self.headers.get("X-Studio-Token", ""), self.app.token):
                self.json({"error": "Yêu cầu không hợp lệ. Mở lại Studio trên localhost."}, 403); return
            if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                raise sd.StudioError("Cần JSON")
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1100000: raise sd.StudioError("Request vượt giới hạn")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict): raise sd.StudioError("Request phải là object")
            path = urlsplit(self.path).path
            m = re.fullmatch(r"/api/projects/([a-z0-9-]+)/actions", path)
            if m:
                if not isinstance(payload.get("data", {}), dict): raise sd.StudioError("data phải là object")
                self.json(self.app.enqueue(m[1], payload.get("action"), payload.get("data", {}))); return
            m = re.fullmatch(r"/api/projects/([a-z0-9-]+)/tasks/(op-[a-f0-9]{16})/cancel", path)
            if m: self.json(self.app.cancel(*m.groups())); return
            raise sd.StudioError("API chưa hỗ trợ")
        except (ValueError, OSError, KeyError, subprocess.SubprocessError) as e:
            self.json({"error": str(e)}, 400)


def make_server(port=4310, app=None):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.app = app or App()
    server.daemon_threads = True
    return server


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("--port", type=int, default=4310)
    a = ap.parse_args()
    server = make_server(a.port)
    print(f"Marketing Studio: http://127.0.0.1:{server.server_address[1]}", flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        server.shutdown(); server.server_close(); server.app.pool.shutdown(wait=False, cancel_futures=True)
