"""Retime SFX and B-roll against validated narration; mix and validate finished MP4s."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent

def read(path): return json.loads(path.read_text(encoding='utf-8'))
def save(path,data): path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def run(*args): subprocess.run(list(map(str,args)),check=True)

def prepare():
    for concept in ('a06','a04'):
        old=read(ROOT/f'audio/vo_{concept}s/timeline.json')
        new=read(ROOT/f'audio/vo_{concept}_finalv3/timeline.json')
        before=[0]+[l['start'] for l in old['lines']]+[old['end']]
        after=[0]+[l['start'] for l in new['lines']]+[new['end']]
        for suffix in ([concept+'s','a06x2'] if concept=='a06' else [concept+'s']):
            events=read(ROOT/f'sfx_{suffix}.json')
            for event in events:
                event[1]=round(float(np.interp(event[1],before,after)),3)
            save(ROOT/f'sfx_{suffix}_finalv3.json',events)
        if concept=='a06':
            plan=read(ROOT/'broll_a06x2.json')
            starts=[0]+[l['start'] for l in new['lines'][1:]]+[new['end']]
            for i,segment in enumerate(plan['segments']):
                dur=starts[i+1]-starts[i]
                segment['speed']=round(segment['dur']/dur,6)
                segment['dur']=round(dur,3)
                segment['hold']=True
            save(ROOT/'broll_finalv3.json',plan)
    print('Prepared SFX and B-roll timing',flush=True)

def mix(concept):
    code='a04' if concept=='a04' else 'a06'
    names={'a06':'DSC_DEMO_G1_A06_VID_9x16_SOUND_V03.mp4',
           'a04':'DSC_DEMO_G2_A04_VID_9x16_SOUND_V03.mp4',
           'broll':'DSC_DEMO_G1_A06_VO-BROLL_9x16_V03.mp4'}
    suffix={'a06':'a06s','a04':'a04s','broll':'a06x2'}[concept]
    run(sys.executable,ROOT/'mix.py',OUT/f'_preview/{concept}_v03_silent.mp4',
        ROOT/f'audio/vo_{code}_finalv3/timeline.json',OUT/'voice_samples/v03_bright_122bpm.wav',
        ROOT/f'sfx_{suffix}_finalv3.json',OUT/names[concept])
    run('ffmpeg','-v','error','-i',OUT/names[concept],'-f','null','NUL')
    print(f'Validated {names[concept]}',flush=True)

if __name__=='__main__':
    if sys.argv[1]=='prepare': prepare()
    else: mix(sys.argv[1])
