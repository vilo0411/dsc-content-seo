"""Generate a short directed Gemini TTS audition with existing GCP credentials."""
import base64
from pathlib import Path
import requests
from gtts_cloud import _token, API

OUT = Path(__file__).resolve().parents[1] / 'voice_samples'
OUT.mkdir(exist_ok=True)
token, project = _token()
text = 'Mới vào chứng khoán? Đừng tự mò! Bắt đầu cùng DSC, có đủ ba thứ này. Học, tập, hỏi: đủ cả! Mở tài khoản chứng khoán DSC ngay!'
prompt = '''Speak Vietnamese as an energetic young female advertising presenter smiling at a friend.
Bright, playful, excited, persuasive, with clear natural Vietnamese tones and varied pitch.
Start with genuine curiosity, then punch "Đừng tự mò!" with confidence.
Stress "ba thứ", give a rhythmic lift to "Học, tập, hỏi", celebrate "đủ cả!".
The final invitation is warm and enthusiastic, with a clear accent on "DSC" and "ngay".
Brisk conversational pace with short deliberate pauses; never flat, robotic, solemn or shouting.
Read only the provided Vietnamese text. Pronounce DSC as the Vietnamese letters đê ét xê.'''
for voice in ('Laomedeia', 'Zephyr'):
    out = OUT / f'v03_{voice.lower()}_dry.wav'
    if out.exists():
        print(f'Using cached {out.name}')
        continue
    body = {'input': {'text': text, 'prompt': prompt},
            'voice': {'languageCode': 'vi-VN', 'name': voice, 'modelName': 'gemini-2.5-flash-tts'},
            'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 48000}}
    response = requests.post(f'{API}/text:synthesize', json=body,
        headers={'Authorization': f'Bearer {token}', 'x-goog-user-project': project}, timeout=120)
    if response.status_code != 200:
        raise SystemExit(f'TTS HTTP {response.status_code}: {response.text[:400]}')
    out.write_bytes(base64.b64decode(response.json()['audioContent']))
    print(f'Created {out.name}', flush=True)
