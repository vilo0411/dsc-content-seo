"""B-roll base for V05: one stock clip per VO line (scene changes on line starts), cut/cropped/graded by build_broll.py.

  python3 src/broll_v05.py a06|a04     -> src/broll_v05_<c>.json + _preview/broll_v05_<c>_base.mp4
Clips: assets/broll (Mixkit, credits.json). 'hold' freezes the last frame if a clip is shorter than its scene.
"""
import json
import sys
from pathlib import Path

import build_broll

ROOT = Path(__file__).resolve().parent
TRACK = json.loads((ROOT / 'script_v05.json').read_text(encoding='utf-8'))['track']
PLAN = {   # (clip, in, cx, blur) per line
    'a06': [('phone_coffee.mp4', 2.0, .64, 0),      # l1 scrolling a feed
            ('thinking_wall.mp4', 3.0, .42, 0),     # l2 stuck, missing a place to start
            ('learn_laptop.mp4', .4, .3, 0),        # l3 learn
            ('phone_hands.mp4', .5, .7, 22),        # l4 practice (blurred: card on top)
            ('group_talk.mp4', .3, .5, 0),          # l5 talk
            ('learn_laptop.mp4', 4.6, .3, 0),       # l6 no more figuring it out alone
            ('phone_coffee.mp4', 9.0, .64, 14)],    # l7 CTA
    'a04': [('hook_confused.mp4', .8, .55, 0),      # l1 "để mai"
            ('learn_laptop.mp4', .4, .3, 0),        # l2 learn from zero
            ('phone_hands.mp4', .5, .7, 22),        # l3 practice
            ('phone_hands.mp4', 6.0, .7, 22),       # l4 sign-up on the phone (form composite on top)
            ('group_talk.mp4', .3, .5, 0),          # l5 easier with DSC
            ('phone_coffee.mp4', 2.0, .64, 14)],    # l6 CTA
    'a05': [('phone_coffee.mp4', 2.0, .64, 0),      # l1 account opened, never logged in
            ('thinking_wall.mp4', 3.0, .42, 0),     # l2 not sure where to start
            ('learn_laptop.mp4', .4, .3, 0),        # l3 beginner course
            ('phone_hands.mp4', .5, .7, 22),        # l4 simulated investing (card on top)
            ('group_talk.mp4', .3, .5, 0),          # l5 analysts, market updates
            ('phone_coffee.mp4', 9.0, .64, 14)],    # l6 CTA
    'a02': [('hook_confused.mp4', .8, .55, 0),      # l1 how much do I pay on 10 million
            ('phone_hands.mp4', .5, .7, 22),        # l2 fee ticket (white card on top)
            ('learn_laptop.mp4', .4, .3, 0),        # l3 free course + simulated investing
            ('group_talk.mp4', .3, .5, 0),          # l4 market updates with analysts
            ('phone_coffee.mp4', 2.0, .64, 14)],    # l5 CTA
}

if __name__ == '__main__':
    c = sys.argv[1]
    tl = json.loads((ROOT / f'audio/vo_{c}_v05/timeline_mk{TRACK}.json').read_text(encoding='utf-8'))
    cuts = [0] + [l['start'] - .05 for l in tl['lines'][1:]] + [tl['end'] + .2]
    segs = []
    for i, (f, a, cx, blur) in enumerate(PLAN[c]):
        s = {'file': f, 'in': a, 'dur': round(cuts[i + 1] - cuts[i], 3), 'cx': cx, 'speed': 1.0, 'hold': True}
        if blur:
            s['blur'] = blur
        segs.append(s)
    plan = ROOT / f'broll_v05_{c}.json'
    plan.write_text(json.dumps({'fps': 30, 'segments': segs}, indent=1), encoding='utf-8')
    build_broll.main(plan, str(ROOT.parent / f'_preview/broll_v05_{c}_base.mp4'))
