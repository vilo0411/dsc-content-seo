"""Inspect Vietnamese narration with a multimodal model; persist a review transcript."""
import base64
import json
import sys
import subprocess
from pathlib import Path
import requests
from gtts_cloud import _token

sys.stdout.reconfigure(encoding='utf-8')
path=Path(sys.argv[1])
expected=''
if path.suffix=='.json':
    timeline=json.loads(path.read_text(encoding='utf-8'))
    expected=' '.join(line['text'] for line in timeline['lines'])
    root=Path(__file__).resolve().parent
    command=['ffmpeg','-y','-v','error']
    filters=[]
    for i,line in enumerate(timeline['lines']):
        command+=['-i',str(root/line['file'])]
        filters.append(f'[{i}:a]adelay={round(line["start"]*1000)}:all=1[v{i}]')
    filters.append(''.join(f'[v{i}]' for i in range(len(timeline['lines'])))+f'amix=inputs={len(timeline["lines"])}:normalize=0,apad,atrim=0:{timeline["end"]}[out]')
    path=path.with_name('full_narration.wav')
    command+=['-filter_complex',';'.join(filters),'-map','[out]','-ar','48000',str(path)]
    subprocess.run(command,check=True)
token,project=_token()
body={'contents':[{'role':'user','parts':[
 {'inlineData':{'mimeType':'audio/wav','data':base64.b64encode(path.read_bytes()).decode()}},
 {'text':'Transcribe every spoken word in Vietnamese exactly, including repetitions. Return JSON with transcript, repeated_phrases, missing_or_extra_words, pronunciation_issues, non_speech_issues, upbeat_delivery_assessment. Assess the real audio; do not invent problems. Do not infer missing words. Intended script: '+expected}]}],
 'generationConfig':{'temperature':0,'responseMimeType':'application/json'}}
r=requests.post(f'https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/gemini-3-flash-preview:generateContent',
 json=body,headers={'Authorization':f'Bearer {token}','x-goog-user-project':project},timeout=120)
if r.status_code!=200:
    raise SystemExit(f'Audio review HTTP {r.status_code}: {r.text[:500]}')
result=r.json()
text=''.join(p.get('text','') for p in result.get('candidates',[{}])[0].get('content',{}).get('parts',[]))
path.with_suffix('.review.json').write_text(text,encoding='utf-8')
print(text)
