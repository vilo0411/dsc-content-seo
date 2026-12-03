"""V04 ad bed: bright 124 BPM pop/house groove synced to the V04 narration timeline.

Why (analyze_music.py on the V03 bed): ~80% of energy sat below 250 Hz (kick + sub bass), centroid 453 Hz,
mid/presence <2%. Under -15 dB + hard ducking only the low thumps survived, so it read as dark/heavy.
V04: light kick and bass, energy moved to 1-8 kHz (claps, shaker 16ths, open hats, marimba-like 16th arp,
detuned chord stabs pumping on the beat), crash on the reveal line, riser + short break into the CTA drop,
bell hook on the CTA. Major key (D), I-V-vi-IV. Everything is synthesized in numpy: no third-party audio.

  python3 src/music_v04.py a06|a04   -> voice_samples/v04_bed_<concept>.wav (length = timeline end + 1.5 s)
"""
import json
import sys
from pathlib import Path

import numpy as np
from audio_gen import SR, write, note, hp_fast, lp_fast

ROOT = Path(__file__).resolve().parent
BPM = 124
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [[62, 66, 69], [61, 64, 69], [62, 66, 71], [62, 67, 71]]  # D  A/C#  Bm  G (close voicing around D4)
ROOTS = [38, 45, 47, 43]                                          # D2 A2 B2 G2
rng = np.random.default_rng(124)


def tone(freq, dur, harmonics=1, decay=6.0, detune=0.0):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for h in range(1, harmonics + 1):
        if freq * h > SR / 2.2:
            break
        x += np.sin(2 * np.pi * freq * (1 + detune) * h * t) / h  # band-limited saw when harmonics > 1
    return x * np.exp(-t * decay)


