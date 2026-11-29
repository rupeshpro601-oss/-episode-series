#!/usr/bin/env python3
"""Render a 5-second micro documentary (9:16, 720x1280, 30fps) with Pillow + ffmpeg.

Five 1-second scenes, flat-vector Stickora silhouettes, Ken Burns motion,
safe-zone captions. Outputs demo_5s.mp4 and thumbnail.png in this folder.
"""
import io
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 720, 1280
DRAW_W, DRAW_H = 864, 1536
FPS = 30
SECONDS = 5
FONT_SIZE = 46

FONT_CANDIDATES = [
    os.path.join(HERE, "DejaVuSans-Bold.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
try:
    import matplotlib
    FONT_CANDIDATES.append(
        os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf")
    )
except ImportError:
    pass

INK = (16, 14, 26, 255)
CAPTION = (255, 255, 255, 255)


def load_font():
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, FONT_SIZE)
    sys.exit("No bold TTF font found; drop DejaVuSans-Bold.ttf next to this script.")


def dusk_gradient():
    """Warm dusk sky, darkest at top, glow band near the horizon."""
    top = np.array([26, 20, 46], dtype=float)
    glow = np.array([232, 116, 62], dtype=float)
    ground = np.array([58, 26, 34], dtype=float)
    img = np.zeros((DRAW_H, DRAW_W, 3), dtype=np.uint8)
    for y in range(DRAW_H):
        f = y / DRAW_H
        if f < 0.62:
            c = top + (glow - top) * (f / 0.62) ** 1.6
        else:
            c = glow + (ground - glow) * ((f - 0.62) / 0.38)
        img[y, :] = c
    return Image.fromarray(img)


def ground(draw, horizon=0.72):
    y = int(DRAW_H * horizon)
    draw.rectangle([0, y, DRAW_W, DRAW_H], fill=(24, 18, 30, 255))


def tower(draw):
    """Eiffel Tower silhouette centered-ish."""
    cx = int(DRAW_W * 0.52)
    base = int(DRAW_H * 0.72)
    top = int(DRAW_H * 0.10)
    h = base - top
    # legs
    draw.polygon([(cx - 150, base), (cx - 58, base), (cx - 12, top + int(h * 0.42)), (cx - 42, top + int(h * 0.42))], fill=INK)
    draw.polygon([(cx + 150, base), (cx + 58, base), (cx + 12, top + int(h * 0.42)), (cx + 42, top + int(h * 0.42))], fill=INK)
    # arch
    draw.pieslice([cx - 78, base - 118, cx + 78, base + 42], 180, 360, fill=None)
    draw.ellipse([cx - 62, base - 96, cx + 62, base + 30], fill=(0, 0, 0, 0))
    # mid + top sections
    draw.polygon([(cx - 42, top + int(h * 0.42)), (cx + 42, top + int(h * 0.42)), (cx + 20, top + int(h * 0.70)), (cx - 20, top + int(h * 0.70))], fill=INK)
    draw.rectangle([cx - 46, top + int(h * 0.40), cx + 46, top + int(h * 0.44)], fill=INK)
    draw.polygon([(cx - 20, top + int(h * 0.70)), (cx + 20, top + int(h * 0.70)), (cx + 7, top + int(h * 0.88)), (cx - 7, top + int(h * 0.88))], fill=INK)
    draw.rectangle([cx - 26, top + int(h * 0.68), cx + 26, top + int(h * 0.72)], fill=INK)
    draw.polygon([(cx - 7, top + int(h * 0.88)), (cx + 7, top + int(h * 0.88)), (cx, top)], fill=INK)


def conman(draw, cx, scale=1.0):
    """Fedora + coat silhouette holding a briefcase."""
    s = scale
    base = int(DRAW_H * 0.74)
    head_r = int(34 * s)
    head_y = base - int(300 * s)
    # hat
    draw.ellipse([cx - head_r, head_y - head_r, cx + head_r, head_y + head_r], fill=INK)
    draw.rectangle([cx - int(46 * s), head_y - head_r - int(26 * s), cx + int(46 * s), head_y - head_r + int(2 * s)], fill=INK)
    draw.rectangle([cx - int(88 * s), head_y - head_r + int(2 * s), cx + int(88 * s), head_y - head_r + int(14 * s)], fill=INK)
    # shoulders/coat
    draw.polygon([(cx - int(120 * s), base), (cx + int(120 * s), base),
                  (cx + int(64 * s), head_y + head_r + int(18 * s)),
                  (cx - int(64 * s), head_y + head_r + int(18 * s))], fill=INK)
    # briefcase
    draw.rectangle([cx + int(96 * s), base - int(120 * s), cx + int(158 * s), base - int(62 * s)], fill=INK)
    draw.rectangle([cx + int(112 * s), base - int(132 * s), cx + int(142 * s), base - int(120 * s)], fill=INK)


def skyline(draw, horizon=0.72):
    base = int(DRAW_H * horizon)
    heights = [120, 210, 90, 260, 150, 320, 110, 190, 240]
    widths = [70, 95, 60, 110, 80, 130, 65, 90, 100]
    x = -30
    for hgt, wd in zip(heights, widths):
        draw.rectangle([x, base - hgt, x + wd, base], fill=INK)
        x += wd + int(wd * 0.35)


def meeting(draw):
    """Five dealers around a glowing table with an OFFICIAL seal."""
    table_y = int(DRAW_H * 0.62)
    cx = DRAW_W // 2
    draw.ellipse([cx - 260, table_y - 60, cx + 260, table_y + 90], fill=(30, 22, 40, 255))
    draw.ellipse([cx - 250, table_y - 66, cx + 250, table_y + 80], outline=(255, 196, 120, 160), width=6)
    # seal glow above the table
    glow = Image.new("RGBA", (DRAW_W, DRAW_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - 150, table_y - 300, cx + 150, table_y - 20], fill=(255, 190, 110, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(30))
    base = Image.alpha_composite(Image.new("RGBA", (DRAW_W, DRAW_H), (0, 0, 0, 0)), glow)
    for i, dx in enumerate([-210, -105, 0, 105, 210]):
        hy = table_y - 150 + (20 if i % 2 else 0)
        hr = 30
        bd = ImageDraw.Draw(base)
        bd.ellipse([cx + dx - hr, hy - hr, cx + dx + hr, hy + hr], fill=INK)
        bd.rectangle([cx + dx - int(hr * 1.8), hy + hr, cx + dx + int(hr * 1.8), table_y + 10], fill=INK)
    seal = ImageDraw.Draw(base)
    seal.ellipse([cx - 64, table_y - 250, cx + 64, table_y - 122], outline=(255, 226, 168, 255), width=5)
    return base


def money(draw, t):
    """Banknotes raining over a transfer receipt."""
    cx = DRAW_W // 2
    draw.rectangle([cx - 170, int(DRAW_H * 0.42), cx + 170, int(DRAW_H * 0.74)], fill=(240, 236, 226, 255), outline=(180, 172, 158, 255), width=4)
    for i in range(9):
        ly = int(DRAW_H * 0.45) + i * 26
        draw.line([cx - 140, ly, cx + 60, ly], fill=(120, 112, 100, 255), width=4)
    rng = np.random.default_rng(7)
    notes = Image.new("RGBA", (DRAW_W, DRAW_H), (0, 0, 0, 0))
    nd = ImageDraw.Draw(notes)
    for i in range(12):
        nx = int(60 + rng.random() * (DRAW_W - 120))
        ny = int(((t * 1.8 + i * 0.11) % 1.0) * DRAW_H * 0.9) - 40
        ang = rng.random() * 180
        nw, nh = 96, 46
        pts = []
        for px, py in [(-nw / 2, -nh / 2), (nw / 2, -nh / 2), (nw / 2, nh / 2), (-nw / 2, nh / 2)]:
            a = math.radians(ang)
            pts.append((nx + px * math.cos(a) - py * math.sin(a), ny + px * math.sin(a) + py * math.cos(a)))
        nd.polygon(pts, fill=(96, 150, 84, 255), outline=(64, 108, 56, 255), width=3)
    return notes


def endcard(draw):
    cx, cy = DRAW_W // 2, int(DRAW_H * 0.46)
    rays = Image.new("RGBA", (DRAW_W, DRAW_H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for i in range(16):
        a = i * math.pi / 8
        rd.polygon([(cx, cy), (cx + int(900 * math.cos(a - 0.06)), cy + int(900 * math.sin(a - 0.06))),
                    (cx + int(900 * math.cos(a + 0.06)), cy + int(900 * math.sin(a + 0.06)))], fill=(255, 190, 110, 70))
    rays = rays.filter(ImageFilter.GaussianBlur(6))
    base = Image.alpha_composite(Image.new("RGBA", (DRAW_W, DRAW_H), (0, 0, 0, 0)), rays)
    bd = ImageDraw.Draw(base)
    bd.ellipse([cx - 250, cy - 250, cx + 250, cy + 250], fill=(30, 22, 40, 255))
    bd.ellipse([cx - 250, cy - 250, cx + 250, cy + 250], outline=(255, 226, 168, 255), width=8)
    return base


def wrap(text, font, max_w, draw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def caption_layer(text, font):
    layer = Image.new("RGBA", (DRAW_W, DRAW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    lines = wrap(text, font, int(DRAW_W * 0.82), d)
    total = len(lines) * int(FONT_SIZE * 1.28)
    y = int(DRAW_H * 0.86) - total // 2
    for line in lines:
        wpx = d.textlength(line, font=font)
        x = (DRAW_W - wpx) / 2
        for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, 3), (-3, 3), (3, -3)]:
            d.text((x + dx, y + dy), line, font=font, fill=(0, 0, 0, 220))
        d.text((x, y), line, font=font, fill=CAPTION)
        y += int(FONT_SIZE * 1.28)
    return layer


def scene_frames(idx, t01):
    """Return (background RGBA canvas, caption text) for scene idx at progress t01."""
    bg = dusk_gradient().convert("RGBA")
    d = ImageDraw.Draw(bg)
    if idx == 0:
        ground(d)
        tower(d)
        caption = "PARIS, 1925"
    elif idx == 1:
        ground(d)
        skyline(d)
        conman(d, DRAW_W // 2, scale=1.0)
        caption = "VICTOR LUSTIG HAD A PLAN"
    elif idx == 2:
        overlay = meeting(d)
        bg = Image.alpha_composite(bg, overlay)
        d = ImageDraw.Draw(bg)
        ground(d, horizon=0.88)
        caption = "5 DEALERS BOUGHT THE TOWER'S SCRAP"
    elif idx == 3:
        overlay = money(d, t01)
        bg = Image.alpha_composite(bg, overlay)
        d = ImageDraw.Draw(bg)
        ground(d, horizon=0.88)
        caption = "TOO EMBARRASSED TO REPORT HIM"
    else:
        overlay = endcard(d)
        bg = Image.alpha_composite(bg, overlay)
        d = ImageDraw.Draw(bg)
        ground(d, horizon=0.88)
        caption = "FOLLOW FOR PART 2"
    return bg, caption


def vignette():
    yy, xx = np.mgrid[0:DRAW_H, 0:DRAW_W]
    cx, cy = DRAW_W / 2, DRAW_H / 2
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    a = np.clip((r - 0.72) / 0.55, 0, 1) ** 1.6 * 160
    v = np.zeros((DRAW_H, DRAW_W, 4), dtype=np.uint8)
    v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, "RGBA").convert("RGBA")


def ken_burns(img, idx, t01):
    zoom = 1.06 + 0.14 * t01 if idx % 2 == 0 else 1.20 - 0.14 * t01
    if idx == 3:
        zoom = 1.10 + 0.05 * math.sin(t01 * math.pi)
    cw, ch = int(DRAW_W / zoom), int(DRAW_H / zoom)
    max_x, max_y = DRAW_W - cw, DRAW_H - ch
    ox = int(max_x * (0.5 + 0.5 * math.sin(idx * 2.1) * t01))
    oy = int(max_y * (0.5 + 0.5 * math.cos(idx * 1.7) * t01))
    return img.crop((ox, oy, ox + cw, oy + ch)).resize((W, H), Image.LANCZOS)


def main():
    font = load_font()
    cap_font = font
    vig = vignette()
    total = FPS * SECONDS
    per = total // 5
    frames = []
    for i in range(total):
        idx = min(i // per, 4)
        t01 = (i % per) / per
        bg, caption = scene_frames(idx, t01)
        bg = Image.alpha_composite(bg, vig)
        cap = caption_layer(caption, cap_font)
        pop = min(1.0, t01 / 0.18)
        if pop < 1.0:
            cap.putalpha(cap.getchannel("A").point(lambda a: int(a * pop)))
        frame = bg.copy()
        frame = Image.alpha_composite(frame, cap)
        if idx == 4:
            fade = t01
            dark = Image.new("RGBA", (W, H), (0, 0, 0, int(120 * fade)))
            frame = Image.alpha_composite(frame.resize((W, H)), dark)
        frames.append(ken_burns(frame, idx, t01))

    mp4 = os.path.join(HERE, "demo_5s.mp4")
    ff = os.environ.get("FFMPEG")
    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            ff = "ffmpeg"
    proc = subprocess.Popen(
        [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
         "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in frames:
        proc.stdin.write(f.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg encode failed")

    thumb = frames[7].copy()
    d = ImageDraw.Draw(thumb)
    tfont = cap_font
    for line_i, line in enumerate(["HE SOLD THE", "EIFFEL TOWER", "TWICE"]):
        wpx = d.textlength(line, font=tfont)
        x = (W - wpx) / 2
        y = H * 0.16 + line_i * int(FONT_SIZE * 1.3)
        for dx, dy in [(-5, 0), (5, 0), (0, -5), (0, 5)]:
            d.text((x + dx, y + dy), line, font=tfont, fill=(0, 0, 0, 230))
        d.text((x, y), line, font=tfont, fill=(255, 226, 168, 255))
    thumb.convert("RGB").save(os.path.join(HERE, "thumbnail.png"))
    print("wrote", mp4, "and thumbnail.png")


if __name__ == "__main__":
    main()
