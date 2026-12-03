"""Render V05 silent video (V04 method: JPEG frame pipe). python3 src/render_v05.py a06|a04 [nocap|broll]
-> _preview/<c>_v05[_nocap|_broll]_silent.mp4 (broll: page with ?broll=1, transparent PNG frames over broll_v05.py base)"""
import json
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
import render
from render import launch, open_page

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
TRACK = json.loads((ROOT / 'script_v05.json').read_text(encoding='utf-8'))['track']

if __name__ == '__main__':
    c = sys.argv[1]
    nocap = 'nocap' in sys.argv[2:]
    broll = 'broll' in sys.argv[2:]
    base = OUT / f'_preview/broll_v05_{c}_base.mp4'
    if broll:
        render.QUERY = 'broll=1'
    tl = json.loads((ROOT / f'audio/vo_{c}_v05/timeline_mk{TRACK}.json').read_text(encoding='utf-8'))
    frames = round(tl['end'] * 30)
    target = OUT / f"_preview/{c}_v05{'_nocap' if nocap else '_broll' if broll else ''}_silent.mp4"
    with sync_playwright() as p:
        browser = launch(p)
        page = open_page(browser, f'{c}v5_vid', 1080, 1920)
        if nocap:
            page.add_style_tag(content='#cap{display:none!important}')
        cmd = ['ffmpeg', '-y', '-v', 'error'] + (['-i', str(base)] if broll else [])
        cmd += ['-f', 'image2pipe', '-framerate', '30', '-c:v', 'png' if broll else 'mjpeg', '-i', '-']
        if broll:
            cmd += ['-filter_complex', '[0:v][1:v]overlay=0:0:format=auto:shortest=1,setsar=1,format=yuv420p[v]', '-map', '[v]']
        proc = subprocess.Popen(cmd + ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'fast', '-movflags', '+faststart', str(target)],
                               stdin=subprocess.PIPE)
        try:
            for i in range(frames):
                page.evaluate('window.renderAt', i / 30)
                proc.stdin.write(page.screenshot(type='png', omit_background=True, timeout=90000) if broll else page.screenshot(type='jpeg', quality=95, timeout=90000))
                if i % 240 == 0:
                    print(f'{c} frame {i}/{frames}', flush=True)
        finally:
            proc.stdin.close()
            browser.close()
        if proc.wait() != 0:
            raise SystemExit('ffmpeg render failed')
    print(target, flush=True)
