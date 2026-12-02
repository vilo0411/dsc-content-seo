"""Procedural (royalty-free, made in code) music bed + UI SFX for the DSC demo videos.

Usage:
  python demo/src/audio_gen.py music <out.wav> <seconds> [--bpm 96]
  python demo/src/audio_gen.py sfx <outdir>
Everything is synthesized with numpy: no samples, no third-party audio, so no licensing question.
"""
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000


def write(path, x):
    x = np.asarray(x, np.float32)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    peak = np.abs(x).max() or 1
    x = x / peak * 0.89
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def env_adsr(n, a=.01, d=.1, s=.6, r=.2):
    t = np.arange(n) / SR
    n = max(int(n), 0)
    e = np.ones(n) * s
    A, D, R = min(int(a * SR), n), min(int(d * SR), n), min(int(r * SR), n)
    e[:A] = np.linspace(0, 1, max(A, 1))
    e[A:A + D] = np.linspace(1, s, len(e[A:A + D]))
    if R:
        e[-R:] *= np.linspace(1, 0, len(e[-R:]))
    return e


def lowpass(x, cutoff):
    # one-pole lowpass (cutoff may be array for sweeps)
    a = np.exp(-2 * np.pi * np.asarray(cutoff, float) / SR) * np.ones_like(x)
    y = np.zeros_like(x); z = 0.0
    for i in range(len(x)):
        z = (1 - a[i]) * x[i] + a[i] * z
        y[i] = z
    return y


def lp_fast(x, cutoff):
    # FFT brickwall-ish lowpass for long signals
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def hp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (cutoff / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def music(seconds, bpm=96, seed=3):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR); L = np.zeros(n); R = np.zeros(n)
    beat = 60 / bpm; bar = 4 * beat
    # Am – F – C – G (minor-ish, calm, modern)
    prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
    bass = [45, 41, 48, 43]
    t_all = np.arange(n) / SR
    nb = int(np.ceil(seconds / bar))
    for b in range(nb):
        t0 = b * bar; i0 = int(t0 * SR); i1 = min(n, int((t0 + bar) * SR)); m = i1 - i0
        if m <= 0: break
        t = np.arange(m) / SR
        ch = prog[b % 4]
        # pad: detuned saws, slow attack, lowpassed
        pad = np.zeros(m)
        for k in ch:
            for det in (-0.08, 0.08):
                f = note(k + det)
                pad += 2 * ((t * f) % 1) - 1
        pad = lp_fast(pad, 900) * env_adsr(m, .6, .3, .85, .5) * .08
        L[i0:i1] += pad; R[i0:i1] += np.roll(pad, 240)
        # sub bass on 1 and 3
        for q in (0, 2):
            s0 = int(q * beat * SR); s1 = min(m, s0 + int(beat * 1.6 * SR))
            tt = np.arange(s1 - s0) / SR
            bs = np.sin(2 * np.pi * note(bass[b % 4] - 12) * tt) * env_adsr(s1 - s0, .01, .2, .5, .3) * .32
            L[i0 + s0:i0 + s1] += bs; R[i0 + s0:i0 + s1] += bs
        # pluck arpeggio 8ths (from bar 1 on)
        if b >= 1:
            for e in range(8):
                s0 = int(e * beat / 2 * SR); s1 = min(m, s0 + int(.35 * SR))
                tt = np.arange(s1 - s0) / SR
                k = ch[[0, 2, 1, 3, 2, 1, 3, 2][e]] + 12
                pl = (np.sin(2 * np.pi * note(k) * tt) + .3 * np.sin(2 * np.pi * 2 * note(k) * tt)) * np.exp(-tt * 9) * .07
                pan = .5 + .35 * np.sin(e)
                L[i0 + s0:i0 + s1] += pl * (1 - pan) * 2; R[i0 + s0:i0 + s1] += pl * pan * 2
        # drums from bar 2: soft kick on beats, hat on offbeats
        if b >= 2 or seconds < 30 and b >= 1:
            for q in range(4):
                s0 = int(q * beat * SR); s1 = min(m, s0 + int(.25 * SR)); tt = np.arange(s1 - s0) / SR
                kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) * .4
                L[i0 + s0:i0 + s1] += kick; R[i0 + s0:i0 + s1] += kick
                h0 = int((q + .5) * beat * SR); h1 = min(m, h0 + int(.06 * SR))
                if h1 > h0:
                    hat = hp_fast(rng.standard_normal(h1 - h0), 7000) * np.exp(-np.arange(h1 - h0) / SR * 60) * .05
                    L[i0 + h0:i0 + h1] += hat * .8; R[i0 + h0:i0 + h1] += hat
    fade = np.ones(n); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo); fade[:int(.3 * SR)] = np.linspace(0, 1, int(.3 * SR))
    return np.stack([L * fade, R * fade], 1)


def sfx():
    rng = np.random.default_rng(7)
    out = {}
    # whoosh: noise with sweeping lowpass, swell
    n = int(.55 * SR); t = np.arange(n) / SR
    cut = 300 + 5000 * np.sin(np.pi * t / t[-1]) ** 2
    out["whoosh"] = lowpass(rng.standard_normal(n), cut) * np.sin(np.pi * t / t[-1]) ** 1.5 * .9
    # pop: short sine blip with pitch drop
    n = int(.14 * SR); t = np.arange(n) / SR
    out["pop"] = np.sin(2 * np.pi * (900 - 400 * t / t[-1]) * t) * np.exp(-t * 30)
    # tick: tiny click
    n = int(.04 * SR); t = np.arange(n) / SR
    out["tick"] = hp_fast(rng.standard_normal(n), 3000) * np.exp(-t * 160)
    # type: three soft key clicks
    n = int(.36 * SR); x = np.zeros(n)
    for k, d in enumerate((0, .11, .24)):
        s0 = int(d * SR); m = int(.03 * SR); tt = np.arange(m) / SR
        x[s0:s0 + m] += hp_fast(rng.standard_normal(m), 2000) * np.exp(-tt * 200) * (.8 + .2 * k)
    out["type"] = x
    # strike: rising noise swish
    n = int(.4 * SR); t = np.arange(n) / SR
    out["strike"] = lowpass(rng.standard_normal(n), 800 + 7000 * t / t[-1]) * np.sin(np.pi * t / t[-1]) * .8
    # chime: two bell tones (CTA)
    n = int(1.2 * SR); t = np.arange(n) / SR
    bell = lambda f, d: (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2.76 * f * t)) * np.exp(-t * 3.5) * (t >= d)
    out["chime"] = bell(note(76), 0) + np.roll(bell(note(83), 0), int(.12 * SR)) * .9
    # check: soft positive blip (two quick notes)
    n = int(.3 * SR); t = np.arange(n) / SR
    out["check"] = np.sin(2 * np.pi * note(84) * t) * np.exp(-t * 18) + np.roll(np.sin(2 * np.pi * note(88) * t) * np.exp(-t * 18), int(.07 * SR))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "music":
        bpm = int(a[a.index("--bpm") + 1]) if "--bpm" in a else 96
        write(a[1], music(float(a[2]), bpm)); print(a[1])
    elif a[0] == "sfx":
        d = Path(a[1]); d.mkdir(parents=True, exist_ok=True)
        for k, v in sfx().items():
            write(d / f"{k}.wav", v); print(d / f"{k}.wav")
