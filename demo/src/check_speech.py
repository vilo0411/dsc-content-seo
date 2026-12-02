"""Inspect generated narration through Google Speech recognition with existing credentials."""
import base64
import json
import sys
from pathlib import Path
import requests
from gtts_cloud import _token

path=Path(sys.argv[1])
token,project=_token()
body={'config':{'encoding':'LINEAR16','sampleRateHertz':48000,'languageCode':'vi-VN','enableWordTimeOffsets':True},
      'audio':{'content':base64.b64encode(path.read_bytes()).decode()}}
r=requests.post('https://speech.googleapis.com/v1/speech:recognize',json=body,
 headers={'Authorization':f'Bearer {token}','x-goog-user-project':project},timeout=120)
if r.status_code!=200:
    raise SystemExit(f'ASR HTTP {r.status_code}: {r.text[:600]}')
data=r.json()
path.with_suffix('.asr.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for result in data.get('results',[]):
    print(result['alternatives'][0]['transcript'])
