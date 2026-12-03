"""Fit the V04 narration to a music track's beat grid.

1. Beat tracking (numpy only): spectral-flux onset envelope -> tempo by autocorrelation, refined by comb fit over the
   whole track (stock tracks are DAW-made, constant tempo) -> beat phase. Downbeat = the bar phase with the strongest
   harmony change + low-end onsets. Section jumps = bars whose loudness rises >= 1.5 dB over the previous two bars.
2. Placement: every line (= scene change, visuals key off line starts) starts on a beat; the CTA line starts on a
   downbeat. The script searches the track for the excerpt start that needs the least added waiting and puts the CTA on
   a strong section (drop/chorus) when it can.

  python3 src/beat_fit.py <concept a06|a04> <track id e.g. 158> [--drop] [--ver v05]
  -> audio/vo_<concept>_v04/timeline_mk<id>.json/.js (beat-aligned copy) + beatfit_mk<id>.json (report)
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SR, HOP = 22050, 256
FPS = SR / HOP
LEAD = .1            # first line starts 0.1 s into the video, on a downbeat
MIN_GAP = .45        # shortest pause between lines (reference ads: 0.4-0.7 s); lines then snap to the 8th-note grid
CTA_TAIL = 1.3       # music + end card after the CTA line
VER = sys.argv[sys.argv.index('--ver') + 1] if '--ver' in sys.argv else 'v04'   # narration folder audio/vo_<c>_<VER>
ENTER_AFTER = .2     # track enters this long after the hook line ends; voice follows half a beat later


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def analyse(path):
    x = load(path)
    win = 2048
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::HOP] * np.hanning(win)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    f = np.fft.rfftfreq(win, 1 / SR)
    logm = np.log1p(mag * 10)
    onset = np.maximum(np.diff(logm, axis=0), 0).sum(1)
    onset = np.concatenate([[0], onset])
    onset = (onset - onset.mean()) / (onset.std() + 1e-9)
    low = np.concatenate([[0], np.maximum(np.diff(logm[:, f < 150], axis=0), 0).sum(1)])
    # tempo: autocorrelation in 90-150 BPM, then fine comb search
    ac = np.correlate(onset, onset, 'full')[len(onset) - 1:]
    lags = np.arange(len(ac))
    ok = (lags > FPS * 60 / 150) & (lags < FPS * 60 / 90)
    period = lags[ok][np.argmax(ac[ok])] / FPS
    best = (-1e9, period, 0)
    n = len(onset)
    for p in np.linspace(period * .985, period * 1.015, 301):
        for ph in np.linspace(0, p, 48, endpoint=False):
            idx = np.round((ph + np.arange(0, n / FPS - ph, p)) * FPS).astype(int)
            idx = idx[idx < n]
            score = onset[idx].mean()
            if score > best[0]:
                best = (score, p, ph)
    _, period, phase = best
    # refine phase finely
    phs = np.linspace(phase - period / 8, phase + period / 8, 81)
    def sc(ph):
        idx = np.round((ph + np.arange(0, n / FPS - abs(ph), period)) * FPS).astype(int)
        idx = idx[(idx >= 0) & (idx < n)]
        return onset[idx].mean()
    phase = phs[np.argmax([sc(p) for p in phs])] % period
    # frame i is a window starting at i*HOP; its centre (+win/2) is where the onset actually sits
    beats = phase + np.arange(0, n / FPS - phase, period) + win / 2 / SR
    # downbeat: chroma change + low-end onset at the beat, summed per bar phase
    pc = np.zeros((len(frames), 12))
    band = (f > 80) & (f < 2000)
    midi = np.round(69 + 12 * np.log2(f[band] / 440)).astype(int) % 12
    for k in range(12):
        pc[:, k] = (mag[:, band][:, midi == k] ** 2).sum(1)
    pc /= pc.sum(1, keepdims=True) + 1e-9
    bi = np.clip(np.round((beats - win / 2 / SR) * FPS).astype(int), 0, len(pc) - 1)
    seg = [pc[bi[i]:bi[i + 1]].mean(0) if bi[i + 1] > bi[i] else pc[bi[i]] for i in range(len(bi) - 1)] + [pc[bi[-1]]]
    seg = np.array(seg)
    change = np.concatenate([[0], np.abs(np.diff(seg, axis=0)).sum(1)])
    lowb = low[bi] / (low.std() + 1e-9)
    strength = [(change[k::4].mean() + .3 * lowb[k::4].mean()) for k in range(4)]
    db = int(np.argmax(strength))
    downbeats = beats[db::4]
    # loudness per bar and section jumps
    rms = np.sqrt((frames ** 2).mean(1))
    di = np.clip(np.round((downbeats - win / 2 / SR) * FPS).astype(int), 0, len(rms) - 1)
    bar_db = np.array([20 * np.log10(rms[di[i]:di[i + 1]].mean() + 1e-9) for i in range(len(di) - 1)] + [-99])
    jumps = [float(downbeats[i]) for i in range(2, len(bar_db)) if bar_db[i] - bar_db[i - 2:i].mean() >= 1.5]
    return {'bpm': round(60 / period, 2), 'period': period, 'beats': beats, 'downbeats': downbeats,
            'bar_db': bar_db, 'jumps': jumps, 'duration': len(x) / SR}


def fit(concept, track, drop=False):
    """Place lines on the track's 8th-note grid with natural pauses (>= MIN_GAP, like the reference ads: 0.4-0.7 s).

    drop=True (Vietcap-style transition, reference vietcap_youtube_context_11): line 1 (problem) runs over a soft pad;
    the track enters on a downbeat inside the pause after line 1 and the solution line starts half a beat later,
    so music and voice never hit at the same instant."""
    tl = json.loads((ROOT / f'audio/vo_{concept}_{VER}/timeline.json').read_text(encoding='utf-8'))
    a = analyse(ROOT.parent / f'assets/music/mk_{track}.mp3')
    beats, downs, per = a['beats'], a['downbeats'], a['period']
    eighths = np.sort(np.concatenate([beats, beats + per / 2]))
    durs = [l['dur'] for l in tl['lines']]
    need = sum(durs) + len(durs) * (MIN_GAP + per / 2) + CTA_TAIL + 2
    loud_ref = np.percentile(a['bar_db'][a['bar_db'] > -90], 60)
    best = None
    for off in downs:
        if drop:
            t_enter = LEAD + durs[0] + ENTER_AFTER      # video time where the track enters (= track time off)
            zero = t_enter
        else:
            zero = LEAD                                   # video LEAD = track downbeat off
        if off - zero < 0 or off + need > a['duration']:
            continue
        grid = eighths[eighths >= off - 1e-6] - off + zero
        grid_down = downs[downs >= off - 1e-6] - off + zero
        starts, wait = [LEAD], 0.0
        cursor = LEAD + durs[0] + MIN_GAP
        if drop:
            starts.append(zero + per / 2)
            cursor = starts[-1] + durs[1] + MIN_GAP
        for i in range(len(starts), len(durs)):
            g = grid_down if i == len(durs) - 1 else grid
            s = g[g >= cursor - 1e-6][0]
            if i == len(durs) - 1 and s - cursor > 2 * per:   # CTA may wait up to two beats for a downbeat (a beat of air before the CTA)
                s = grid[grid >= cursor - 1e-6][0]
            wait += s - cursor
            starts.append(float(s))
            cursor = s + durs[i] + MIN_GAP
        cta_track = starts[-1] - zero + off
        cta_down = any(abs(cta_track - d) < .02 for d in downs)
        cta_jump = any(abs(cta_track - j) < per * 4.5 and j <= cta_track + .02 for j in a['jumps'])
        enter_jump = drop and any(abs(off - j) < .02 for j in a['jumps'])
        bars_used = (downs >= off) & (downs < off + cursor)
        loud = a['bar_db'][:len(downs)][bars_used].mean() if bars_used.any() else -99
        cost = wait + (0 if cta_down else 1.0) + (0 if cta_jump else .6) + max(0, loud_ref - loud) * .3 - (.8 if enter_jump else 0)
        if best is None or cost < best['cost']:
            best = dict(cost=cost, off=float(off), zero=zero, starts=starts, wait=wait, cta_down=cta_down,
                        cta_jump=cta_jump, enter_jump=enter_jump)
    out = dict(tl)
    out['lines'] = [dict(l, start=round(s, 3)) for l, s in zip(tl['lines'], best['starts'])]
    out['end'] = round(best['starts'][-1] + durs[-1] + CTA_TAIL, 3)
    out['music'] = {'track': track, 'offset': round(best['off'] - best['zero'], 3), 'bpm': a['bpm'],
                    'enter_t': round(best['zero'], 3) if drop else None}
    folder = ROOT / f'audio/vo_{concept}_{VER}'
    sfx = '_drop' if drop else ''
    (folder / f'timeline_mk{track}{sfx}.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    (folder / f'timeline_mk{track}{sfx}.js').write_text('window.VO=' + json.dumps(out, ensure_ascii=False) + ';', encoding='utf-8')
    rel = eighths - best['off'] + best['zero']
    timed = best['starts'][1:] if drop else best['starts']
    gaps = [round(b - (a_ + d), 2) for a_, b, d in zip(best['starts'], best['starts'][1:], durs)]
    report = {'concept': concept, 'track': track, 'bpm': a['bpm'], 'music_start_s': round(best['off'] - best['zero'], 2),
              'drop': drop, 'enter_t': round(best['zero'], 3) if drop else None, 'enter_on_section_rise': bool(best['enter_jump']),
              'lines_on_grid': f"{sum(np.min(np.abs(rel - s)) < .02 for s in timed)}/{len(timed)}", 'gaps_s': gaps,
              'cta_on_downbeat': best['cta_down'], 'cta_on_section_rise': best['cta_jump'],
              'added_wait_s': round(best['wait'], 2), 'end_s': out['end'],
              'beats_in_video': [round(float(b), 3) for b in (beats - best['off'] + best['zero']) if 0 <= b <= out['end']],
              'downbeats_in_video': [round(float(b), 3) for b in (downs - best['off'] + best['zero']) if 0 <= b <= out['end']]}
    (folder / f'beatfit_mk{track}{sfx}.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print({k: v for k, v in report.items() if 'beats' not in k}, flush=True)
    return report


if __name__ == '__main__':
    fit(sys.argv[1], sys.argv[2], drop='--drop' in sys.argv)
