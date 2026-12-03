"""Bright 122 BPM major-key audition bed and dry/wet voice comparison."""
from pathlib import Path
import subprocess
import numpy as np
from audio_gen import SR, write, note, hp_fast

OUT = Path(__file__).resolve().parents[1] / 'voice_samples'
OUT.mkdir(parents=True, exist_ok=True)
seconds, bpm = 60, 122
n = seconds * SR
mix = np.zeros((n, 2))
rng = np.random.default_rng(31)
beat = 60 / bpm
chords = [[60,64,67,72], [67,71,74,79], [69,72,76,81], [65,69,72,77]]

def add(t, audio, gain=1):
    start = int(t*SR)
    count = min(len(audio), n-start)
    if count > 0:
        mix[start:start+count] += np.asarray(audio[:count])[:,None]*gain

for b in range(int(seconds/beat)+1):
    t0=b*beat
    chord=chords[(b//4)%4]
    t=np.arange(int(.24*SR))/SR
    add(t0, np.sin(2*np.pi*(52*t+1.5*(1-np.exp(-t*35))))*np.exp(-t*23), .42)
    t=np.arange(int(.1*SR))/SR
    if b%2:
        clap=hp_fast(rng.standard_normal(len(t)),1600)*np.exp(-t*42)
        add(t0,clap,.13)
    add(t0+beat/2,hp_fast(rng.standard_normal(len(t)),6500)*np.exp(-t*80),.055)
    for e in (0,1):
        t=np.arange(int(.24*SR))/SR
        freq=note(chord[(b*2+e)%4])
        pluck=(np.sin(2*np.pi*freq*t)+.18*np.sin(4*np.pi*freq*t))*np.exp(-t*17)
        add(t0+e*beat/2,pluck,.16)
    t=np.arange(int(beat*.7*SR))/SR
    add(t0,np.sin(2*np.pi*note(chord[0]-24)*t)*np.exp(-t*8),.22)

mix[-SR:] *= np.linspace(1,0,SR)[:,None]
bed=OUT/'v03_bright_122bpm.wav'
write(bed,mix)
for voice in ('laomedeia','zephyr'):
    dry=OUT/f'v03_{voice}_dry.wav'
    if not dry.exists():
        continue
    out=OUT/f'v03_{voice}_music.mp3'
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(dry),'-i',str(bed),
      '-filter_complex','[0:a]aresample=48000,asplit=2[v][key];[1:a]volume=-17dB[m];[m][key]sidechaincompress=threshold=0.035:ratio=4:attack=10:release=160[duck];[v][duck]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-2[a]',
      '-map','[a]','-shortest','-b:a','192k',str(out)],check=True)
    print(out.name)
