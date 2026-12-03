"""Contact sheet of key frames for a V05 composition (visual check before render).

  python3 src/frames_v05.py a06v5_vid [t1 t2 ...]    # default: mid + late point of every VO line
  -> _preview/<name>_frames.jpg
"""
import io
import json
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from render import launch, open_page

ROOT = Path(__file__).resolve().parent

if __name__ == '__main__':
    name = sys.argv[1]
    times = [float(x) for x in sys.argv[2:]]
    if not times:
        concept = name[:3]
        tl = json.loads((ROOT / f'audio/vo_{concept}_v05/timeline_mk158.json').read_text(encoding='utf-8'))
        for l in tl['lines']:
            times += [round(l['start'] + l['dur'] * .35, 2), round(l['start'] + l['dur'] * .95, 2)]
        times.append(tl['end'] - .1)
    shots = []
    with sync_playwright() as p:
        b = launch(p)
        page = open_page(b, name, 1080, 1920)
        for t in times:
            page.evaluate('window.renderAt', t)
            shots.append(Image.open(io.BytesIO(page.screenshot(type='jpeg', quality=80))).resize((360, 640)))
        b.close()
    cols = min(8, len(shots))
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 360, rows * 640), '#111')
    for i, im in enumerate(shots):
        sheet.paste(im, ((i % cols) * 360, (i // cols) * 640))
    out = ROOT.parent / f'_preview/{name}_frames.jpg'
    sheet.save(out, quality=82)
    print(out, [f'{t:.2f}' for t in times])
