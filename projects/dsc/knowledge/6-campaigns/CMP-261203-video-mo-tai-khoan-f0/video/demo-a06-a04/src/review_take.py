"""Model-assisted QA of one TTS take (Vertex Gemini): transcript, how 'DSC' is pronounced, extra/missing words, pace, mannerism.

  python3 src/review_take.py <take.wav> "<intended text>"   -> prints JSON, writes <take>.review.json
Model QA only: it supports, but does not replace, a human listen.
"""
import base64
import sys
from pathlib import Path

import requests
from gtts_cloud import _token

PROMPT = ('Transcribe every spoken word in Vietnamese exactly, including repetitions and anything not in the script. '
          'Return JSON: transcript; brand_pronunciation (write phonetically, in Vietnamese syllables, exactly how the brand '
          'in the script written as "Đi-ét-si" (DSC) was spoken each time, e.g. "đi ét si" or "đê ét xê"); extra_or_repeated; '
          'missing_words; pace ("slow" | "normal" | "fast"); mannered (true if drawling, sing-song, cutesy or theatrical); '
          'notes (max 20 words). Assess the real audio; do not invent problems. Intended script: ')


def review(path, text):
    token, project = _token()
    body = {'contents': [{'role': 'user', 'parts': [
        {'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(Path(path).read_bytes()).decode()}},
        {'text': PROMPT + text}]}], 'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    r = requests.post(f'https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/'
                      'gemini-3-flash-preview:generateContent', json=body,
                      headers={'Authorization': f'Bearer {token}', 'x-goog-user-project': project}, timeout=120)
    if r.status_code != 200:
        raise SystemExit(f'Review HTTP {r.status_code}: {r.text[:300]}')
    out = ''.join(p.get('text', '') for p in r.json()['candidates'][0]['content']['parts'])
    Path(path).with_suffix('.review.json').write_text(out, encoding='utf-8')
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(review(sys.argv[1], sys.argv[2]))
