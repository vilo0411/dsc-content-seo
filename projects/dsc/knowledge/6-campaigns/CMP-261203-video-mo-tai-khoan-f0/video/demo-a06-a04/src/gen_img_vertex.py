"""Generate one illustration with Gemini image on Vertex (same GCP_SA_KEY as TTS).

  python3 src/gen_img_vertex.py <out.png> "<prompt>" [ref.png ...]
Used for the A06 student version bake-off (option C: AI-generated character). Output is a draft asset, not brand-verified.
"""
import base64
import sys
from pathlib import Path

import requests
from gtts_cloud import _token

MODEL = 'gemini-2.5-flash-image'


def gen(out, prompt, refs=(), aspect='1:1'):
    token, project = _token()
    parts = [{'inlineData': {'mimeType': 'image/png', 'data': base64.b64encode(Path(r).read_bytes()).decode()}} for r in refs]
    parts.append({'text': prompt})
    body = {'contents': [{'role': 'user', 'parts': parts}],
            'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': aspect}}}
    import time
    for attempt in range(6):   # 429 RESOURCE_EXHAUSTED: back off and retry
        r = requests.post(f'https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/{MODEL}:generateContent',
                          json=body, headers={'Authorization': f'Bearer {token}', 'x-goog-user-project': project}, timeout=180)
        if r.status_code != 429:
            break
        time.sleep(15 * (attempt + 1))
    if r.status_code != 200:
        raise SystemExit(f'HTTP {r.status_code}: {r.text[:400]}')
    for p in r.json()['candidates'][0]['content']['parts']:
        if 'inlineData' in p:
            Path(out).write_bytes(base64.b64decode(p['inlineData']['data']))
            return out
    raise SystemExit('no image in response')


if __name__ == '__main__':
    print(gen(sys.argv[1], sys.argv[2], sys.argv[3:]))
