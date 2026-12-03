"""A11 B-roll: real hand on a green-screen phone (Pexels px_9558186, Pexels License) with the illustrative order screen
(a11_screen.html) keyed in. Per frame: green mask -> screen quad (approxPolyDP, minAreaRect fallback, smoothed) ->
perspective-warp the screen PNG -> composite through the green mask so the finger stays on top.

  python3 src/broll_a11.py scan                 # press moments (finger over the MUA button) -> stdout
  python3 src/broll_a11.py sample [t0 t1 sw]... # 9:16 sample, one segment per triple (sw = time the button turns 'sim', -1 = never)
  -> _preview/a11_broll_sample.mp4 (silent, 1080x1920: square crop around the phone over a blurred fill)
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from playwright.sync_api import sync_playwright
from render import launch

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
CLIP = OUT / 'assets/broll/a11_candidates/px_9558186.mp4'
SW, SH = 750, 1624
BTN = (32, 1256, 718, 1376)        # 'Đặt lệnh mua' button box in screen px (a11_screen.html .btn)
VCROP_Y = 86                       # 2560-px window of the rotated (1440x2732) source, phone centred
GRADE = .72                        # exposure pull: light wall under white cards


BODY_Y0, BODY_Y1, BODY_H = 200, 1220, 3600     # scrolling viewport on the phone + tall content (a11_screen.html)
START_OFF = 1300                                # body scroll offset at the start (room to scroll both ways)


def screens():
    """Layers: tall scrolling body (RGB) + fixed chrome per state (RGBA, transparent where the body shows)."""
    out = {}
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={'width': SW, 'height': BODY_H})
        pg.goto((ROOT / 'a11_screen.html').as_uri() + '?part=body'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
        out['body'] = cv2.imdecode(np.frombuffer(pg.screenshot(type='png'), np.uint8), cv2.IMREAD_COLOR)
        for st in ('idle', 'sim'):
            pg = b.new_page(viewport={'width': SW, 'height': SH})
            pg.goto((ROOT / 'a11_screen.html').as_uri() + f'?part=chrome&state={st}')
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
            out[st] = cv2.imdecode(np.frombuffer(pg.screenshot(type='png', omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED)
        b.close()
    return out


def screen_at(L, state, off, tap=0.0, at=None):
    """Compose the phone screen: body scrolled to `off` in the viewport, chrome on top, touch ripple at `at`.
    The warp uses a grown quad (to cover all green), so the UI is shrunk by the same factors into a safe area:
    nothing gets clipped at the bezel (user 03/12: 'Đặt lệnh' was cut)."""
    sc = _screen(L, state, off, tap, at)
    gx, gy = GROW_SHORT, GROW_LONG
    w, h = int(SW / gx), int(SH / gy)
    canvas = np.full((SH, SW, 3), 250, np.float32)
    canvas[(SH - h) // 2:(SH - h) // 2 + h, (SW - w) // 2:(SW - w) // 2 + w] = cv2.resize(sc, (w, h), interpolation=cv2.INTER_AREA)
    return canvas


def _screen(L, state, off, tap=0.0, at=None):
    sc = np.full((SH, SW, 3), 255, np.float32)
    o = int(round(np.clip(off, 0, BODY_H - (BODY_Y1 - BODY_Y0))))
    sc[BODY_Y0:BODY_Y1] = L['body'][o:o + BODY_Y1 - BODY_Y0]
    ch = L[state].astype(np.float32); al = ch[..., 3:4] / 255
    sc = sc * (1 - al) + ch[..., :3] * al
    if tap > 0:
        cx, cy = at if at is not None else BTN_C[0]
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
        ring = np.exp(-((np.hypot(xx - cx, yy - cy) - 30 - 200 * tap) / 22) ** 2) * (1 - tap) * .35
        sc = sc * (1 - ring[..., None]) + 120 * ring[..., None]
    return sc


def green(f):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv, (38, 70, 50), (88, 255, 255))


def quad(mask):
    m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea)
    hull = cv2.convexHull(c)
    ap = cv2.approxPolyDP(hull, .02 * cv2.arcLength(hull, True), True).reshape(-1, 2).astype(np.float32)
    if len(ap) != 4:
        ap = cv2.boxPoints(cv2.minAreaRect(c)).astype(np.float32)
    return order(ap)


def order(pts):
    """TL, TR, BR, BL of the portrait screen. Phone 'up' = the far end of the long axis toward the upper right (notch end)."""
    c = pts.mean(0)
    rect = cv2.minAreaRect(pts)
    box = cv2.boxPoints(rect)
    e = [box[1] - box[0], box[2] - box[1]]
    u = max(e, key=np.linalg.norm); u = u / np.linalg.norm(u)
    if u[0] < 0 or (abs(u[0]) < 1e-3 and u[1] > 0):
        u = -u
    u = np.array([u[0], u[1]]) if u[1] <= 0 else np.array([u[0], u[1]])
    r = np.array([-u[1], u[0]])
    a, b = (pts - c) @ u, (pts - c) @ r
    tl = pts[np.argmax(a - b)]; tr = pts[np.argmax(a + b)]; br = pts[np.argmax(-a + b)]; bl = pts[np.argmax(-a - b)]
    return np.array([tl, tr, br, bl], np.float32)


def _line(pts):
    vx, vy, x0, y0 = cv2.fitLine(pts.astype(np.float32), cv2.DIST_HUBER, 0, .01, .01).ravel()
    return np.array([x0, y0]), np.array([vx, vy])


def _cross(l1, l2):
    (p, d), (q, e) = l1, l2
    A = np.array([d, -e]).T
    t = np.linalg.solve(A, q - p)
    return p + t[0] * d


def quad_fit(mask, guess=None):
    """Screen quad from the 4 EDGES of the green area (user 03/12: hull/approxPoly corners jumped whenever the finger
    covered part of the screen). Contour points are assigned to the nearest side of the current estimate; points far from
    it (finger intrusions, notch, rounded corners) are dropped; each side is a robust line fit; corners = intersections."""
    m = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
    rough = quad(mask)
    q = guess if guess is not None and np.abs(guess - rough).max() < 80 else rough   # re-seed when the track drifts
    for tol in (40, 14):
        lines = []
        for k in range(4):
            a, b = q[k], q[(k + 1) % 4]
            d = b - a; L = np.linalg.norm(d); d /= L
            n = np.array([-d[1], d[0]])
            rel = c - a
            along, off = rel @ d, rel @ n
            sel = (np.abs(off) < tol) & (along > .1 * L) & (along < .9 * L)
            if sel.sum() < .45 * .8 * L:           # side mostly hidden by the finger: keep the previous side
                lines.append((a, d))
                continue
            lines.append(_line(c[sel]))
        q = np.array([_cross(lines[k - 1], lines[k]) for k in range(4)], np.float32)
    if np.abs(q - rough).max() > 90:     # a side fit latched onto the finger: fall back to the rough quad
        return rough
    return q


def leak(mask, q):
    """Green pixels the (grown) screen quad would leave uncovered: the visible green-screen error."""
    H = cv2.getPerspectiveTransform(SRC_Q, grow(q))
    inside = cv2.warpPerspective(np.full((SH, SW), 255, np.uint8), H, (mask.shape[1], mask.shape[0]))
    return int(((mask > 0) & (inside == 0)).sum())


def frames(t0, t1):
    cap = cv2.VideoCapture(str(CLIP))
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(t0 * fps))
    for i in range(int((t1 - t0) * fps)):
        ok, f = cap.read()
        if not ok:
            break
        yield t0 + i / fps, f
    cap.release()


def scan():
    src = np.float32([[0, 0], [SW, 0], [SW, SH], [0, SH]])
    for t, f in frames(0, 34.3):
        if round(t * 25) % 5:
            continue
        g = green(f); q = quad(g)
        H = cv2.getPerspectiveTransform(src, q)
        bx = np.float32([[BTN[0], BTN[1]], [BTN[2], BTN[1]], [BTN[2], BTN[3]], [BTN[0], BTN[3]]]).reshape(-1, 1, 2)
        poly = cv2.perspectiveTransform(bx, H).astype(np.int32)
        m = np.zeros(g.shape, np.uint8); cv2.fillPoly(m, [poly], 255)
        cover = 1 - (g[m > 0] > 0).mean()
        print(f'{t:5.1f}s cover {cover:.2f} ' + '#' * int(cover * 40))


SRC_Q = np.float32([[0, 0], [SW, 0], [SW, SH], [0, SH]])
BTN_C = np.float32([[(BTN[0] + BTN[2]) / 2, (BTN[1] + BTN[3]) / 2]])


def glare_layer():
    """Soft diagonal reflection on the glass, in screen space (warped with the screen so it sticks to the phone)."""
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    d = (xx / SW * .8 + yy / SH * .55)
    band = np.exp(-((d - .55) / .12) ** 2) * .10 + .03 * (1 - yy / SH)
    return band


GLARE = None


def composite(f, sc, q, rng=np.random.default_rng(7)):
    """Editor-style screen replace: smoothed planar quad, screen softened to the footage's sharpness, glass glare,
    exposure match, grain, key through the green mask (finger stays on top), green spill removed on the bezel."""
    global GLARE
    if GLARE is None:
        GLARE = glare_layer()
    g = green(f)
    sc = sc * .92 + 8                                   # screens never hit pure white/black on camera
    sc = sc + 255 * GLARE[..., None]
    q = grow(q)
    H = cv2.getPerspectiveTransform(SRC_Q, q)
    shape = (f.shape[1], f.shape[0])
    warped = cv2.warpPerspective(np.clip(sc, 0, 255).astype(np.uint8), H, shape, flags=cv2.INTER_AREA)
    warped = cv2.GaussianBlur(warped, (0, 0), 1.1).astype(np.float32)   # match lens softness (footage is not pixel-sharp)
    warped += rng.normal(0, 3.0, warped.shape).astype(np.float32)        # match sensor grain
    inside = cv2.warpPerspective(np.full((SH, SW), 255, np.uint8), H, shape)
    # quad is grown to cover all the green; only strict-green pixels are replaced, so bezel + finger stay real
    a = cv2.GaussianBlur(cv2.bitwise_and(g, inside), (0, 0), 1.0).astype(np.float32)[..., None] / 255
    sp = f.astype(np.float32)
    # green light reflected on the bezel rim / finger edge: neutralise green hue in a band around the screen
    band = (cv2.dilate(inside, np.ones((31, 31), np.uint8)) > 0)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    greenish = band & (hsv[..., 0] >= 30) & (hsv[..., 0] <= 95) & (hsv[..., 1] > 25)
    gmax = np.maximum(sp[..., 0], sp[..., 2])
    sp[..., 1] = np.where(greenish, np.minimum(sp[..., 1], gmax), sp[..., 1])
    sp = np.where(greenish[..., None], sp * .85, sp)
    out = sp * (1 - a) + warped * a
    return np.clip(out, 0, 255).astype(np.uint8)


GROW_LONG, GROW_SHORT = 1.03, 1.13


def grow(q, long=GROW_LONG, short=GROW_SHORT):
    """The fitted quad sits a few px inside the green (approxPolyDP on a closed mask): widen it to the bezel."""
    c = q.mean(0)
    u = (q[3] + q[2]) / 2 - (q[0] + q[1]) / 2; u /= np.linalg.norm(u)      # portrait 'down' axis
    v = np.array([-u[1], u[0]], np.float32)
    d = q - c
    return (c + np.outer(d @ u * long, u) + np.outer(d @ v * short, v)).astype(np.float32)


def fingertip(mask, q):
    """Index fingertip in screen px: the occluding blob that enters from the screen's left long edge (the holding thumb
    sits on the right/bottom and is ignored); tip = its point furthest into the screen."""
    H = cv2.getPerspectiveTransform(q, SRC_Q)
    ms = cv2.warpPerspective(mask, H, (SW, SH))
    occ = (ms == 0).astype(np.uint8); occ[:20] = 0; occ[-20:] = 0
    occ = cv2.morphologyEx(occ, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(occ)
    for i in range(1, n):
        if st[i, 0] <= 25 and st[i, 4] > 3000 and st[i, 0] + st[i, 2] < SW - 40:
            ys, xs = np.nonzero(lab == i)
            tx = xs.max()
            return np.array([tx, ys[xs >= tx - 6].mean()], np.float32)
    return None


def scroll_track(tips, start_off, fps=25.0, tau=.25, frozen=()):
    """Scroll keyframes like a real list: while the finger is on the glass the content follows it 1:1 (both directions);
    on release it keeps the last velocity and decays (momentum, tau s); past either end it rubber-bands and springs back."""
    lo, hi = 0.0, float(BODY_H - (BODY_Y1 - BODY_Y0))
    raw, off, vel, prev = [], float(start_off), 0.0, None
    for i, tp in enumerate(tips):
        if i in frozen:                                  # tap approach / lift-off: the finger is in the air
            vel = 0.0; prev = tp; raw.append(off); continue
        if tp is not None and prev is not None:
            d = -(tp[1] - prev[1])                       # finger up (y down) -> content up -> offset grows
            off += d; vel = float(np.clip(.6 * vel + .4 * d * fps, -1400, 1400))   # capped fling speed (px/s)
        elif tp is None:                                 # released: momentum
            off += vel / fps; vel *= np.exp(-1 / (fps * tau))
        prev = tp
        if off < lo or off > hi:                         # rubber band, then spring back
            edge = lo if off < lo else hi
            off = edge + (off - edge) * .55
            if tp is None:
                vel *= .5
        raw.append(off)
    raw = np.array(raw, np.float32)
    k = np.exp(-np.arange(-2, 3) ** 2 / 2.0); k /= k.sum()   # 1-frame smoothing: removes tip noise, keeps the stick
    return np.convolve(np.pad(raw, 2, mode='edge'), k, mode='valid')


def track(t0, t1, start_off=START_OFF, press=-1):
    """Pass 1: per-frame quad from the 4 screen edges (outlier frames replaced), fingertip. Pass 2: temporal smoothing.
    Scroll: while the fingertip drags along the screen (steady, small x change) the body follows it 1:1."""
    fr, qs, g = [], [], None
    for t, f in frames(max(0, t0 - .4), t1):        # warm-up so the edge fit is seeded before the cut starts
        m = green(f)
        g = quad_fit(m, g)
        r = quad(m)
        if leak(m, g) > leak(m, r) + 600:            # edge fit lost a side (cold seed / swipe): the rough quad covers the green
            g = r
        if t >= t0:
            fr.append((t, f)); qs.append(g.copy())
    qs = np.array(qs)
    for _ in range(2):
        for i in range(1, len(qs) - 1):              # single-frame spikes -> neighbour mean
            nb = (qs[i - 1] + qs[i + 1]) / 2
            if np.abs(qs[i] - nb).max() > 10:
                qs[i] = nb
    R, sig = 6, 2.2                                  # the phone moves slowly: a wider window removes finger-induced shake
    k = np.exp(-np.arange(-R, R + 1) ** 2 / (2 * sig ** 2)); k /= k.sum()
    pad = np.concatenate([qs[:1].repeat(R, 0), qs, qs[-1:].repeat(R, 0)])
    sm = np.stack([np.tensordot(k, pad[i:i + 2 * R + 1], axes=(0, 0)) for i in range(len(qs))]).astype(np.float32)
    tips = [fingertip(green(f), q) for (_, f), q in zip(fr, sm)]
    # clean the tip track: drop jumps (wrong blob) and edge-entry frames (finger not on the glass yet)
    for i, tp in enumerate(tips):
        if tp is None:
            continue
        prv = next((tips[j] for j in range(i - 1, max(-1, i - 3), -1) if tips[j] is not None), None)
        if tp[0] < 90 or (prv is not None and np.linalg.norm(tp - prv) > 180):
            tips[i] = None
    frozen = {i for i, (t, _) in enumerate(fr) if press >= 0 and press - .3 <= t <= press + .5}
    offs = scroll_track(tips, start_off, frozen=frozen)
    return fr, sm, tips, offs


def to_vertical(f):
    """Full-bleed 9:16 (user 03/12: no dark bands). The landscape source is turned 90° CCW: the tilted phone then reads as
    held upright from the lower right, and 1440 px of width covers a 9:16 frame without padding. Graded darker so the
    white cards/text on top keep contrast against the light wall."""
    r = cv2.rotate(f, cv2.ROTATE_90_COUNTERCLOCKWISE)            # 1440 x 2732
    y0 = VCROP_Y
    v = cv2.resize(r[y0:y0 + 2560], (1080, 1920), interpolation=cv2.INTER_AREA).astype(np.float32)
    return np.clip(v * GRADE, 0, 255).astype(np.uint8)


def sample(segs, target=OUT / '_preview/a11_broll_sample.mp4'):
    L = screens()
    proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '25', '-i', '-',
                             '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'fast', '-r', '30', '-movflags', '+faststart', str(target)],
                            stdin=subprocess.PIPE)
    for t0, t1, sw in segs:
        fr, qs, tips, offs = track(t0, t1, press=sw)
        press_at = None
        for (t, f), q, tp, off in zip(fr, qs, tips, offs):
            st = 'sim' if 0 <= sw <= t else 'idle'
            if 0 <= sw <= t and press_at is None:
                press_at = tp if tp is not None else BTN_C[0]
            tap = (t - sw) / .5 if 0 <= sw <= t < sw + .5 else 0
            proc.stdin.write(to_vertical(composite(f, screen_at(L, st, off, tap, press_at), q)).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit('ffmpeg failed')
    print(target)


if __name__ == '__main__':
    if sys.argv[1] == 'scan':
        scan()
    elif sys.argv[1] == 'base':   # full-length base for render_v05.py a11 broll, cut on the V05 timeline
        import json
        tl = json.loads((ROOT / 'audio/vo_a11_v05/timeline_mk158.json').read_text(encoding='utf-8'))
        L5 = {l['id']: l['start'] for l in tl['lines']}
        c3, c5, end = L5['l3'] - .05, L5['l5'] - .05, tl['end'] + .3
        c4 = L5['l4'] - .05
        # only source ranges where the screen fit holds (green leak at 0-0.4 s and 5-7.5 s while the finger swipes):
        # hook+l2 hesitation 18.3 s+ · l3 0.6 s+ · l4 7.6 s+ · l5+l6 confident press at 13.78, 'sim' through the end card
        sample([(18.3, 18.3 + c3, -1), (0.6, 0.6 + c4 - c3, -1), (7.6, 7.6 + c5 - c4, -1), (12.9, 12.9 + end - c5, 13.78)],
               OUT / '_preview/broll_v05_a11_base.mp4')
    else:
        v = [float(x) for x in sys.argv[2:]] or [25.6, 28.2, -1, 13.1, 14.6, 13.78]
        sample([tuple(v[i:i + 3]) for i in range(0, len(v), 3)])
