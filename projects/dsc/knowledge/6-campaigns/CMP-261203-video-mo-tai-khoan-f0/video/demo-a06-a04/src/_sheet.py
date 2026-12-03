import io, sys
from PIL import Image
from playwright.sync_api import sync_playwright
import render
from render import launch, open_page
q = sys.argv[1]; out = sys.argv[2]; times = [float(x) for x in sys.argv[3:]]
render.QUERY = q
with sync_playwright() as p:
    b = launch(p); pg = open_page(b, 'a06nv5_vid', 1080, 1920)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    shots = []
    for t in times:
        pg.evaluate('window.renderAt', t)
        shots.append(Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=80))).resize((360, 640)))
    print(pg.evaluate('JSON.stringify(window.cues())'))
    b.close()
cols = min(8, len(shots)); rows = (len(shots) + cols - 1) // cols
s = Image.new('RGB', (cols * 360, rows * 640), '#111')
for i, im in enumerate(shots): s.paste(im, ((i % cols) * 360, (i // cols) * 640))
s.save(out, quality=82); print(out, errs)
