"""Render V04 (same as render_v03.py, V04 timeline) using high-quality JPEG frame transport to reduce capture overhead."""
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
from render import launch, open_page
import json
import sys

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent

if __name__=='__main__':
    concept=sys.argv[1] if len(sys.argv)>1 else 'a06'
    track=sys.argv[2] if len(sys.argv)>2 else None   # Mixkit id used by finish_v04.py prepare <track>
    tag=f'_mk{track}' if track else ''
    name={'a06':'a06v4_vid','a04':'a04v4_vid','broll':'a06x4_vid'}[concept]+tag
    timeline=json.loads((ROOT/f'audio/vo_{"a04" if concept=="a04" else "a06"}_v04/timeline{tag}.json').read_text(encoding='utf-8'))
    frames=round(timeline['end']*30)
    nocap=len(sys.argv)>3 and sys.argv[3]=='nocap'   # music-only cut: hide the karaoke caption band
    target=OUT/f"_preview/{concept}_v04{'_nocap' if nocap else ''}_silent.mp4"
    base=OUT/'_preview/broll_v04_base.mp4' if concept=='broll' else None
    with sync_playwright() as p:
        browser=launch(p)
        page=open_page(browser,name,1080,1920)
        if nocap: page.add_style_tag(content='#cap{display:none!important}')
        command=['ffmpeg','-y','-v','error']
        if base: command+=['-i',str(base)]
        command+=['-f','image2pipe','-framerate','30','-c:v','png' if base else 'mjpeg','-i','-']
        if base: command+=['-filter_complex','[0:v][1:v]overlay=0:0:format=auto:shortest=1,setsar=1,format=yuv420p[v]','-map','[v]']
        command+=['-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','fast','-movflags','+faststart',str(target)]
        proc=subprocess.Popen(command,stdin=subprocess.PIPE)
        try:
            for i in range(frames):
                page.evaluate('window.renderAt',i/30)
                shot=page.screenshot(type='png',omit_background=True,timeout=90000) if base else page.screenshot(type='jpeg',quality=95,timeout=90000)
                proc.stdin.write(shot)
                if i%120==0:
                    print(f'frame {i}/{frames}',flush=True)
        finally:
            proc.stdin.close()
            browser.close()
        if proc.wait()!=0:
            raise SystemExit('ffmpeg render failed')
    print(target,flush=True)
