"""Synthesize approved Laomedeia A06 narration and the revised A04 transition sample."""
import base64
import json
import subprocess
from pathlib import Path
import requests
from gtts_cloud import _token, API

ROOT = Path(__file__).resolve().parent
PROMPT = '''Speak Vietnamese as an energetic young female advertising presenter smiling at a friend.
Bright, playful, excited and persuasive with natural Vietnamese tones and varied pitch.
Brisk conversational pace, short deliberate pauses, never flat, robotic, solemn or shouting.
Make the hook curious and punchy; explain the benefits warmly with genuine excitement.
Give key benefits a confident accent, and make the final invitation upbeat and inviting.
Read only the Vietnamese text. Pronounce DSC as the Vietnamese letters đê ét xê.'''

def synth(text, path, direction=''):
    if path.exists():
        return
    token, project = _token()
    response = requests.post(f'{API}/text:synthesize', json={
        'input': {'text': text, 'prompt': PROMPT + '\n' + direction},
        'voice': {'languageCode': 'vi-VN', 'name': 'Laomedeia', 'modelName': 'gemini-2.5-flash-tts'},
        'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 48000}},
        headers={'Authorization': f'Bearer {token}', 'x-goog-user-project': project}, timeout=120)
    if response.status_code != 200:
        raise SystemExit(f'TTS HTTP {response.status_code}: {response.text[:300]}')
    path.write_bytes(base64.b64decode(response.json()['audioContent']))

def duration(path):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))

if __name__ == '__main__':
    sample = ROOT.parent / 'voice_samples' / 'v03_a04_transition.wav'
    synth('Bắt đầu dễ hơn cùng DSC!', sample,
          'Sound reassuring and inviting. Emphasize dễ hơn with a smiling pitch lift; finish DSC confidently.')
    print('A04 transition sample ready', flush=True)
    config = json.loads((ROOT / 'vo_a06s.json').read_text(encoding='utf-8'))
    folder = ROOT / 'audio' / 'vo_a06v3'
    folder.mkdir(exist_ok=True)
    cursor, lines = .15, []
    for line in config['lines']:
        path = folder / f"{line['id']}.wav"
        synth(line['text'], path)
        seconds = duration(path)
        lines.append({'id':line['id'], 'start':round(cursor,3), 'dur':round(seconds,3),
                      'text':line['text'], 'file':str(path.relative_to(ROOT))})
        cursor += seconds + line.get('gap', .35)
        print(f"{line['id']}: {seconds:.2f}s", flush=True)
    data={'voice':'Laomedeia','model':'gemini-2.5-flash-tts','lines':lines,'end':round(cursor,3)}
    (folder/'timeline.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    (folder/'timeline.js').write_text('window.VO='+json.dumps(data,ensure_ascii=False)+';',encoding='utf-8')
    print(f'A06 ready: {cursor:.2f}s',flush=True)
