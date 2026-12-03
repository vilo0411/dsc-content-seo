"""V04 narration (Gemini TTS): faster, plainer delivery; DSC spoken quickly as "Đi-ét-si"; script from script_v04.json.

Feedback 02/12/2026: V03 voice too slow and mannered (~3.0-3.2 syllables/s); DSC spelled slowly "đê ét xê";
"Bắt đầu cùng DSC" does not say start what. The user approves voice samples BEFORE the full narration is built.

  python3 src/voice_v04.py audition                 # step 1: short samples per voice/style -> voice_samples/v04_aud_*.wav
  python3 src/voice_v04.py tts <VOICE> <STYLE>      # step 2 (after approval): full A06 + A04 narration
All calls need GCP_SA_KEY (service account JSON) in the repo .env.
"""
import base64
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPT = json.loads((ROOT / 'script_v04.json').read_text(encoding='utf-8'))
TARGET_SPS = 4.6      # syllables/s target (V03 measured 3.0-3.2)
MAX_TEMPO = 1.15      # small safety speed-up only; pace should come from the read itself
GAP, CTA_GAP = .45, 1.3
# Short prompts: long ones were sometimes read aloud by the model. Pace comes from speakingRate (API-supported).
STYLES = {
    'natural': ('Fast, natural Vietnamese ad voice. Confident and warm, plain intonation, not cutesy, not drawling.', 1.2),
    'punchy': ('Fast, crisp, upbeat Vietnamese ad voice. Excited but natural, not theatrical.', 0.9),  # 1.25 read 5+ syll/s: too dense (refs 3.3-3.6)
}
AUDITION = [('Laomedeia', 'natural'), ('Laomedeia', 'punchy'), ('Kore', 'natural'), ('Aoede', 'natural'), ('Leda', 'punchy')]
AUDITION_TEXT = ('Bắt đầu đầu tư chứng khoán cùng Đi-ét-si, có đủ ba thứ này. '
                 'Hai: tài khoản đầu tư mô phỏng. Đặt lệnh như thật, sai cũng không mất đồng nào. '
                 'Mở tài khoản chứng khoán Đi-ét-si ngay!')


def spoken(text):
    return text.replace('DSC', SCRIPT['dsc_spoken'])


def syllables(text):
    return len(re.findall(r'\w+', text))


def duration(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)]))


COUNTER_PAUSE = .42   # "Một: ... / Hai: ... / Ba: ..." -> count, beat, then the point (user feedback 02/12)
SENTENCE_PAUSE = (.38, .5)   # reference ads (LPS, Vietcap) pause 0.4-0.7 s between items   # pauses at . ? ! become at least/at most this; comma-level pauses (<0.12 s) untouched


def read_wav(path):
    import wave
    import numpy as np
    with wave.open(str(path)) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1)
    return x, sr


def write_wav(path, x, sr):
    import wave
    import numpy as np
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes())


def shape_pauses(src, dst, text):
    """Trim edges; give the counter word and sentence ends a deliberate pause instead of squeezing every gap."""
    import numpy as np
    x, sr = read_wav(src)
    hop = int(.01 * sr)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    loud = 20 * np.log10(env / 32768 + 1e-9) > -38
    idx = np.flatnonzero(loud)
    if not len(idx):
        raise SystemExit(f'silent take: {src}')
    a, b = idx[0], idx[-1] + 1
    runs, i = [], a
    while i < b:  # internal silent runs (in 10 ms frames)
        if not loud[i]:
            j = i
            while j < b and not loud[j]:
                j += 1
            runs.append((i, j)); i = j
        else:
            i += 1
    counter = bool(re.match(r'^(Một|Hai|Ba)\s*:', text))
    out, cur, first = [], a * hop, True
    for i, j in runs:
        dur = (j - i) * hop / sr
        if counter and first and i * hop / sr < 1.0:
            target = COUNTER_PAUSE
        elif dur >= .12:
            target = min(max(dur, SENTENCE_PAUSE[0]), SENTENCE_PAUSE[1])
        else:
            target = dur
        first = False
        out.append(x[cur:i * hop + hop]); out.append(np.zeros(max(0, int(target * sr) - 2 * hop))); cur = j * hop - hop
    out.append(x[cur:b * hop])
    y = np.concatenate(out)
    fade = int(.008 * sr)
    y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    write_wav(dst, y, sr)
    return 1.0


tighten = shape_pauses  # same call sites: (src, dst, text) -> tempo factor (1.0: pace now comes from speakingRate)


