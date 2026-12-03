"""V05 mix: reuse V04 mix chain (finish_v04.mix: Happy Times from beat-aligned offset, -2 dB, ducked ~12 dB under voice,
-14 LUFS) on the V05 timeline, with one SFX cue per scene.

  python3 src/finish_v05.py preview a06|a04      # after render_v05.py: _preview/<c>_v05_review.mp4 (for review-v05.html)
  python3 src/finish_v05.py export a06|a04       # after approval: SOUND + MUSIC + VO-BROLL MP4s (render_v05.py <c>, <c> nocap, <c> broll first; broll base: broll_v05.py <c>)
"""
import json
import sys
from pathlib import Path

import finish_v04 as v4

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
TRACK = json.loads((ROOT / 'script_v05.json').read_text(encoding='utf-8'))['track']
CARDS = {'a06': ('l3', 'l4', 'l5'), 'a04': ('l2', 'l3', 'l4')}
NAMES = {'a06': 'DSC_DEMO_G1_A06_VID_9x16_{kind}_V05.mp4', 'a04': 'DSC_DEMO_G2_A04_VID_9x16_{kind}_V05.mp4',
         'a11': 'DSC_DEMO_G1_A11_VID_9x16_{kind}_V05.mp4', 'a05': 'DSC_DEMO_G2_A05_VID_9x16_{kind}_V05.mp4',
         'a02': 'DSC_DEMO_G3_A02_VID_9x16_{kind}_V05.mp4'}


def ADS(c):
    """Final MP4s go to ads/<G?_A??>/ next to the angle's image."""
    d = OUT / 'ads' / '_'.join(NAMES[c].split('_')[2:4])
    d.mkdir(parents=True, exist_ok=True)
    return d


def clean_sfx(tl):
    ids = [l['id'] for l in tl['lines']]
    L = {l['id']: l['start'] for l in tl['lines']}
    c = 'a06' if len(ids) == 7 else 'a04'
    ev = [['sfx_real/woosh_air.mp3', 0, -22, {'t': .9}], ['sfx_real/woosh_fast.mp3', round(L['l2'] - .08, 3), -16]]
    ev += [['sfx_real/pop_whoosh.mp3', round(L[k] - .03, 3), -19] for k in CARDS[c] if k != 'l2']
    ev += [['sfx_real/sweep.mp3', round(L[ids[-2]] - .05, 3), -20], ['sfx_real/reward_bell.mp3', round(L[ids[-1]] + .1, 3), -16]]
    return ev


v4.clean_sfx = clean_sfx
v4.timeline = lambda c, track: ROOT / f'audio/vo_{c}_v05/timeline{v4.tag(track)}.json'

if __name__ == '__main__':
    cmd, c = sys.argv[1], sys.argv[2]
    if cmd == 'preview':
        v4.mix(c, TRACK, OUT / f'_preview/{c}_v05_silent.mp4', OUT / f'_preview/{c}_v05_review.mp4')
    elif cmd == 'export':
        v4.mix(c, TRACK, OUT / f'_preview/{c}_v05_silent.mp4', ADS(c) / NAMES[c].format(kind='SOUND'))
        v4.mix(c, TRACK, OUT / f'_preview/{c}_v05_nocap_silent.mp4', ADS(c) / NAMES[c].format(kind='MUSIC'), hook='novo')
        v4.mix(c, TRACK, OUT / f'_preview/{c}_v05_broll_silent.mp4', ADS(c) / NAMES[c].replace('_VID_', '_VO-BROLL_').format(kind='').replace('9x16__', '9x16_'))
