"""Render DSC creative demo: stills (PNG), 9:16 videos (MP4 H.264 via ffmpeg pipe), storyboards.

Usage:
  python demo/src/render.py img a06_img [a04_img ...]
  python demo/src/render.py frame a06_vid 1.5 [5 ...]       # quick still frames for review
  python demo/src/render.py video a06_vid --out NAME.mp4 [--fps 30] [--dur 24]
  python demo/src/render.py board a06_vid --times 1.6,7.5,16,22.5 --out NAME.png --meta board_a06.json
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

SRC = Path(__file__).resolve().parent
OUT = SRC.parent


def launch(p):
    try:
        return p.chromium.launch()
    except Exception:
        for ch in ("msedge", "chrome"):
            try:
                return p.chromium.launch(channel=ch)
            except Exception:
                continue
        raise


QUERY = ""


def open_page(browser, name, w, h):
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    page.goto((SRC / f"{name}.html").as_uri() + (f"?{QUERY}" if QUERY else ""))
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(250)
    return page


def size_of(name):
    return (1080, 1920) if name.endswith("_vid") else (1080, 1350)


def shot_at(page, t, path):
    page.evaluate(f"window.renderAt({t})")
    page.screenshot(path=str(path))


def cmd_img(names):
    with sync_playwright() as p:
        b = launch(p)
        for n in names:
            w, h = size_of(n)
            pg = open_page(b, n, w, h)
            out = OUT / "_preview" / f"{n}.png"
            out.parent.mkdir(exist_ok=True)
            pg.screenshot(path=str(out))
            print(out)
        b.close()


def cmd_frame(name, times):
    with sync_playwright() as p:
        b = launch(p)
        pg = open_page(b, name, *size_of(name))
        for t in times:
            out = OUT / "_preview" / f"{name}{'_cap' if QUERY else ''}_t{t}.png"
            out.parent.mkdir(exist_ok=True)
            shot_at(pg, float(t), out)
            print(out)
        b.close()


def cmd_video(name, out, fps=30, dur=24.0):
    ff = shutil.which("ffmpeg")
    w, h = size_of(name)
    proc = subprocess.Popen(
        [ff, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18", "-preset", "medium",
         "-movflags", "+faststart", "-r", str(fps), str(OUT / out)],
        stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = launch(p)
        pg = open_page(b, name, w, h)
        n = int(round(dur * fps))
        for i in range(n):
            pg.evaluate(f"window.renderAt({i / fps})")
            proc.stdin.write(pg.screenshot(type="png"))
            if i % 120 == 0:
                print(f"frame {i}/{n}", flush=True)
        b.close()
    proc.stdin.close()
    proc.wait()
    print(OUT / out)


def cmd_overlay(name, base, out, fps=30, dur=None):
    """Render the page with a transparent background and composite it over a base video (B-roll)."""
    ff = shutil.which("ffmpeg")
    if dur is None:
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base]).decode())
    proc = subprocess.Popen(
        [ff, "-y", "-loglevel", "error", "-i", base, "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-",
         "-filter_complex", "[0:v]fps=%d[b];[b][1:v]overlay=0:0:format=auto:shortest=1,format=yuv420p[v]" % fps,
         "-map", "[v]", "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", str(OUT / out)],
        stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = launch(p)
        pg = open_page(b, name, *size_of(name))
        n = int(round(dur * fps))
        for i in range(n):
            pg.evaluate(f"window.renderAt({i / fps})")
            for attempt in range(3):  # screenshot can stall when other renders compete for the GPU
                try:
                    shot = pg.screenshot(type="png", omit_background=True, timeout=90000)
                    break
                except Exception:
                    if attempt == 2:
                        raise
            proc.stdin.write(shot)
            if i % 150 == 0:
                print(f"frame {i}/{n}", flush=True)
        b.close()
    proc.stdin.close()
    proc.wait()
    print(OUT / out)


def cmd_board(name, times, out, meta_file):
    meta = json.loads((SRC / meta_file).read_text(encoding="utf-8"))
    tmp = OUT / "_preview"
    tmp.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = launch(p)
        pg = open_page(b, name, *size_of(name))
        frames = []
        for i, t in enumerate(times):
            fp = tmp / f"{name}_board_{i}.png"
            shot_at(pg, t, fp)
            frames.append(fp.as_uri())
        meta["frames"] = frames
        bp = b.new_page(viewport={"width": 1800, "height": 1240}, device_scale_factor=1)
        bp.goto((SRC / "board.html").as_uri())
        bp.evaluate("document.fonts.ready")
        bp.evaluate(f"window.build({json.dumps(meta, ensure_ascii=False)})")
        bp.wait_for_timeout(400)
        bp.screenshot(path=str(OUT / out), full_page=True)
        b.close()
    print(OUT / out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--query" in a:
        i = a.index("--query"); QUERY = a[i + 1]; del a[i:i + 2]
    if a[0] == "img":
        cmd_img(a[1:])
    elif a[0] == "frame":
        cmd_frame(a[1], a[2:])
    elif a[0] == "video":
        out = a[a.index("--out") + 1]
        fps = int(a[a.index("--fps") + 1]) if "--fps" in a else 30
        dur = float(a[a.index("--dur") + 1]) if "--dur" in a else 24.0
        cmd_video(a[1], out, fps, dur)
    elif a[0] == "overlay":
        cmd_overlay(a[1], a[a.index("--base") + 1], a[a.index("--out") + 1])
    elif a[0] == "board":
        times = [float(x) for x in a[a.index("--times") + 1].split(",")]
        cmd_board(a[1], times, a[a.index("--out") + 1], a[a.index("--meta") + 1])
