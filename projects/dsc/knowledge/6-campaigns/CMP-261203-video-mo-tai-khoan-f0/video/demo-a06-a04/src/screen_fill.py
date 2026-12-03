"""Composite a real screenshot into the solid-green (#00FF00) screen of a keyed motif, with display realism.

Usage: python3 src/screen_fill.py <motif.png> <screenshot.png> <out.png> [--top 0.0] [--statusbar auto|light|dark|none]
- Screen mask = opaque green pixels, so fingers/thumbs over the screen stay on top.
- Realism: phone status bar, slightly lowered white point/contrast (emissive look), soft inner shadow
  under the bezel, faint diagonal glare, light grain so the UI does not look vector-sharp.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = str(Path(__file__).resolve().parent / "fonts/PlusJakartaSans-SemiBold.ttf")


def status_bar(w, h_bar, dark_ui):
    fg = (255, 255, 255) if dark_ui else (20, 20, 20)
    bar = Image.new("RGBA", (w, h_bar), (0, 0, 0, 0))
    d = ImageDraw.Draw(bar)
    f = ImageFont.truetype(FONT, int(h_bar * .42))
    d.text((int(w * .09), int(h_bar * .28)), "9:41", font=f, fill=fg)
    # signal bars, wifi-ish dots, battery
    x = int(w * .70); y1 = int(h_bar * .68); s = h_bar * .09
    for i in range(4):
        d.rounded_rectangle([x + i * s * 1.6, y1 - s * (1.4 + i * .9), x + i * s * 1.6 + s, y1], radius=1, fill=fg)
    bx = int(w * .82); bw = int(w * .085); bh = int(h_bar * .34); by = int(h_bar * .33)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(bh * .3), outline=fg, width=max(1, int(bh * .1)))
    d.rounded_rectangle([bx + 3, by + 3, bx + int(bw * .75), by + bh - 3], radius=int(bh * .2), fill=fg)
    return bar


def fill(motif, shot, out, top=0.0, sbar="auto"):
    m = Image.open(motif).convert("RGBA")
    a = np.asarray(m).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = (a[..., 3] > 200) & (g > 150) & (g - r > 80) & (g - b > 80)
    ys, xs = np.where(green)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    x0, x1, y0, y1 = int(x0), int(x1), int(y0), int(y1)
    bw, bh = x1 - x0, y1 - y0

    s = Image.open(shot).convert("RGB")
    s = s.resize((bw, max(1, int(s.height * bw / s.width))), Image.LANCZOS)
    top_px = np.asarray(s.crop((0, 0, bw, 8))).mean()
    dark_ui = top_px < 110
    h_bar = int(bw * .085) if sbar != "none" else 0
    view_h = bh - h_bar
    if s.height < view_h:
        pad = Image.new("RGB", (bw, view_h), s.getpixel((bw // 2, s.height - 2)))
        pad.paste(s, (0, 0)); s = pad
    oy = int((s.height - view_h) * top)
    s = s.crop((0, oy, bw, oy + view_h))
    scr = Image.new("RGB", (bw, bh), tuple(int(v) for v in np.asarray(s.crop((0, 0, bw, 4))).reshape(-1, 3).mean(0)))
    scr.paste(s, (0, h_bar))
    if h_bar:
        mode = dark_ui if sbar == "auto" else (sbar == "dark")
        scr.paste(status_bar(bw, h_bar, mode), (0, 0), status_bar(bw, h_bar, mode))

    # emissive look: lower white point a touch, soften contrast, tiny blur + grain
    arr = np.asarray(scr).astype(np.float32)
    arr = 10 + arr * (236 / 255.0)
    arr = (arr - 128) * .96 + 128
    arr += np.random.default_rng(7).normal(0, 1.6, arr.shape)
    scr = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.35))
    # inner shadow under the bezel
    sh = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(sh).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=int(bw * .09), outline=255, width=int(bw * .02))
    sh = sh.filter(ImageFilter.GaussianBlur(bw * .018))
    scr = Image.composite(Image.new("RGB", (bw, bh), (0, 0, 0)), scr, sh.point(lambda v: int(v * .35)))
    # faint diagonal glare
    gl = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(gl).polygon([(0, 0), (int(bw * .55), 0), (0, int(bh * .42))], fill=255)
    gl = gl.filter(ImageFilter.GaussianBlur(bw * .12)).point(lambda v: int(v * .07))
    scr = Image.composite(Image.new("RGB", (bw, bh), (255, 255, 255)), scr, gl)

    mask = Image.fromarray((green[y0:y1, x0:x1] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    base = m.copy()
    layer = base.crop((x0, y0, x1, y1))
    layer.paste(scr, (0, 0), mask)
    base.paste(layer, (x0, y0))
    arr = np.asarray(base).astype(np.int16)
    spill = (arr[..., 3] > 0) & (arr[..., 1] > arr[..., 0] + 40) & (arr[..., 1] > arr[..., 2] + 40) & (arr[..., 1] > 200)
    arr[spill, 1] = np.maximum(arr[spill, 0], arr[spill, 2])
    Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA").save(out)
    print(out, "dark_ui" if dark_ui else "light_ui")


if __name__ == "__main__":
    a = sys.argv[1:]
    top = float(a[a.index("--top") + 1]) if "--top" in a else 0.0
    sb = a[a.index("--statusbar") + 1] if "--statusbar" in a else "auto"
    fill(a[0], a[1], a[2], top, sb)