def build(concept):
    tl = json.loads((ROOT / f'audio/vo_{concept}_v04/timeline.json').read_text(encoding='utf-8'))
    starts = {l['id']: l['start'] for l in tl['lines']}
    length = tl['end'] + 1.5
    n = int(length * SR)
    L, R = np.zeros(n), np.zeros(n)

    def add(t, x, gain=1.0, pan=0.0):
        s = int(round(t * SR))
        if s >= n or s + len(x) <= 0:
            return
        x = x[max(0, -s):]
        s = max(0, s)
        k = min(len(x), n - s)
        L[s:s + k] += x[:k] * gain * (1 - max(0, pan))
        R[s:s + k] += x[:k] * gain * (1 + min(0, pan))

    # grid phase: put a downbeat exactly on the CTA line so the drop lands with "Mở tài khoản..."
    t_cta = starts['l7'] - .05
    t_reveal = starts['l2']
    phase = t_cta % BAR
    first = phase - BAR * np.ceil(phase / BAR)
    brk0, brk1 = t_cta - BEAT, t_cta          # one-beat break (no kick/bass) before the drop
    beats = np.arange(first, length, BEAT)

    for b, t0 in enumerate(beats):
        if t0 < -BEAT:
            continue
        bar = int(np.floor((t0 - first) / BAR + 1e-6))
        chord, root = CHORDS[bar % 4], ROOTS[bar % 4]
        in_break = brk0 - .01 <= t0 < brk1 - .01
        post = t0 >= t_cta - .01
        beat_in_bar = int(round((t0 - first) / BEAT)) % 4

        # kick: short, light, high-passed body (V03 kick was the main source of the dark low end)
        if not in_break:
            tk = np.arange(int(.16 * SR)) / SR
            kick = np.sin(2 * np.pi * (60 * tk + 90 * (1 - np.exp(-tk * 40)) / 40)) * np.exp(-tk * 26)
            kick += hp_fast(rng.standard_normal(len(tk)), 3000) * np.exp(-tk * 300) * .25  # beater click
            add(t0, kick, .22)
        # clap on 2 and 4
        if beat_in_bar in (1, 3) and not in_break:
            tc = np.arange(int(.22 * SR)) / SR
            nz = rng.standard_normal(len(tc))
            body = hp_fast(lp_fast(nz, 5500), 900)
            env = sum(np.exp(-np.maximum(tc - d, 0) * 70) * (tc >= d) for d in (0, .011, .022)) / 2 + np.exp(-tc * 16) * .35
            add(t0, body * env, .28)
        # open hat on the off-beat, shaker 16ths
        to = np.arange(int(.12 * SR)) / SR
        add(t0 + BEAT / 2, hp_fast(rng.standard_normal(len(to)), 7500) * np.exp(-to * 30), .11, .3)
        for s16 in range(4):
            ts = np.arange(int(.05 * SR)) / SR
            vel = (.5, .25, .8, .3)[s16]
            add(t0 + s16 * BEAT / 4, hp_fast(rng.standard_normal(len(ts)), 8500) * np.exp(-ts * 90), .09 * vel, -.35)
        # bass: off-beat 8ths, round and quiet
        if not in_break:
            add(t0 + BEAT / 2, lp_fast(tone(note(root + 12), BEAT * .45, 6, 9), 700), .08)
        # chord stabs: detuned saws, pumping (duck right after each kick), syncopated 8ths
        for e in range(2):
            if (beat_in_bar, e) in ((0, 0),) and not post:
                continue  # leave the downbeat to the kick
            dur = BEAT * .42
            stab_l = sum(tone(note(m), dur, 10, 7, -.004) for m in chord)
            stab_r = sum(tone(note(m), dur, 10, 7, .004) for m in chord)
            g = .035 if not post else .05
            add(t0 + e * BEAT / 2, lp_fast(stab_l, 4200), g, -.5)
            add(t0 + e * BEAT / 2, lp_fast(stab_r, 4200), g, .5)
        # marimba-like 16th arpeggio two octaves up (bright hook layer)
        arp = [chord[0], chord[1], chord[2], chord[1] + 12]
        for s16 in range(4):
            m = arp[(s16 + b) % 4] + 12
            x = tone(note(m), .2, 1, 22) + .35 * tone(note(m) * 4, .2, 1, 40)
            add(t0 + s16 * BEAT / 4, x, .095 if not post else .11, (-.25, .25)[s16 % 2])
        # CTA bell hook (glock): chord tones on 8ths for the last section
        if post:
            hook = [chord[2] + 24, chord[1] + 24, chord[0] + 24, chord[1] + 24]
            for e in range(2):
                m = hook[(beat_in_bar * 2 + e) % 4]
                x = tone(note(m), .6, 1, 9) + .25 * tone(note(m) * 2.76, .6, 1, 25)
                add(t0 + e * BEAT / 2, x, .05, .15)

    # crash on the reveal line and on the CTA drop
    for t in (t_reveal, t_cta):
        tc = np.arange(int(1.8 * SR)) / SR
        add(t - .02, hp_fast(rng.standard_normal(len(tc)), 5000) * np.exp(-tc * 2.6), .09)
    # riser into the drop: filtered noise sweep + rising saw over 1 bar
    tr = np.arange(int(BAR * SR)) / SR
    sweep = hp_fast(rng.standard_normal(len(tr)), 2000) * (tr / tr[-1]) ** 2
    f = 300 * 2 ** (2 * tr / tr[-1])
    rise = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tr / tr[-1]) ** 2
    add(t_cta - BAR, sweep * .08 + rise * .03)

    # fade in 0.05 s, fade out over the last 1.2 s
    fade = np.ones(n)
    fade[:int(.05 * SR)] = np.linspace(0, 1, int(.05 * SR))
    fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
    out = ROOT.parent / 'voice_samples' / f'v04_bed_{concept}.wav'
    out.parent.mkdir(exist_ok=True)
    write(out, np.stack([L * fade, R * fade], 1))
    print(out, f'{length:.2f}s · grid phase {phase:.3f}s · CTA drop {t_cta:.2f}s', flush=True)


def pad(seconds=4.0):
    """Soft 'questioning' drone for the problem hook (reference: Vietcap IQ ad, tense drone -> upbeat at the solution).
    Key-neutral (root + fifth, no third) so it does not clash with whichever track follows."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f, g in ((55, .5), (82.5, .3), (110, .25), (165, .12)):
        x += g * np.sin(2 * np.pi * f * t * (1 + .002 * np.sin(2 * np.pi * .3 * t)))
    air = lp_fast(hp_fast(rng.standard_normal(n), 900), 3500) * .06 * (t / seconds)   # slow airy swell
    pulse = np.zeros(n)
    for k in np.arange(0, seconds, .5):                                                 # soft heartbeat-like pulse
        s = int(k * SR); m = min(int(.18 * SR), n - s)
        tt = np.arange(m) / SR
        pulse[s:s + m] += np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 22) * .35
    y = (x * (.6 + .4 * np.sin(2 * np.pi * .5 * t) ** 2) + air + pulse)
    y *= np.minimum(1, t / .25) * np.minimum(1, (seconds - t) / .4)
    out = ROOT.parent / 'voice_samples' / 'v04_hook_pad.wav'
    write(out, np.stack([y, y], 1))
    print(out)


if __name__ == '__main__':
    if sys.argv[1:2] == ['pad']:
        pad()
    else:
        for c in (sys.argv[1:] or ['a06', 'a04']):
            build(c)
