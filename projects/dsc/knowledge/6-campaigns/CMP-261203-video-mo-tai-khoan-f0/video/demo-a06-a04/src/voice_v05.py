"""V05 narration: script V05.2 (script_v05.json), voice Leda/punchy chosen at V04 (no re-audition).

Same method as V04 round 4: one take per line (one consistent voice), model QA per take (review_take.py),
item pauses opened inside the take at real word gaps (open_pauses), 'natural' lines kept as one breath.

  python3 src/voice_v05.py            # A06 + A04 -> audio/vo_<c>_v05/l*.wav + timeline.json/.js
  python3 src/voice_v05.py a04        # one concept (a06 a04 a11 a05 a02)
Delete audio/vo_<c>_v05/<id>_raw.wav to force a new take for that line.
"""
import json
import re
import sys
from pathlib import Path

import voice_v04 as v4

ROOT = Path(__file__).resolve().parent
SCRIPT = json.loads((ROOT / 'script_v05.json').read_text(encoding='utf-8'))
GAP, CTA_GAP = .45, 1.3
PAUSE_AFTER = {':': .42, '?': .45, '.': .42, '!': .42, '…': .4}
COMMA_PAUSE = .3   # list commas ('Lờ-ô, A-tê-ô, A-tê-xê'): user 03/12 heard no pause at all


def spoken(text):
    return text.replace('DSC', SCRIPT['dsc_spoken'])


def segments(text, comma=False):
    """Split at : ? . ! … (and , for list lines) so each item gets a fixed pause (Gemini TTS barely pauses there)."""
    out, buf = [], ''
    for tok in re.split(r'([:?.!…,])' if comma else r'([:?.!…])', text):
        buf += tok
        if tok in PAUSE_AFTER or (comma and tok == ','):
            if buf.strip():
                out.append([buf.strip(), PAUSE_AFTER.get(tok, COMMA_PAUSE)])
            buf = ''
    if buf.strip():
        out.append([buf.strip(), 0])
    out[-1][1] = 0
    return [tuple(x) for x in out]


