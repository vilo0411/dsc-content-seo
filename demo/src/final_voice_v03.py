"""Build paced Laomedeia scene takes with bounded retries and cached valid outputs."""
import base64
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests
from gtts_cloud import _token, API

ROOT=Path(__file__).resolve().parent
PROMPT='Read the provided Vietnamese text exactly ONCE. Bright, upbeat, smiling young female ad presenter; lively pitch and emphasis, brisk pace, natural Vietnamese. Do not repeat, add words, explain or speak directions. DSC is pronounced đê ét xê.'

def duration(path):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))

def generate(concept):
    cfg=json.loads((ROOT/f'vo_{concept}s.json').read_text(encoding='utf-8'))
    old=json.loads((ROOT/f'audio/vo_{concept}s/timeline.json').read_text(encoding='utf-8'))
    folder=ROOT/'audio'/f'vo_{concept}_finalv3'
    folder.mkdir(exist_ok=True)
    cursor,lines=.15,[]
    for index,line in enumerate(cfg['lines']):
        text='Bắt đầu dễ hơn cùng DSC!' if concept=='a04' and line['id']=='l2' else line['text']
        target=folder/f"{line['id']}.wav"
        maxdur=max(3.4, old['lines'][index]['dur']*1.55)
        if concept=='a04' and line['id']=='l2': maxdur=3.5
        if not target.exists():
            for attempt in range(2):
                token,project=_token()
                prompt=PROMPT if attempt==0 else 'Read this text once, briskly and enthusiastically in Vietnamese. No repetition or extra speech.'
                response=requests.post(f'{API}/text:synthesize',json={
                    'input':{'text':text,'prompt':prompt},
                    'voice':{'languageCode':'vi-VN','name':'Laomedeia','modelName':'gemini-2.5-flash-tts'},
                    'audioConfig':{'audioEncoding':'LINEAR16','sampleRateHertz':48000}},
                    headers={'Authorization':f'Bearer {token}','x-goog-user-project':project},timeout=120)
                if response.status_code!=200:
                    raise RuntimeError(f'TTS HTTP {response.status_code}: {response.text[:200]}')
                take=folder/f"{line['id']}_take{attempt+1}.wav"
                take.write_bytes(base64.b64decode(response.json()['audioContent']))
                clean=folder/f"{line['id']}_trim{attempt+1}.wav"
                subprocess.run(['ffmpeg','-y','-v','error','-i',str(take),'-af',
                    'silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_duration=0.08:start_threshold=-45dB,areverse',str(clean)],check=True)
                seconds=duration(clean)
                print(f'{concept} {line["id"]} take {attempt+1}: {seconds:.2f}s (limit {maxdur:.2f})',flush=True)
                if .6<seconds<=maxdur:
                    target.write_bytes(clean.read_bytes())
                    break
            else:
                raise RuntimeError(f'{concept} {line["id"]}: no take passed pacing QA')
        seconds=duration(target)
        lines.append({'id':line['id'],'text':text,'start':round(cursor,3),'dur':round(seconds,3),'file':str(target.relative_to(ROOT))})
        cursor+=seconds+(.22 if index<6 else 1.4)
    data={'voice':'Laomedeia','model':'gemini-2.5-flash-tts','lines':lines,'end':round(cursor,3)}
    (folder/'timeline.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    (folder/'timeline.js').write_text('window.VO='+json.dumps(data,ensure_ascii=False)+';',encoding='utf-8')
    print(f'{concept} READY {cursor:.2f}s',flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=1) as pool:
        list(pool.map(generate,['a06','a04']))
