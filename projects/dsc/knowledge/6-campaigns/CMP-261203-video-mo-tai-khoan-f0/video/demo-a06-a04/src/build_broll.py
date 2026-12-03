"""Cut, vertical-crop (9:16), grade and concatenate B-roll segments into one silent track.

Usage: python3 src/build_broll.py <plan.json> <out.mp4>
plan.json: {"fps": 30, "segments": [{"file": "hook_confused.mp4", "in": 1.0, "dur": 3.3, "cx": 0.55,
            "speed": 1.0, "key": {"under": "gs_underlay.png", "color": "0x178D3E"}}]}
cx = horizontal centre of the crop (0..1) in the 16:9 source.
"""
import json
import subprocess
import sys
from pathlib import Path

BROLL = Path(__file__).resolve().parents[1] / "assets" / "broll"
GRADE = "eq=saturation=0.82:brightness=-0.035:contrast=1.04,colorbalance=gs=0.04:bs=-0.02:gm=0.02"


def seg(s, i, fps, tmp):
    out = tmp / f"seg{i:02d}.mp4"
    src = BROLL / s["file"]
    sp = s.get("speed", 1.0)
    need = s["dur"] * sp
    cx = s.get("cx", 0.5)
    w = 3413  # 1920 * 16/9
    x = int(min(max(cx * w - 540, 0), w - 1080))
    vf = f"setpts=PTS/{sp},scale={w}:1920,crop=1080:1920:{x}:0,{GRADE},fps={fps},format=yuv420p"
    if s.get("blur"):
        vf += f",boxblur={s['blur']}:2"
    if s.get("key"):
        k = s["key"]
        fc = (f"[0:v]setpts=PTS/{sp},scale={w}:1920,crop=1080:1920:{x}:0,colorkey={k['color']}:{k.get('sim', 0.11)}:0.04[fg];"
              f"[1:v]scale=1080:1920,loop=-1:1:0,setpts=N/{fps}/TB[bg];[bg][fg]overlay=0:0:shortest=1,{GRADE},fps={fps},format=yuv420p[v]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s["in"]), "-t", str(need), "-i", str(src),
               "-i", str(BROLL / k["under"]), "-filter_complex", fc, "-map", "[v]", "-t", str(s["dur"]),
               "-an", "-c:v", "libx264", "-crf", "17", "-preset", "fast", str(out)]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s["in"]), "-t", str(need), "-i", str(src),
               "-vf", vf + (f",tpad=stop_mode=clone:stop_duration={s['dur']}" if s.get("hold") else ""),
               "-t", str(s["dur"]), "-an", "-c:v", "libx264", "-crf", "17", "-preset", "fast", str(out)]
    subprocess.run(cmd, check=True)
    return out


def main(plan_path, out):
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    fps = plan.get("fps", 30)
    tmp = Path(out).parent / f"_broll_tmp_{Path(out).stem}"; tmp.mkdir(exist_ok=True)   # per output: parallel runs must not share temp parts
    files = [seg(s, i, fps, tmp) for i, s in enumerate(plan["segments"])]
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{f.resolve().as_posix()}'\n" for f in files), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-r", str(fps), "-pix_fmt", "yuv420p", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
