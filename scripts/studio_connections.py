"""Local SERP connection settings. Public responses never contain credentials."""
import json
import os
import shlex
import ssl
import uuid

import studio_data as sd

KEYS = ("DATAFORSEO_LOGIN", "DATAFORSEO_PASSWORD")


def settings_file(proot):
    file = (proot / "cache/studio/connections.json").resolve()
    if not file.is_relative_to(proot.resolve()):
        raise sd.StudioError("Cấu hình kết nối vượt phạm vi project")
    return file


def environment(proot, root, base=None):
    env = dict(os.environ if base is None else base)
    # Parse values as data, never source a shell file or execute substitutions.
    dotfile = root / ".env"
    if dotfile.is_file():
        for line in dotfile.read_text(encoding="utf-8-sig").splitlines():
            key, sep, value = line.removeprefix("export ").partition("=")
            key = key.strip()
            if sep and key in KEYS and not env.get(key):
                try:
                    parts = shlex.split(value, comments=True)
                    if len(parts) == 1:
                        env[key] = parts[0]
                except ValueError:
                    pass
    saved = sd.load(settings_file(proot), {})
    if isinstance(saved, dict):
        for key in KEYS:
            if isinstance(saved.get(key), str) and saved[key]:
                env[key] = saved[key]
    # Python.org macOS installs can lack their default CA bundle. Use trusted
    # Mozilla roots when available, preserving any explicitly configured trust.
    if not env.get("SSL_CERT_FILE") and not env.get("SSL_CERT_DIR") and not ssl.get_default_verify_paths().cafile:
        try:
            import certifi
            env["SSL_CERT_FILE"] = certifi.where()
        except ImportError:
            pass
    return env


def status(proot, root, base=None):
    env = environment(proot, root, base)
    return {"configured": all(env.get(k) for k in KEYS),
            "missing": [k for k in KEYS if not env.get(k)], "provider": "DataForSEO"}


def save(proot, data):
    values = {}
    for field, key in (("login", KEYS[0]), ("password", KEYS[1])):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip() or len(value) > 1000 or any(c in value for c in "\n\r\x00"):
            raise sd.StudioError("Nhập đủ API login và API password của DataForSEO")
        values[key] = value
    file = settings_file(proot)
    file.parent.mkdir(parents=True, exist_ok=True)
    temporary = file.with_name("connections-" + uuid.uuid4().hex + ".tmp")
    try:
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(values, stream, ensure_ascii=False)
        os.replace(temporary, file)
    finally:
        temporary.unlink(missing_ok=True)
    return {"configured": True, "provider": "DataForSEO", "message": "Đã lưu kết nối cho project này. Chưa kiểm tra xác thực với nhà cung cấp."}
