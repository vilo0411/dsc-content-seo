"""Google Cloud Text-to-Speech helper (service account JSON in .env GCP_SA_KEY).

synth(text_chunks, voice, out_mp3) -> list of chunk start times (s), using SSML <mark> timepoints
so captions can highlight chunk by chunk (karaoke).
"""
import base64
import json
import os
import sys
from pathlib import Path

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'scripts' / 'asset_lib.py').exists())  # repo root, wherever this folder lives
sys.path.insert(0, str(ROOT / "scripts"))
from asset_lib import env_key  # noqa: E402

API = "https://texttospeech.googleapis.com/v1beta1"


def _token():
    info = json.loads(env_key("GCP_SA_KEY"))
    cred = service_account.Credentials.from_service_account_info(info, scopes=["https://www.googleapis.com/auth/cloud-platform"])
    cred.refresh(Request())
    return cred.token, info.get("project_id")


def voices(lang="vi-VN"):
    tok, pid = _token()
    r = requests.get(f"{API}/voices", params={"languageCode": lang}, headers={"Authorization": f"Bearer {tok}", "x-goog-user-project": pid}, timeout=30)
    r.raise_for_status()
    return r.json().get("voices", [])


def synth(chunks, voice, out, rate=1.0, pitch=0.0, breaks=None):
    """chunks: list[str]; breaks: dict idx->ms pause after chunk. Returns mark times per chunk."""
    from html import escape
    breaks = breaks or {}
    parts = []
    for i, c in enumerate(chunks):
        parts.append(f'<mark name="c{i}"/>{escape(c)}')
        if i in breaks:
            parts.append(f'<break time="{breaks[i]}ms"/>')
    ssml = "<speak>" + " ".join(parts) + '<mark name="end"/></speak>'
    tok, pid = _token()
    body = {"input": {"ssml": ssml}, "voice": {"languageCode": "vi-VN", "name": voice},
            "audioConfig": {"audioEncoding": "MP3", "speakingRate": rate, "pitch": pitch, "sampleRateHertz": 44100},
            "enableTimePointing": ["SSML_MARK"]}
    r = requests.post(f"{API}/text:synthesize", json=body, headers={"Authorization": f"Bearer {tok}", "x-goog-user-project": pid}, timeout=120)
    if r.status_code != 200:
        raise SystemExit(f"TTS {r.status_code}: {r.text[:300]}")
    j = r.json()
    Path(out).write_bytes(base64.b64decode(j["audioContent"]))
    tp = {m["markName"]: m.get("timeSeconds", 0.0) for m in j.get("timepoints", [])}
    return [tp.get(f"c{i}", 0.0) for i in range(len(chunks))] + [tp.get("end")]


if __name__ == "__main__":
    for v in voices():
        print(v["name"], v.get("ssmlGender"))
