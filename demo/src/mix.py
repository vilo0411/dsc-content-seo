"""Mix VO + music bed (ducked under voice) + timed SFX onto a silent MP4, loudness-normalised for social (-14 LUFS).

Usage: python demo/src/mix.py <silent.mp4> <vo_timeline.json> <music.wav> <events.json> <out.mp4>
events.json: [["whoosh", 3.15, -6], ["pop", 0.35, -10], ...]  (sfx name, time s, gain dB)
"""
import json
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent


def main(video, tl_path, music, events_path, out):
    tl = json.loads(Path(tl_path).read_text(encoding="utf-8"))
    events = json.loads(Path(events_path).read_text(encoding="utf-8"))
    inputs = ["-i", video, "-i", music]
    fc, vo_labels, sfx_labels = [], [], []
    idx = 2
    for ln in tl["lines"]:
        inputs += ["-i", str(SRC / ln["file"])]
        ms = int(ln["start"] * 1000)
        fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.0[v{idx}]")
        vo_labels.append(f"[v{idx}]"); idx += 1
    for ev in events:
        name, t, gain = ev[:3]
        opt = ev[3] if len(ev) > 3 else {}
        # "sfx_real/x.mp3" = recorded Mixkit SFX; bare name = synthesized wav
        path = SRC / "audio" / name if "/" in name else SRC / "audio" / "sfx" / f"{name}.wav"
        if "ss" in opt:
            inputs += ["-ss", str(opt["ss"])]
        if "t" in opt:
            inputs += ["-t", str(opt["t"])]
        inputs += ["-i", str(path)]
        ms = int(t * 1000)
        fade = f",afade=t=out:st={max(0, opt['t'] - .15)}:d=0.15" if "t" in opt else ""
        fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo{fade},adelay={ms}|{ms},volume={gain}dB[s{idx}]")
        sfx_labels.append(f"[s{idx}]"); idx += 1
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).decode())
    fc.append(f"{''.join(vo_labels)}amix=inputs={len(vo_labels)}:normalize=0,apad,atrim=0:{dur},asplit=2[vo][vokey]")
    fc.append(f"[1:a]aresample=48000,volume=-15dB,atrim=0:{dur}[mus]")
    fc.append("[mus][vokey]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[musd]")
    fc.append(f"{''.join(sfx_labels)}amix=inputs={len(sfx_labels)}:normalize=0,apad,atrim=0:{dur}[sfx]")
    fc.append("[vo][musd][sfx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
           "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:6])
