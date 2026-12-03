"""AI pose set for the A06 student video (user 03/12 round 4: characters must be drawn whole, arms included —
no SVG arms laid over a library bust). Each pose = Gemini image (gen_img_vertex.py) with the Notionists character as
reference, Notion doodle style, white background; then the white around the figure is made transparent.

  python3 src/gen_poses.py [key ...]          -> assets/characters/ai/poses/<key>.png (+ _raw.png)
  python3 src/gen_poses.py --color [key ...]  -> <key>_c.png: same drawing recoloured in the brand palette
Delete a png to regenerate it.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import gen_img_vertex as g

ROOT = Path(__file__).resolve().parent
A = ROOT.parent / 'assets/characters/ai'
OUT = A / 'poses'
STYLE = ('Notion-style hand-drawn doodle illustration: clean confident black ink outlines of even weight, flat, no shading, '
         'no gradients, no texture, pure white background. Upper body from the waist up, centred, whole figure inside the frame '
         'with a wide white margin on every side (nothing cropped, hands fully visible). Arms and hands drawn naturally as part '
         'of the same drawing. Simple Notion-avatar face exactly like the reference: eyes are short curved strokes or small dots, '
         'tiny nose line, simple mouth; hair filled solid black; keep proportions and line weight identical to the reference. '
         'No text, no letters, no numbers, no logos, no background objects.')
WHO = {
    'mai': 'Redraw exactly this character (same face, same two round hair buns, same black t-shirt with white planet print and white trim) ',
    'lan': 'Redraw exactly this character (same face, same round glasses, same swept hair, same open white jacket over black t-shirt) ',
    'nam': 'Redraw exactly this character (same face, same short hair, same black jacket with collar over a dark t-shirt) ',
}
MASTER = {k: (k, 'standing relaxed, arms down at the sides, friendly small smile, facing the viewer.') for k in WHO}
POSES = {
    'mai_scroll': ('mai', 'holding a smartphone in one hand close to her face, thumb swiping, overwhelmed and confused: spiral dizzy eyes, mouth slightly open.'),
    'mai_tap': ('mai', 'standing turned three-quarters to the right, arm stretched out to the right with the index finger tapping on something just outside the frame, eager hopeful smile.'),
    'mai_cheer': ('mai', 'both arms raised high above her head in joy, hands open, big happy open-mouth smile, eyes closed happily.'),
    'mai_think': ('mai', 'one hand under her chin, listening attentively and curious, small smile, looking to the right.'),
    'mai_worry': ('mai', 'nervous and anxious: one hand on her cheek, other hand raised with index finger hesitating in the air towards the right, worried eyebrows, a sweat drop.'),
    'mai_thumb': ('mai', 'relieved and happy, giving a big thumbs up with one hand, eyes closed smiling, shoulders relaxed.'),
    'mai_phone': ('mai', 'holding a smartphone with both hands at chest height, reading it and smiling, looking down at the phone.'),
    'mai_point': ('mai', 'confident, one arm raised pointing straight up with the index finger, big smile, looking up.'),
    'lan_teach': ('lan', 'friendly teacher pose: one arm raised pointing up and to the left with the index finger, explaining, mouth open talking, smiling.'),
    'lan_phone': ('lan', 'holding a smartphone in one hand at chest height, typing with the thumb, friendly smile.'),
    'lan_wave': ('lan', 'waving cheerfully with one hand raised, big smile.'),
    'nam_thumb': ('nam', 'giving a thumbs up with one hand, grinning.'),
    'nam_cheer': ('nam', 'both arms raised high in celebration, hands open, big open-mouth smile.'),
}
# hook thumbnails (user 03/12 round 5): finance teachers / experts / KOLs, generic people (no real person), role readable from props
EXPERTS = {
    'ex_thay': 'a middle-aged male teacher with a necktie and short neat hair, holding a pointer stick towards a small whiteboard with a simple candlestick chart doodle, talking',
    'ex_cg1': 'a professional woman in a blazer wearing a headset microphone, a small screen with a line chart doodle behind her, explaining with one hand',
    'ex_kol': 'a young trendy man in a cap holding a handheld microphone in front of a ring light, excited open mouth',
    'ex_live': 'a young woman talking to a smartphone on a small tripod, waving, cheerful',
    'ex_khoa': 'a man wearing a graduation cap holding an open thick book, smiling confidently',
    'ex_cg2': 'an older man with glasses and a suit, arms crossed, serious, a doodle arrow chart going up behind him',
}
EX_STYLE = ('Draw a NEW, different person (not the person in the reference) in exactly the same Notion-style doodle illustration style and '
            'flat colour palette as the reference image: clean black ink outlines, flat fills, skin tones, clothes only in dark green #1D4130, '
            'emerald #1BBE72, mint #8CFFCC, white and charcoal #272D2B. Head and shoulders bust, centred, filling most of the square, '
            'plain pale mint background #EEFBF4. No text, no letters, no numbers, no logos.')


def make_expert(key):
    dst = OUT / f'{key}.png'
    if not dst.exists():
        g.gen(dst, EX_STYLE + ' Person: ' + EXPERTS[key] + '.', [OUT / 'mai_tap_c_raw.png'], aspect='1:1')
    return dst


COLOR = {'mai': 'skin #F1C7A1, t-shirt emerald green #1BBE72 (planet print and trim stay white)',
         'lan': 'skin #F3CDAA, jacket mint #8CFFCC, inner t-shirt dark #272D2B',
         'nam': 'skin #E9B98F, jacket dark pine green #1D4130, inner t-shirt dark #272D2B'}


def cut_white(src, dst):
    """Flood-fill the light background connected to the border -> transparent; keeps whites enclosed by ink (eyes, print)."""
    im = Image.open(src).convert('RGB')
    w, h = im.size
    a = np.asarray(im).astype(int)
    light = (a.min(axis=2) > 200).astype(np.uint8) * 255      # off-white / noisy paper counts as background
    bin_ = Image.fromarray(light).copy()   # fromarray shares a read-only buffer: floodfill would silently do nothing
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (0, h // 2), (w - 1, h // 2), (w // 2, h - 1)]:
        if bin_.getpixel(seed) == 255:
            ImageDraw.floodfill(bin_, seed, 128)
    bg = np.asarray(bin_) == 128
    rgba = np.dstack([np.asarray(im), np.where(bg, 0, 255).astype(np.uint8)])
    out = Image.fromarray(rgba, 'RGBA')
    out.save(dst)   # full canvas kept (no bbox crop) so every pose shares one scale


def align(key):
    """The recolour pass can re-frame the drawing: fit <key>_c.png onto the bbox of the B/W pose so both themes share one scale."""
    bw, c = Image.open(OUT / f'{key}.png'), Image.open(OUT / f'{key}_c.png')
    b1, b2 = bw.getbbox(), c.getbbox()
    fig = c.crop(b2).resize((b1[2] - b1[0], b1[3] - b1[1]), Image.LANCZOS)
    out = Image.new('RGBA', bw.size, (0, 0, 0, 0))
    out.paste(fig, b1[:2])
    out.save(OUT / f'{key}_c.png')


def make(key, color=False):
    who, pose = (key[:-7], None) if key.endswith('_master') else (MASTER | POSES)[key]
    if color:
        dst, raw = OUT / f'{key}_c.png', OUT / f'{key}_c_raw.png'
        if dst.exists():
            return dst
        g.gen(raw, 'Colour this exact drawing with flat fills, keep every ink line, the pose and the white background exactly the same: '
              + COLOR[who] + ', hair dark #272D2B. No shading, no gradients, no new objects, no text.', [OUT / f'{key}_raw.png'], aspect='3:4')
    elif key in MASTER:
        dst, raw = OUT / f'{key}_master.png', OUT / f'{key}_master_raw.png'
        if dst.exists():
            return dst
        g.gen(raw, WHO[who] + STYLE + ' Pose: ' + pose, [A / f'ref/{who}.png'], aspect='3:4')
    else:
        dst, raw = OUT / f'{key}.png', OUT / f'{key}_raw.png'
        if dst.exists():
            return dst
        g.gen(raw, WHO[who] + STYLE + ' The second image is the approved model sheet of this character: match it exactly. Pose: ' + pose,
              [A / f'ref/{who}.png', OUT / f'{who}_master_raw.png'], aspect='3:4')
    cut_white(raw, dst)
    if color:
        align(key)
    return dst


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    color = '--color' in sys.argv
    keys = [k for k in sys.argv[1:] if not k.startswith('--')] or list(POSES)
    if '--master' in sys.argv:
        keys = list(MASTER)
    if '--experts' in sys.argv:
        for k in EXPERTS:
            print(make_expert(k), flush=True)
        raise SystemExit
    with ThreadPoolExecutor(1) as ex:
        for r in ex.map(lambda k: make(k, color), keys):
            print(r, flush=True)
