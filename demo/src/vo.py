"""Synthesize voice-over lines per scene with Google Cloud TTS (Chirp3-HD), one request per line,
so each line's exact duration is known and can be placed on the video timeline.

Usage: python demo/src/vo.py <script.json> [--voice vi-VN-Chirp3-HD-Leda] [--rate 1.0]
script.json: {"lines": [{"id": "l1", "start": 0.2, "max": 2.7, "text": "..."}], "voice": "...", "rate": 1.05}
Writes audio/<name>/<id>.wav + timeline.json (start, dur, text).
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from gtts_cloud import _token, API  # noqa: E402


def tts(text, voice, rate, out):
    tok, pid = _token()
    body = {"input": {"text": text}, "voice": {"languageCode": "vi-VN", "name": voice},
            "audioConfig": {"audioEncoding": "LINEAR16", "speakingRate": rate, "sampleRateHertz": 48000}}
    r = requests.post(f"{API}/text:synthesize", json=body, headers={"Authorization": f"Bearer {tok}", "x-goog-user-project": pid}, timeout=120)
    if r.status_code != 200:
        raise SystemExit(f"TTS {r.status_code}: {r.text[:300]}")
    Path(out).write_bytes(base64.b64decode(r.json()["audioContent"]))


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode().strip())


if __name__ == "__main__":
    a = sys.argv[1:]
    sp = Path(a[0]); cfg = json.loads(sp.read_text(encoding="utf-8"))
    voice = a[a.index("--voice") + 1] if "--voice" in a else cfg.get("voice", "vi-VN-Chirp3-HD-Leda")
    rate = float(a[a.index("--rate") + 1]) if "--rate" in a else cfg.get("rate", 1.0)
    outd = sp.parent / "audio" / sp.stem; outd.mkdir(parents=True, exist_ok=True)
    tl = []
    cursor = cfg.get("first", 0.15)
    for ln in cfg["lines"]:
        f = outd / f"{ln['id']}.wav"
        tts(ln["text"], voice, ln.get("rate", rate), f)
        d = dur(f)
        start = ln.get("start", cursor)  # auto-sequence: previous end + gap
        cursor = start + d + ln.get("gap", cfg.get("gap", 0.35))
        flag = "  ⚠ dài hơn khung" if "max" in ln and d > ln["max"] else ""
        print(f"{ln['id']}: start {start:.2f}  dur {d:.2f}s{flag}  | {ln['text']}")
        tl.append({"id": ln["id"], "start": round(start, 3), "dur": round(d, 3), "text": ln["text"], "file": str(f.relative_to(sp.parent))})
    data = {"voice": voice, "rate": rate, "lines": tl, "end": round(cursor, 3)}
    (outd / "timeline.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    (outd / "timeline.js").write_text("window.VO=" + json.dumps(data, ensure_ascii=False) + ";", encoding="utf-8")
    print("end", round(cursor, 2))