def build(concept):
    voice, style = SCRIPT['voice']
    cfg = SCRIPT[concept]
    folder = ROOT / 'audio' / f'vo_{concept}_v05'
    folder.mkdir(parents=True, exist_ok=True)
    cursor, lines = .1, []
    for i, (lid, text) in enumerate(cfg['lines']):
        say = spoken(cfg.get('say', {}).get(lid, text))
        raw, target = folder / f'{lid}_raw.wav', folder / f'{lid}.wav'
        if not raw.exists():
            v4.checked_take(say, voice, style, raw)
        parts = [(say, 0)] if lid in cfg.get('natural', []) else segments(say)
        if len(parts) > 1:
            cuts = v4.open_pauses(raw, target, parts)
            print(f'  {lid} pauses at ' + ', '.join(f'{t:.2f}s({d:.0f}dB)' for t, d in cuts), flush=True)
        else:
            v4.trim_edges(raw, target)
        dur = v4.duration(target)
        lines.append({'id': lid, 'text': text, 'spoken': say, 'start': round(cursor, 3), 'dur': round(dur, 3),
                      'sps': round(v4.syllables(say) / dur, 2), 'file': f'audio/vo_{concept}_v05/{lid}.wav'})
        print(f'{concept} {lid}: {dur:.2f}s -> {lines[-1]["sps"]} âm tiết/s', flush=True)
        cursor += dur + (GAP if i < len(cfg['lines']) - 1 else CTA_GAP)
    for lid, alt in cfg.get('say_alt', {}).items():   # audition take for a reading still to be chosen (not in timeline)
        say, raw, target = spoken(alt), folder / f'{lid}_alt_raw.wav', folder / f'{lid}_alt.wav'
        if not raw.exists():
            v4.checked_take(say, voice, style, raw)
        parts = [(say, 0)] if lid in cfg.get('natural', []) else segments(say)
        v4.open_pauses(raw, target, parts) if len(parts) > 1 else v4.trim_edges(raw, target)
        print(f'{concept} {lid} alt: {v4.duration(target):.2f}s', flush=True)
    data = {'voice': voice, 'style': style, 'model': 'gemini-2.5-flash-tts', 'source': 'tts', 'script': 'V05.2',
            'lines': lines, 'end': round(cursor, 3)}
    (folder / 'timeline.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    (folder / 'timeline.js').write_text('window.VO=' + json.dumps(data, ensure_ascii=False) + ';', encoding='utf-8')
    print(f'{concept} v05 end {cursor:.2f}s', flush=True)


def one_take(concept):
    """Whole script in ONE TTS call, then cut into lines at the word gaps (user 03/12: line-by-line takes sounded like two
    different speakers). Inner pauses (? … and list commas) are widened inside each line; line gaps come from the timeline."""
    import numpy as np
    voice, style = SCRIPT['voice']
    cfg = SCRIPT[concept]
    folder = ROOT / 'audio' / f'vo_{concept}_v05'
    folder.mkdir(parents=True, exist_ok=True)
    says = [spoken(cfg.get('say', {}).get(lid, text)) for lid, text in cfg['lines']]
    segs = []   # (text, pause_after, line_index, is_line_end)
    for li, ((lid, _), say) in enumerate(zip(cfg['lines'], says)):
        parts = [[say, 0]] if lid in cfg.get('natural', []) else [list(x) for x in segments(say, lid in cfg.get('comma', []))]
        for k, (txt, pz) in enumerate(parts):
            segs.append((txt, pz, li, k == len(parts) - 1))
    full = ' '.join(says)
    raw = folder / 'take_raw.wav'
    if not raw.exists():
        v4.checked_take(full, voice, style, raw)
    x, sr = v4.read_wav(raw)
    hop = int(.01 * sr)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    db = 20 * np.log10(env / (env.max() + 1e-9) + 1e-9)
    sm = np.convolve(db, np.ones(3) / 3, mode='same')
    on = np.flatnonzero(db > -35)
    a, b = on[0], on[-1] + 1
    syl = [v4.syllables(t) for t, *_ in segs]
    total = sum(syl)
    # silent runs (< -32 dB rel. peak for >= 60 ms) = candidate gaps
    quiet = sm < -32
    runs, i = [], a
    while i < b:
        if quiet[i]:
            j = i
            while j < b and quiet[j]: j += 1
            if j - i >= 6: runs.append((i, j))
            i = j
        else:
            i += 1

    def pick(exp, lo, hi, prefer_long):
        cand = [r for r in runs if r[0] >= lo and r[1] <= hi]
        if not cand:
            return None
        # line ends: the longest pause near the expected spot wins (between sentences the reader breathes)
        score = lambda r: (r[1] - r[0]) * (2.0 if prefer_long else .6) - abs((r[0] + r[1]) / 2 - exp) / 8
        return max(cand, key=score)
    cum, prev, cuts = 0, a + 15, []
    for k in range(len(segs) - 1):
        cum += syl[k]
        exp = a + (b - a) * cum / total
        win = (1.4 if segs[k][3] else .5) / .01
        r = pick(exp, max(prev, int(exp - win)), min(b - 10, int(exp + win)), segs[k][3])
        if r is None:   # no clean silence: fall back to the quietest dip
            lo, hi = max(prev, int(exp - win)), min(b - 10, int(exp + win))
            idx = np.arange(lo, hi); c = int(idx[np.argmin(sm[lo:hi] + 10 * np.abs(idx - exp) / win)]); r = (c, c + 1)
        cuts.append(r)
        prev = r[1] + 15
    f = int(.008 * sr)

    def piece(s0, s1):
        y = x[s0:s1].copy()
        if len(y) > 2 * f:
            y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        return y
    n = len(segs)
    starts = [max(0, a * hop - int(.03 * sr))] + [cuts[k][1] * hop - int(.02 * sr) for k in range(n - 1)]
    ends = [cuts[k][0] * hop + int(.03 * sr) for k in range(n - 1)] + [min(len(x), b * hop + int(.05 * sr))]
    cursor, lines, k = .1, [], 0
    for li, (lid, text) in enumerate(cfg['lines']):
        out = []
        while True:
            start, end = starts[k], ends[k]
            out.append(piece(start, end))
            txt, pz, _, last = segs[k]
            k += 1
            if last:
                break
            out.append(np.zeros(int(pz * sr)))
        target = folder / f'{lid}.wav'
        v4.write_wav(target, np.concatenate(out), sr)
        v4.trim_edges(target, target)
        dur = v4.duration(target)
        say = says[li]
        lines.append({'id': lid, 'text': text, 'spoken': say, 'start': round(cursor, 3), 'dur': round(dur, 3),
                      'sps': round(v4.syllables(say) / dur, 2), 'file': f'audio/vo_{concept}_v05/{lid}.wav'})
        print(f'{concept} {lid}: {dur:.2f}s -> {lines[-1]["sps"]} âm tiết/s', flush=True)
        cursor += dur + (GAP if li < len(cfg['lines']) - 1 else CTA_GAP)
    data = {'voice': voice, 'style': style, 'model': 'gemini-2.5-flash-tts', 'source': 'tts-one-take', 'script': 'V05.4',
            'lines': lines, 'end': round(cursor, 3)}
    (folder / 'timeline.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    (folder / 'timeline.js').write_text('window.VO=' + json.dumps(data, ensure_ascii=False) + ';', encoding='utf-8')
    print(f'{concept} one-take end {cursor:.2f}s', flush=True)


def verify(concept):
    """Model transcript of every cut line vs its text (catches a cut in the wrong word gap)."""
    from review_take import review
    for l in json.loads((ROOT / f'audio/vo_{concept}_v05/timeline.json').read_text(encoding='utf-8'))['lines']:
        d = json.loads(review(ROOT / l['file'], l['spoken'])); d = d[0] if isinstance(d, list) else d
        print(f"  verify {l['id']}: missing={d.get('missing_words')} extra={d.get('extra_or_repeated')} · {d.get('transcript')}", flush=True)


if __name__ == '__main__':
    for c in (sys.argv[1:] or ['a06', 'a04']):
        if SCRIPT[c].get('one_take'):
            one_take(c); verify(c)
        else:
            build(c)
