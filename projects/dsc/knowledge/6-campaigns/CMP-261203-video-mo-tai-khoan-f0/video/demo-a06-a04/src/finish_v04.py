"""V04: retime SFX/HTML to the V04 narration, mix preview audio (no video needed) or finished MP4s.

  python3 src/finish_v04.py prepare [track]          # sfx_*_v04[_mk<id>].json + a06v4_vid[_mk<id>].html / a04v4 / a06x4
  python3 src/finish_v04.py preview [track]          # _preview/<c>_v04[_mk<id>]_mix.m4a (audio only)
  python3 src/finish_v04.py preview <id>_drop pad   # soft pad under the problem line, track enters before line 2
  [track] = Mixkit id in assets/music (e.g. 158), using the beat-aligned timeline from beat_fit.py; omit for the code bed.
  Export (company machine): voice_v04.py tts -> music_v04.py -> finish_v04.py prepare ->
  build_broll.py src/broll_v04.json _preview/broll_v04_base.mp4 -> render_v04.py a06|a04|broll -> finish_v04.py a06|a04|broll
  python3 src/finish_v04.py a06 <id> novo            # music-only cut (no narration, no captions; render_v04.py a06 <id> nocap first) -> *_MUSIC_V04.mp4
  python3 src/finish_v04.py a06|a04|broll [track]    # after render: mux onto _preview/<c>_v04_silent.mp4 -> V04 MP4

Mix change vs V03 (mix.py): music was -15 dB then ducked 6:1 from threshold 0.03; measured on A06 it sat ~38 dB
under the voice while talking (~28 dB between lines), so only low thumps were audible. V04 high-passes the bed at
120 Hz, +5 dB, ducks 3:1 from 0.09: ~12 dB under the voice while talking, ~6 dB under between lines.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
NAMES = {'a06': 'DSC_DEMO_G1_A06_VID_9x16_SOUND_V04.mp4', 'a04': 'DSC_DEMO_G2_A04_VID_9x16_SOUND_V04.mp4',
         'broll': 'DSC_DEMO_G1_A06_VO-BROLL_9x16_V04.mp4'}
SFX = {'a06': 'a06s', 'a04': 'a04s', 'broll': 'a06x2'}
SCRIPT = json.loads((Path(__file__).resolve().parent / 'script_v04.json').read_text(encoding='utf-8'))
HTML = {'a06': 'a06v3_vid', 'a04': 'a04v3_vid', 'broll': 'a06x3_vid'}
MUSIC_DB, MK_DB, DUCK = 5, -2, 'sidechaincompress=threshold=0.09:ratio=3:attack=12:release=220'


def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def code(c): return 'a04' if c == 'a04' else 'a06'


def tag(track): return f'_mk{track}' if track else ''
def timeline(c, track): return ROOT / f'audio/vo_{code(c)}_v04/timeline{tag(track)}.json'


def prepare(track=None):
    for c in ('a06', 'a04', 'broll'):
        old, new = read(ROOT / f'audio/vo_{code(c)}_finalv3/timeline.json'), read(timeline(c, track))
        before = [0] + [x for l in old['lines'] for x in (l['start'], l['start'] + l['dur'])] + [old['end']]
        after = [0] + [x for l in new['lines'] for x in (l['start'], l['start'] + l['dur'])] + [new['end']]
        events = read(ROOT / f'sfx_{SFX[c]}_finalv3.json')
        for e in events:
            e[1] = round(float(np.interp(e[1], before, after)), 3)
        (ROOT / f'sfx_{SFX[c]}_v04{tag(track)}.json').write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding='utf-8')
        html = (ROOT / f'{HTML[c]}.html').read_text(encoding='utf-8')
        html = html.replace(f'audio/vo_{code(c)}_finalv3/timeline.js', f'audio/vo_{code(c)}_v04/timeline{tag(track)}.js')
        for old_text, new_text in SCRIPT.get(c, {}).get('visual', []):  # script_v04.json: clearer transition copy
            if old_text not in html:
                raise SystemExit(f'{c}: visual text not found: {old_text!r}')
            html = html.replace(old_text, new_text)
        (ROOT / f'{HTML[c].replace("v3", "v4").replace("x3", "x4")}{tag(track)}.html').write_text(html, encoding='utf-8')
    plan = read(ROOT / 'broll_a06x2.json')
    new = read(timeline('a06', track))
    starts = [0] + [l['start'] for l in new['lines'][1:]] + [new['end']]
    for i, seg in enumerate(plan['segments']):
        dur = starts[i + 1] - starts[i]
        seg['speed'], seg['dur'], seg['hold'] = round(seg['dur'] / dur, 6), round(dur, 3), True
    (ROOT / f'broll_v04{tag(track)}.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Prepared V04 SFX + HTML + broll_v04.json', flush=True)


def clean_sfx(tl):
    """One cue per scene like the reference ads (LPS/KIS: whoosh or ding as each item appears, ding on CTA).
    Replaces the V03 retimed list (14-16 cues + riser/impact) that made the mix feel busy."""
    L = {l['id']: l['start'] for l in tl['lines']}
    enter = (tl.get('music') or {}).get('enter_t')
    ev = [['sfx_real/woosh_air.mp3', 0, -22, {'t': .9}],
          ['sfx_real/woosh_fast.mp3', round(enter if enter else L['l2'] - .08, 3), -16]]
    ev += [['sfx_real/pop_whoosh.mp3', round(L[k] - .03, 3), -19] for k in ('l3', 'l4', 'l5')]
    ev += [['sfx_real/sweep.mp3', round(L['l6'] - .05, 3), -20], ['sfx_real/reward_bell.mp3', round(L['l7'] + .1, 3), -16]]
    if enter:  # soft questioning pad under the problem line, fading as the track enters
        ev.append(['../../voice_samples/v04_hook_pad.wav', 0, -6, {'t': round(enter + .25, 3)}])
    return ev


def mix(c, track=None, video=None, out=None, hook=None):
    """Mixkit track: steady track from the beat-aligned offset, or ('<id>_drop', hook='pad') a soft pad under the
    problem line with the track entering in the pause before the solution line (reference: Vietcap IQ ad)."""
    tl = read(timeline(c, track))
    events = clean_sfx(tl) if track else read(ROOT / f'sfx_{SFX[c]}_v04{tag(track)}.json')
    dur = tl['end'] + .3
    inputs, fc, vo, fx, i = [], [], [], [], 0
    if video:
        inputs += ['-i', str(video)]; i = 1
    enter = (tl.get('music') or {}).get('enter_t')
    if track:  # stock track from the beat-aligned offset, loudness-matched, faded out on the end card
        inputs += ['-ss', str(tl['music']['offset']), '-i', str(OUT / f"assets/music/mk_{track.split('_')[0]}.mp3")]
        music_chain = f'afade=t=in:d=0.03,loudnorm=I=-16:TP=-2,volume={MK_DB}dB'
        if enter:  # silent until the downbeat where it enters
            ms = int(enter * 1000)
            music_chain += f',atrim=start={enter},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay={ms}|{ms}'
        music_chain += f',afade=t=out:st={dur - 1.2}:d=1.2'
    else:
        inputs += ['-i', str(OUT / f'voice_samples/v04_bed_{code(c)}.wav')]
        music_chain = f'volume={MUSIC_DB}dB'
    m = i; i += 1
    novo = hook == 'novo'   # music-only cut: no narration, music not ducked
    for l in ([] if novo else tl['lines']):
        inputs += ['-i', str(ROOT / l['file'])]
        ms = int(l['start'] * 1000)
        fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]'); vo.append(f'[v{i}]'); i += 1
    for e in events:
        name, t, gain = e[:3]; opt = e[3] if len(e) > 3 else {}
        if 'ss' in opt: inputs += ['-ss', str(opt['ss'])]
        if 't' in opt: inputs += ['-t', str(opt['t'])]
        inputs += ['-i', str(ROOT / 'audio' / name)]
        fade = f",afade=t=out:st={max(0, opt['t'] - .15)}:d=0.15" if 't' in opt else ''
        ms = int(t * 1000)
        fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo{fade},adelay={ms}|{ms},volume={gain}dB[s{i}]'); fx.append(f'[s{i}]'); i += 1
    hp = '' if novo else 'highpass=f=120:p=2,'   # full-range music when it plays alone
    fc.append(f'[{m}:a]aresample=48000,aformat=channel_layouts=stereo,{hp}{music_chain},apad,atrim=0:{dur}[mus]')
    fc.append(f"{''.join(fx)}amix=inputs={len(fx)}:normalize=0,apad,atrim=0:{dur}[sfx]")
    if novo:
        fc.append('[mus][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
    else:
        fc.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0,apad,atrim=0:{dur},asplit=2[vo][key]")
        fc.append(f'[mus][key]{DUCK}[musd]')
        fc.append('[vo][musd][sfx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
    out = out or OUT / f"_preview/{c}_v04{tag(track)}{'_' + hook if hook else ''}_mix.m4a"
    out.parent.mkdir(exist_ok=True)
    cmd = ['ffmpeg', '-nostdin', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc)]
    cmd += (['-map', '0:v', '-map', '[a]', '-c:v', 'copy'] if video else ['-map', '[a]'])
    cmd += ['-t', f'{dur:.3f}', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(out)]
    for attempt in range(3):  # this filter graph occasionally stalls in FFmpeg 8 (seen ~1 in 3 runs); retry on timeout
        try:
            subprocess.run(cmd, check=True, timeout=90, stdin=subprocess.DEVNULL)
            break
        except subprocess.TimeoutExpired:
            print(f'ffmpeg stalled, retry {attempt + 1}', flush=True)
    else:
        raise SystemExit(f'mix failed: {out}')
    print(out, flush=True)


if __name__ == '__main__':
    arg, track = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    if arg == 'prepare':
        prepare(track)
    elif arg == 'preview':
        hook = sys.argv[3] if len(sys.argv) > 3 else None
        for c in ('a06', 'a04'):
            mix(c, track, hook=hook)
    else:
        hook = sys.argv[3] if len(sys.argv) > 3 else None
        name = NAMES[arg].replace('_SOUND_V04', '_MUSIC_V04') if hook == 'novo' else NAMES[arg]
        silent = OUT / f"_preview/{arg}_v04{'_nocap' if hook == 'novo' else ''}_silent.mp4"   # render_v04.py a06 <id> nocap
        mix(arg, track, silent, OUT / name, hook=hook)