def tts(text, voice, style, out):
    import requests
    from gtts_cloud import _token, API
    token, project = _token()
    r = requests.post(f'{API}/text:synthesize', json={
        'input': {'text': text, 'prompt': STYLES[style][0]},
        'voice': {'languageCode': 'vi-VN', 'name': voice, 'modelName': 'gemini-2.5-flash-tts'},
        'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 48000, 'speakingRate': STYLES[style][1]}},
        headers={'Authorization': f'Bearer {token}', 'x-goog-user-project': project}, timeout=120)
    if r.status_code != 200:
        raise SystemExit(f'TTS HTTP {r.status_code}: {r.text[:200]}')
    out.write_bytes(base64.b64decode(r.json()['audioContent']))


def checked_take(text, voice, style, raw, attempts=3):
    """Generate until the model review finds no extra/missing words and 'đi ét si' pronunciation."""
    from review_take import review
    for n in range(attempts):
        if not raw.exists():
            tts(text, voice, style, raw)
        verdict = review(raw, text)
        data = json.loads(verdict)
        data = data[0] if isinstance(data, list) else data
        brand = str(data.get('brand_pronunciation', '')).lower()
        empty = lambda v: str(v).strip().lower() in ('', 'none', 'null', '[]', 'n/a', 'false')
        brand_ok = ('Đi-ét-si' not in text) or ('ê' not in brand)
        ok = empty(data.get('extra_or_repeated')) and empty(data.get('missing_words')) and brand_ok \
            and (syllables(text) < 4 or syllables(text) / duration(raw) > (2.0 if syllables(text) < 8 else 2.8))  # single words: edge silence skews rate
        print(f'  {voice}/{style} try {n + 1}: {"OK" if ok else "FAIL"} · {brand} · {data.get("pace")} · {data.get("notes")}', flush=True)
        if ok:
            return data
        raw.unlink()
    raise SystemExit(f'{voice}/{style}: no take passed QA for: {text}')


def audition():
    out = ROOT.parent / 'voice_samples'
    out.mkdir(exist_ok=True)
    rows = []
    for voice, style in AUDITION:
        raw = out / f'v04_aud_{voice}_{style}_raw.wav'
        qa = checked_take(AUDITION_TEXT, voice, style, raw)
        dst = out / f'v04_aud_{voice}_{style}.wav'
        tempo = tighten(raw, dst, AUDITION_TEXT)
        sps = syllables(AUDITION_TEXT) / duration(dst)
        rows.append({'voice': voice, 'style': style, 'file': f'voice_samples/{dst.name}', 'sps': round(sps, 2),
                     'raw_sps': round(syllables(AUDITION_TEXT) / duration(raw), 2), 'tempo': round(tempo, 3), 'qa': qa})
        print(f'{voice}/{style}: {sps:.2f} âm tiết/s (gốc {rows[-1]["raw_sps"]}, x{tempo:.2f})', flush=True)
    (out / 'v04_auditions.json').write_text(json.dumps({'text': AUDITION_TEXT, 'takes': rows}, ensure_ascii=False, indent=2), encoding='utf-8')


PAUSE_AFTER = {':': .42, '?': .45, '.': .42, '!': .42, ',': .3}


def segments(text, comma_list=False):
    """Split at sentence marks (and commas for short lists) so every item gets a real, fixed pause.
    Gemini TTS barely pauses between 'Sợ mất tiền? Sợ không biết gì?' or 'Học, tập, hỏi'; [short pause] tags do nothing."""
    marks = r'[:?.!,]' if comma_list else r'[:?.!]'
    out, buf = [], ''
    for tok in re.split(f'({marks})', text):
        buf += tok
        if re.fullmatch(marks, tok):
            if buf.strip():
                out.append([buf.strip(), PAUSE_AFTER[tok]])
            buf = ''
    if buf.strip():
        out.append([buf.strip(), 0])
    out[-1][1] = 0
    return [tuple(x) for x in out]


def trim_edges(src, dst, below_peak_db=35, pad=.04):
    """Cut leading/trailing silence relative to the take's own peak (quiet words stay intact), keep a short pad."""
    import numpy as np
    x, sr = read_wav(src)
    hop = int(.005 * sr)
    env = np.array([np.abs(x[i:i + hop]).max() for i in range(0, len(x), hop)])
    on = np.flatnonzero(20 * np.log10(env / (env.max() + 1e-9) + 1e-9) > -below_peak_db)
    a = max(0, on[0] * hop - int(pad * sr)); b = min(len(x), (on[-1] + 1) * hop + int(pad * sr))
    y = x[a:b].copy()
    f = int(.006 * sr)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    write_wav(dst, y, sr)


def join(clips, dst):
    import numpy as np
    pieces, sr = [], 48000
    for path, pause in clips:
        x, sr = read_wav(path)
        pieces += [x, np.zeros(int(pause * sr))]
    write_wav(dst, np.concatenate(pieces), sr)


def open_pauses(src, dst, parts, search=.45):
    """Insert the item pauses into a single take. For each boundary between parts, look near its syllable-proportional
    position for the quietest stretch (word gap) and widen it to the wanted pause. Returns [(time_s, gap_db_rel_peak)]."""
    import numpy as np
    x, sr = read_wav(src)
    hop = int(.01 * sr)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    db = 20 * np.log10(env / (env.max() + 1e-9) + 1e-9)
    sm = np.convolve(db, np.ones(3) / 3, mode='same')
    on = np.flatnonzero(db > -35)
    a, b = on[0], on[-1] + 1
    syl = [syllables(p) for p, _ in parts]
    total = sum(syl)
    cuts, prev, cum = [], a + 15, 0
    for k in range(len(parts) - 1):
        cum += syl[k]
        exp = a + (b - a) * cum / total
        lo, hi = max(prev, int(exp - search / .01)), min(b - 10, int(exp + search / .01))
        idx = np.arange(lo, hi)
        score = sm[lo:hi] + 12 * np.abs(idx - exp) / (search / .01)
        c = int(idx[np.argmin(score)])
        thr = sm[c] + 4                     # quiet run around the dip
        r0, r1 = c, c + 1
        while r0 > lo and sm[r0 - 1] <= thr: r0 -= 1
        while r1 < hi and sm[r1] <= thr: r1 += 1
        cuts.append((r0, r1, parts[k][1], float(sm[c])))
        prev = r1 + 15
    out, cur, f = [], a * hop - int(.03 * sr), int(.008 * sr)
    cur = max(0, cur)
    for r0, r1, pause, _ in cuts:
        m0, m1 = (r0 + r1) // 2 * hop, (r0 + r1) // 2 * hop   # cut in the middle of the quiet run
        seg = x[cur:m0].copy(); seg[-f:] *= np.linspace(1, 0, f)
        out += [seg, np.zeros(int(max(pause - (r1 - r0) * .01, .05) * sr))]
        cur = m1
        nxt = x[cur:].copy(); nxt[:f] *= np.linspace(0, 1, f); x = np.concatenate([x[:cur], nxt])
    end = min(len(x), b * hop + int(.05 * sr))
    seg = x[cur:end].copy(); seg[-f:] *= np.linspace(1, 0, f)
    out.append(seg)
    write_wav(dst, np.concatenate(out), sr)
    return [(r0 * .01, d) for r0, _, _, d in cuts]


def build(concept, voice, style):
    v3 = json.loads((ROOT / f'audio/vo_{concept}_finalv3/timeline.json').read_text(encoding='utf-8'))
    overrides = SCRIPT[concept].get('lines', {})
    folder = ROOT / 'audio' / f'vo_{concept}_v04'
    folder.mkdir(exist_ok=True)
    cursor, lines = .1, []
    for i, line in enumerate(v3['lines']):
        text = overrides.get(line['id'], line['text'])
        say = spoken(text)
        target = folder / f"{line['id']}.wav"
        parts = segments(say, line['id'] in SCRIPT[concept].get('comma_lists', []))
        if line['id'] in SCRIPT[concept].get('natural', []):  # read as one breath, no inserted pauses
            parts = [(say, 0)]
        raw = folder / f"{line['id']}_raw.wav"
        if not raw.exists():  # one take per line: one consistent voice (per-item takes sounded like spliced speakers)
            checked_take(say, voice, style, raw)
        cuts = open_pauses(raw, target, parts)
        if cuts:
            print(f"  {line['id']} pauses at " + ', '.join(f'{t:.2f}s({d:.0f}dB)' for t, d in cuts), flush=True)
        tempo = 1.0
        dur = duration(target)
        lines.append({'id': line['id'], 'text': text, 'spoken': say, 'start': round(cursor, 3), 'dur': round(dur, 3),
                      'tempo': round(tempo, 3), 'sps': round(syllables(say) / dur, 2), 'file': f"audio/vo_{concept}_v04/{line['id']}.wav"})
        print(f"{concept} {line['id']}: {dur:.2f}s x{tempo:.2f} -> {lines[-1]['sps']} âm tiết/s", flush=True)
        cursor += dur + (GAP if i < len(v3['lines']) - 1 else CTA_GAP)
    data = {'voice': voice, 'style': style, 'model': 'gemini-2.5-flash-tts', 'source': 'tts', 'lines': lines, 'end': round(cursor, 3)}
    (folder / 'timeline.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    (folder / 'timeline.js').write_text('window.VO=' + json.dumps(data, ensure_ascii=False) + ';', encoding='utf-8')
    print(f'{concept} v04 end {cursor:.2f}s (V03 {v3["end"]:.2f}s)', flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'audition':
        audition()
    elif sys.argv[1] == 'tts':
        for concept in ('a06', 'a04'):
            build(concept, sys.argv[2], sys.argv[3])
