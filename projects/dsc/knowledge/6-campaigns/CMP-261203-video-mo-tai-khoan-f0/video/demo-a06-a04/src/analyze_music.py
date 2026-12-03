"""Compare music beds: spectral balance, brightness, rhythmic density, and how loud the bed stays under the voice.

Usage: python3 src/analyze_music.py <bed.wav> [<bed2.wav> ...] [--json out.json]
Prints per-band energy share (%), spectral centroid (Hz), onset density (onsets/s).
"""
import json
import sys
import wave

import numpy as np

BANDS = [("sub <60", 20, 60), ("bass 60-250", 60, 250), ("low-mid 250-800", 250, 800),
         ("mid 800-2.5k", 800, 2500), ("presence 2.5-6k", 2500, 6000), ("air 6k+", 6000, 20000)]


def load(path):
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch).mean(1), sr


def analyse(path):
    x, sr = load(path)
    x = x[: sr * 30]
    win, hop = 4096, 2048
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop] * np.hanning(win)
    spec = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    f = np.fft.rfftfreq(win, 1 / sr)
    total = spec.sum()
    bands = {name: round(100 * spec[:, (f >= lo) & (f < hi)].sum() / total, 1) for name, lo, hi in BANDS}
    centroid = float((spec.mean(0) * f).sum() / spec.mean(0).sum())
    # onset density from positive spectral flux above 200 Hz
    flux = np.maximum(np.diff(np.sqrt(spec[:, f > 200]), axis=0), 0).sum(1)
    thr = flux.mean() + flux.std() * .5
    peaks = (flux[1:-1] > thr) & (flux[1:-1] > flux[:-2]) & (flux[1:-1] >= flux[2:])
    return {"file": path.split("/")[-1], "bands_%": bands, "centroid_hz": round(centroid),
            "onsets_per_s": round(peaks.sum() / (len(x) / sr), 2)}


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--json" in args:
        i = args.index("--json"); out = args[i + 1]; args = args[:i] + args[i + 2:]
    rows = [analyse(p) for p in args]
    for r in rows:
        print(f"\n{r['file']}: centroid {r['centroid_hz']} Hz · onsets {r['onsets_per_s']}/s")
        for k, v in r["bands_%"].items():
            print(f"  {k:<16} {v:5.1f}%  {'#' * int(v / 2)}")
    if out:
        open(out, "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False, indent=2))
