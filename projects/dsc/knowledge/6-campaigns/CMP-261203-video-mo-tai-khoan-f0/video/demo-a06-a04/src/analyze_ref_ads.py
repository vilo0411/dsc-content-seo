"""Break down reference ads (audio + edit structure) with Vertex Gemini, then measure music-vs-voice levels.

  python3 src/analyze_ref_ads.py <video.mp4> [...]   -> assets/ref_analysis/<name>.json
Model output is an assisted breakdown (timestamps approximate), not ground truth; levels are measured with FFmpeg.
"""
import base64
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import requests
from gtts_cloud import _token

OUT = Path(__file__).resolve().parents[1] / 'assets/ref_analysis'
PROMPT = '''You are an ad sound designer. Analyse this short ad (Vietnamese securities brokerage). Return JSON only:
{"has_voiceover": bool,
 "voice": {"gender": str, "style": str, "pace": "slow|normal|fast"} | null,
 "speech": [{"start": s, "end": s, "text": "exact Vietnamese words"}]   // one entry per phrase; split at every audible pause
 "list_delivery": str   // if the script enumerates items: how items are separated (pause lengths, music hits, SFX), else ""
 "music": {"present": bool, "genre": str, "mood": str, "approx_bpm": number, "key_mode": "major|minor|unclear",
           "changes": [{"t": s, "what": str}],   // drops, stops, filter sweeps, new section, music cuts; [] if one steady loop
           "level_vs_voice": str},                 // e.g. "far under voice", "close to voice"
 "sfx": [{"t": s, "what": str}],
 "scene_cuts": [s, ...],
 "structure": str,     // hook / problem / solution / CTA with times
 "what_makes_audio_work": str}   // max 40 words
Be precise with timestamps (seconds, 1 decimal). Do not invent elements you cannot hear.'''


def ask(path):
    token, project = _token()
    body = {'contents': [{'role': 'user', 'parts': [
        {'inlineData': {'mimeType': 'video/mp4', 'data': base64.b64encode(Path(path).read_bytes()).decode()}},
        {'text': PROMPT}]}], 'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    r = requests.post(f'https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/'
                      'gemini-3-flash-preview:generateContent', json=body,
                      headers={'Authorization': f'Bearer {token}', 'x-goog-user-project': project}, timeout=300)
    r.raise_for_status()
    return json.loads(''.join(p.get('text', '') for p in r.json()['candidates'][0]['content']['parts']))


def levels(path, speech):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    sr = 16000
    mask = np.zeros(len(x), bool)
    for s in speech:
        mask[int(s['start'] * sr):int(s['end'] * sr)] = True
    db = lambda v: float(20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-9)) if len(v) else None
    # gaps: only stretches >= 0.25 s with no speech (music/SFX alone)
    gaps = []
    edges = np.flatnonzero(np.diff(np.concatenate([[1], mask.astype(int), [1]])))
    for a, b in zip(edges[::2], edges[1::2]):
        if (b - a) / sr >= .25:
            gaps.append(x[a:b])
    pauses = [round(b['start'] - a['end'], 2) for a, b in zip(speech, speech[1:])]
    words = sum(len(re.findall(r'\w+', s['text'])) for s in speech)
    talk = sum(s['end'] - s['start'] for s in speech)
    return {'speech_db': db(x[mask]), 'gap_db': db(np.concatenate(gaps)) if gaps else None,
            'pauses_s': pauses, 'syllables_per_s_while_talking': round(words / talk, 2) if talk else None}


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for p in sys.argv[1:]:
        res = ask(p)
        res['measured'] = levels(p, res.get('speech') or [])
        (OUT / (Path(p).stem + '.json')).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding='utf-8')
        print(Path(p).stem, 'ok', flush=True)
