"""Measure uncompressed PNG capture for transparent overlays without changing outputs."""
import base64
import time
from playwright.sync_api import sync_playwright
from render import launch,open_page

with sync_playwright() as p:
    browser=launch(p)
    page=open_page(browser,'a06x3_vid',1080,1920)
    cdp=page.context.new_cdp_session(page)
    cdp.send('Emulation.setDefaultBackgroundColorOverride',{'color':{'r':0,'g':0,'b':0,'a':0}})
    start=time.perf_counter()
    for i in range(10):
        page.evaluate('window.renderAt',i/30)
        result=cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'optimizeForSpeed':True})
        frame=base64.b64decode(result['data'])
    print(f'10 transparent frames: {time.perf_counter()-start:.2f}s; bytes/frame {len(frame)}',flush=True)
    browser.close()
