"""A06 student version (a06nv5_vid.html, Notion doodle): render + mix.

VO = script_v05.json 'a06n' (A06 V05.2 takes + new l2), audio/vo_a06n_v05/timeline_mk158.json (beat_fit.py a06n 158 --ver v05).
No captions (user 03/12: drop karaoke), so the SOUND and MUSIC cuts share one silent render.

  python3 src/render_a06n.py bw|color                  -> _preview/a06n_<theme>_silent.mp4
  python3 src/render_a06n.py mix bw|color [music]      -> _preview/a06n_<theme>[_music]_review.mp4
Mix = finish_v04.mix (Happy Times from the beat-aligned offset, ducked under the voice, -14 LUFS) with
music 7 dB lower than A06 V05 (MK_DB -9) and one SFX per on-screen action (cues mirror window.cues() in the page).
"""
import json
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
import render
from render import launch, open_page

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
TL = ROOT / 'audio/vo_a06n_v05/timeline_mk158.json'
MUSIC_DB = -9   # A06 V05 used -2 (user 03/12: background music smaller)


def silent(theme):
    tl = json.loads(TL.read_text(encoding='utf-8'))
    frames = round(tl['end'] * 30)
    target = OUT / f'_preview/a06n_{theme}_silent.mp4'
    render.QUERY = 'theme=color' if theme == 'color' else ''
    with sync_playwright() as p:
        b = launch(p)
        page = open_page(b, 'a06nv5_vid', 1080, 1920)
        proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
                                 '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'fast', '-movflags', '+faststart', str(target)],
                                stdin=subprocess.PIPE)
        try:
            for i in range(frames):
                page.evaluate('window.renderAt', i / 30)
                proc.stdin.write(page.screenshot(type='jpeg', quality=95, timeout=90000))
                if i % 240 == 0:
                    print(f'{theme} frame {i}/{frames}', flush=True)
        finally:
            proc.stdin.close()
            b.close()
        if proc.wait() != 0:
            raise SystemExit('ffmpeg render failed')
    print(target)


def sfx(tl):
    """One cue per visible action. [file, t, gain dB, {t: max length}] — same format as finish_v04.mix."""
    S = {l['id']: l['start'] for l in tl['lines']}
    e1 = S['l1'] + tl['lines'][0]['dur']
    t2, t3, t4, t5, t6, t7 = S['l2'], S['l3'], S['l4'], S['l5'], S['l6'], S['l7'] - .25
    stop, tap2, burst, pr, relief = e1 - .2, t2 + 1.05, t2 + 2.05, t4 + 1.9, t4 + 2.25
    ev = [['sfx_real/woosh_air.mp3', 0, -24, {'t': .9}]]
    ev += [['sfx_real/pop_whoosh.mp3', round(.2 + i * .3, 3), -22] for i in range(6)]            # 6 video cards fly out
    ev += [['sfx_real/notif_pos.mp3' if i % 2 else 'sfx_real/notif_bubble.mp3', ts, -21, {'t': .5}]  # advice bubbles (ADV in page)
           for i, ts in enumerate([1.0, 1.25, 1.6, 1.85, 2.2, 2.45])]
    ev += [['sfx_real/pop_hard.mp3', 1.4, -26, {'t': .3}], ['sfx_real/pop_hard.mp3', 2.0, -26, {'t': .3}]]   # "?" pops
    ev += [['sfx_real/vinyl_stop.mp3', round(stop, 3), -20, {'t': .8}]]                             # feed freezes
    ev += [['sfx_real/woosh_fast.mp3', round(t2 - .08, 3), -18], ['sfx_real/paper_slide.mp3', round(t2 + .05, 3), -22]]
    ev += [['sfx_real/tap_tech.mp3', round(tap2, 3), -14], ['sfx_real/reward_unlock.mp3', round(burst - .05, 3), -18]]
    ev += [['sfx_real/pop_hard.mp3', round(burst + i * .22, 3), -22, {'t': .4}] for i in range(3)]  # bubbles burst out
    ev += [['sfx_real/woosh_fast.mp3', round(t3 - .05, 3), -20]]                                    # analyst slides in
    ev += [['sfx_real/tap_select.mp3', round(t3 + 1.3 + i * .75, 3), -20, {'t': .5}] for i in range(3)]   # lesson ticks
    ev += [['sfx_real/paper_slide.mp3', round(t4 - .05, 3), -20], ['sfx_real/heart_slow.mp3', round(t4 + .2, 3), -12, {'t': pr - t4 - .2}]]
    ev += [['sfx_real/tap_tech.mp3', round(pr, 3), -14], ['sfx_real/reward_success.mp3', round(relief, 3), -18]]
    ev += [['sfx_real/woosh_fast.mp3', round(t5 - .05, 3), -20]]
    ev += [['sfx_real/notif_msg.mp3', round(t5 + .9 + i * .55, 3), -18, {'t': .6}] for i in range(3)]    # chat messages
    ev += [['sfx_real/tap_option.mp3', round(t5 + 2.1, 3), -22, {'t': .5}]]                         # friend's thumbs-up
    ev += [['sfx_real/pop_hard.mp3', round(t6 + .2 + i * .22, 3), -22, {'t': .4}] for i in range(3)]      # ticks return
    ev += [['sfx_real/bells_happy.mp3', round(t6 + .4, 3), -18, {'t': 1.6}]]                       # confetti
    ev += [['sfx_real/sweep.mp3', round(t7 - .1, 3), -20], ['sfx_real/reward_bell.mp3', round(t7 + .1, 3), -16]]
    return ev


def mix(theme, music):
    import finish_v04 as v4
    v4.timeline = lambda c, track: TL
    v4.clean_sfx = sfx
    v4.MK_DB = MUSIC_DB
    track = json.loads((ROOT / 'script_v05.json').read_text(encoding='utf-8'))['track']
    dst = OUT / f"_preview/a06n_{theme}{'_music' if music else ''}_review.mp4"
    v4.mix('a06n', track, OUT / f'_preview/a06n_{theme}_silent.mp4', dst, hook='novo' if music else None)
    return dst


if __name__ == '__main__':
    if sys.argv[1] == 'mix':
        print(mix(sys.argv[2], 'music' in sys.argv[3:]))
    else:
        silent(sys.argv[1])
