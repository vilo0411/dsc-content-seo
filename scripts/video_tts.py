"""Provider-neutral narration segments. Google can implement the same synthesize contract later."""
from __future__ import annotations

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


def synthesize(text: str, cache: Path, *, provider: str = "edge", voice: str = "vi-VN-NamMinhNeural",
               language: str = "vi", python: str | None = None) -> dict:
    """Return {file, duration, provider, voice, language, text}; never replace a failed request with silence."""
    if provider not in ("edge", "gtts"):
        raise ValueError(f"TTS provider chưa hỗ trợ: {provider}. Google sẽ được thêm khi có dịch vụ/model và API key.")
    if provider == "gtts":
        voice = "translate-default"
    if not text.strip():
        raise ValueError("Lời đọc trống")
    key = hashlib.sha256(json.dumps([provider, voice, language, text], ensure_ascii=False).encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    file = cache / f"{key}.mp3"
    if not file.exists():
        temporary = file.with_name(f".{key}-{os.getpid()}.mp3")
        try:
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
