"""Provider-neutral narration segments. Google can implement the same synthesize contract later."""
from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def python_path():
    local = Path(__file__).resolve().parents[1] / "scratch/video-runtime/tts-venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return os.environ.get("MKT_VIDEO_PYTHON") or (str(local) if local.exists() else sys.executable)


def probe_duration(file: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(file)],
                       capture_output=True, text=True, check=True, timeout=30)
    value = float(json.loads(r.stdout)["format"]["duration"])
    if value <= 0:
        raise ValueError("File giọng đọc không có thời lượng hợp lệ")
    return value


def _load_gcp_sa_info() -> dict:
    raw = os.environ.get("GCP_SA_KEY", "").strip()
    if not raw:
        env_file = Path(__file__).resolve().parents[1] / ".env"
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8").splitlines():
                s = line.strip()
                if s.startswith("GCP_SA_KEY="):
                    raw = s.split("=", 1)[1].strip()
                    break
    if (raw.startswith('"') and raw.endswith('"')) or (raw.startswith("'") and raw.endswith("'")):
        raw = raw[1:-1]
    if not raw:
        raise RuntimeError("Thiếu GCP_SA_KEY trong env hoặc .env")
    if raw.startswith("{"):
        return json.loads(raw)
    if Path(raw).is_file():
        return json.loads(Path(raw).read_text(encoding="utf-8"))
    return json.loads(base64.b64decode(raw).decode("utf-8"))


def _synthesize_gcp(text: str, voice: str, language: str, out_path: Path) -> None:
    import requests
    from google.auth.transport.requests import Request
    from google.oauth2 import service_account

    info = _load_gcp_sa_info()
    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    creds.refresh(Request())
    lang_code = "vi-VN" if language == "vi" else language
    payload = {
        "input": {"text": text},
        "voice": {"languageCode": lang_code, "name": voice},
        "audioConfig": {"audioEncoding": "MP3"},
    }
    resp = requests.post(
        "https://texttospeech.googleapis.com/v1/text:synthesize",
        headers={"Authorization": f"Bearer {creds.token}", "Content-Type": "application/json"},
        json=payload,
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"GCP TTS lỗi HTTP {resp.status_code}: {resp.text[:500]}")
    audio_b64 = resp.json().get("audioContent", "")
    if not audio_b64:
        raise RuntimeError("GCP TTS không trả về audioContent")
    out_path.write_bytes(base64.b64decode(audio_b64))


def synthesize(text: str, cache: Path, *, provider: str = "edge", voice: str = "vi-VN-NamMinhNeural",
               language: str = "vi", python: str | None = None) -> dict:
    """Return {file, duration, provider, voice, language, text}; never replace a failed request with silence."""
    if provider not in ("edge", "gtts", "gcp"):
        raise ValueError(f"TTS provider chưa hỗ trợ: {provider}.")
    if provider == "gtts":
        voice = "translate-default"
    elif provider == "gcp" and (not voice or voice == "vi-VN-NamMinhNeural"):
        voice = "vi-VN-Neural2-D"
    if not text.strip():
        raise ValueError("Lời đọc trống")
    key = hashlib.sha256(json.dumps([provider, voice, language, text], ensure_ascii=False).encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    file = cache / f"{key}.mp3"
    if not file.exists():
        temporary = file.with_name(f".{key}-{os.getpid()}.mp3")
        try:
            if provider == "gcp":
                _synthesize_gcp(text, voice, language, temporary)
            else:
                for attempt in range(3):
                    if provider == "edge":
                        args = ["-m", "edge_tts", "--voice", voice, "--text", text, "--write-media", str(temporary)]
                    else:
                        args = ["-c", "import sys; from gtts import gTTS; gTTS(sys.argv[1], lang=sys.argv[2], timeout=(10,45)).save(sys.argv[3])",
                                text, language, str(temporary)]
                    r = subprocess.run([python or python_path(), *args], capture_output=True, text=True, timeout=90)
                    if not r.returncode or "NoAudioReceived" not in r.stderr:
                        break
                    temporary.unlink(missing_ok=True)
                    if attempt < 2:
                        time.sleep(attempt + 1)
                if r.returncode or not temporary.exists() or not temporary.stat().st_size:
                    raise RuntimeError(f"TTS {provider} lỗi; kiểm tra mạng và dependency: " + r.stderr[-800:])
            probe_duration(temporary)
            temporary.replace(file)
        finally:
            temporary.unlink(missing_ok=True)
    return dict(file=str(file), duration=probe_duration(file), provider=provider, voice=voice,
                language=language, text=text, cache_key=key)
