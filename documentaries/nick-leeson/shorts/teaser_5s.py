#!/usr/bin/env python3
"""Render the STICKORA 5-second vertical teaser: 1080x1920, 30fps, 5 scenes x 1s.

Look matched to frames pulled from the channel's Leeson film
(Nick_Leeson_The_Trader_Who_Broke_The_Bank_720p.mp4.00.part):
warm cream paper (#F3E9D1) with a light centre and paper speckles, deep-green
trim bars top and bottom, near-black wobbly ink outlines, flat yellow / beige /
red fills, hand-lettered caps captions, one idea per frame, hard cuts.

Run:  ./.venv/bin/python documentaries/nick-leeson/shorts/teaser_5s.py
Deps: pillow, imageio-ffmpeg (type lives in brand/fonts)
"""
import math
import os
import random
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FONTS = os.path.join(ROOT, "brand", "fonts")
OUT = os.path.join(HERE, "The_Teaser_5s_1080x1920.mp4")

W, H, FPS, SCENE = 1080, 1920, 30, 1.0
N_SCENES = 5
FRAMES_PER_SCENE = int(FPS * SCENE)

# Sampled from the film frames
PAPER = (243, 233, 209)
PAPER_LIGHT = (250, 245, 228)
PAPER_EDGE = (214, 204, 180)
GREEN = (47, 107, 70)
INK = (42, 38, 32)
RED = (168, 58, 48)
YELLOW = (232, 200, 106)
BEIGE = (214, 203, 176)
BAR_TOP, BAR_BOTTOM = 14, 20

_cache = {}


def font(name, size):
    key = (name, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _cache[key]


def has_glyph(fnt, ch):
    return fnt.getmask(ch).getbbox() is not None


def marker(size):
    """Hand-lettered caps face; falls back if a glyph (like £) is missing."""
    f = font("PermanentMarker-Regular.ttf", size)
    if not has_glyph(f, "£"):
        f = font("PatrickHand-Regular.ttf", size)
    return f


def hand(size):
    return font("PatrickHand-Regular.ttf", size)


def ease(t):
    return 1.0 - (1.0 - max(0.0, min(1.0, t))) ** 3


# ---------------------------------------------------------------- paper stage

def paper_backdrop():
    sm = Image.new("RGB", (54, 96), PAPER)
    px = sm.load()
    for y in range(96):
        for x in range(54):
            dx = (x - 26.5) / 27.0
            dy = (y - 43.0) / 47.0
            d = min(1.0, (dx * dx + dy * dy) ** 0.5)
            k = (1.0 - d) ** 1.25
            px[x, y] = tuple(
                int(PAPER_EDGE[i] + (PAPER_LIGHT[i] - PAPER_EDGE[i]) * k) for i in range(3)
            )
    img = sm.resize((W, H), Image.BICUBIC)

    # paper speckles / fibres, same density feel as the film
    rnd = random.Random(11)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(2600):
        x, y = rnd.uniform(0, W), rnd.uniform(BAR_TOP, H - BAR_BOTTOM)
        r = rnd.uniform(0.7, 2.4)
        a = rnd.randint(10, 34)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 138, 112, a))
    for _ in range(26):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        d.ellipse(
            [x, y, x + rnd.uniform(30, 90), y + rnd.uniform(20, 60)],
            fill=(196, 186, 160, rnd.randint(4, 10)),
        )

    # trim bars
    d.rectangle([0, 0, W, BAR_TOP], fill=GREEN)
    d.rectangle([0, H - BAR_BOTTOM, W, H], fill=GREEN)
    return img


def paper_grain():
    rnd = random.Random(7)
    return Image.effect_noise((W, H), 18).convert("RGB")


STAGE = paper_backdrop()
GRAIN = paper_grain()


# ---------------------------------------------------------------------- ink

def wob(p0, p1, amp, seed, steps=40):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length, dx / length
    pts = []
    for i in range(steps + 1):
        t = i / steps
        n = amp * (
            math.sin(t * 6.3 + seed) * 0.6
            + math.sin(t * 15.7 + seed * 2.3) * 0.3
            + math.sin(t * 31.0 + seed * 0.7) * 0.1
        )
        pts.append((p0[0] + dx * t + nx * n, p0[1] + dy * t + ny * n))
    return pts


def line(d, p0, p1, color=INK, width=6, amp=2.0, seed=1.0):
    d.line(wob(p0, p1, amp, seed), fill=color, width=width, joint="curve")
    for p in (p0, p1):
        d.ellipse([p[0] - width / 2, p[1] - width / 2, p[0] + width / 2, p[1] + width / 2], fill=color)


def rect(d, box, color=INK, width=6, amp=2.0, seed=1.0):
    x0, y0, x1, y1 = box
    line(d, (x0, y0), (x1, y0), color, width, amp, seed)
    line(d, (x1, y0), (x1, y1), color, width, amp, seed + 2.1)
    line(d, (x1, y1), (x0, y1), color, width, amp, seed + 4.3)
    line(d, (x0, y1), (x0, y0), color, width, amp, seed + 6.7)


def poly(d, pts, fill=None, color=INK, width=6, amp=1.6, seed=1.0, close=True):
    if fill:
        d.polygon(pts, fill=fill)
    n = len(pts)
    last = n if close else n - 1
    for i in range(last):
        a, b = pts[i], pts[(i + 1) % n]
        line(d, a, b, color, width, amp, seed + i * 1.7)


def ellipse(d, cx, cy, rx, ry, color=INK, width=6, amp=1.8, seed=1.0, fill=None, steps=90):
    pts = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        n = amp * (math.sin(a * 3 + seed) * 0.6 + math.sin(a * 7 + seed * 2) * 0.4)
        pts.append((cx + (rx + n) * math.cos(a), cy + (ry + n) * math.sin(a)))
    d.polygon(pts, fill=fill) if fill else None
    pts.append(pts[0])
    d.line(pts, fill=color, width=width, joint="curve")


# ------------------------------------------------------------------- typography

def text_layer(text, fnt, fill, tracking=0, rot=0.0, pad=70):
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    bbox = probe.textbbox((0, 0), text, font=fnt)
    if tracking:
        widths = [probe.textlength(c, font=fnt) for c in text]
        total = sum(widths) + tracking * (len(text) - 1)
    else:
        total = bbox[2] - bbox[0]
    hgt = bbox[3] - bbox[1]
    layer = Image.new("RGBA", (int(total) + 2 * pad, hgt + 2 * pad), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if tracking:
        x = pad
        for c, cw in zip(text, widths):
            ld.text((x, pad - bbox[1]), c, font=fnt, fill=fill)
            x += cw + tracking
    else:
        ld.text((pad - bbox[0], pad - bbox[1]), text, font=fnt, fill=fill)
    if rot:
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    return layer


def paste(img, layer, cx, cy, rot=0.0, shadow=70, offset=(7, 12)):
    if rot:
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    if shadow:
        a = layer.split()[3]
        sh = Image.new("RGBA", layer.size, (120, 106, 82, 0))
        sh.putalpha(a.point(lambda v: int(v * shadow / 255)))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        img.alpha_composite(sh, (int(cx - layer.width / 2) + offset[0], int(cy - layer.height / 2) + offset[1]))
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def fit(size, text, maxw=880, track=3):
    f = marker(size)
    while f.size > 24:
        probe = ImageDraw.Draw(Image.new("L", (8, 8)))
        w = sum(probe.textlength(c, font=f) for c in text) + track * (len(text) - 1)
        if w <= maxw:
            return f
        f = marker(int(f.size * 0.94))
    return f


def caps(img, text, y, size=120, color=INK, rot=-1.0, track=3, drift=0.0, maxw=880):
    f = fit(size, text, maxw, track)
    paste(img, text_layer(text, f, color, track, rot), W / 2, y + drift, shadow=0)


def caption(img, text, y, size=54, color=INK, track=2, rot=-0.8, drift=0.0):
    paste(img, text_layer(text, marker(size), color, track, rot), W / 2, y + drift, shadow=0)


def underline(img, cx, y, width=520, color=RED, w=7, seed=3.0):
    half = width / 2
    d = ImageDraw.Draw(img)
    line(d, (cx - half, y), (cx + half, y + 6), color, w, 2.6, seed)


# ---------------------------------------------------------------------- scenes

def lay(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def scene_title(img, t):
    e = ease(t / 0.5)
    card = lay(420, 400)
    d = ImageDraw.Draw(card)
    tri = [(210, 40), (395, 335), (25, 335)]
    poly(d, tri, YELLOW, INK, 7, 2.2, 1.0)
    bang = text_layer("!", marker(210), INK, 0, 0, pad=8)
    card.alpha_composite(bang, (int(210 - bang.width / 2), int(150 - bang.height / 2)))
    paste(img, card, W / 2, 470 + 30 * (1 - e), shadow=55)

    caps(img, "THE TRADER", 830, 122, INK, -1.5, drift=60 * (1 - e))
    caps(img, "WHO BROKE", 960, 122, INK, 1.2, drift=60 * (1 - e))
    caps(img, "THE BANK", 1100, 132, RED, -1.8, drift=60 * (1 - e))
    caption(img, "BARINGS  ·  1995", 1265, 54, INK, 3, -0.4, drift=40 * (1 - e))
    return img


def scene_account(img, t):
    e = ease(t / 0.5)
    card = lay(860, 900)
    d = ImageDraw.Draw(card)
    rect(d, (30, 30, 830, 870), INK, 7, 2.4, 1.0)
    head = text_layer("ERROR ACCOUNT", marker(66), INK, 2, 0)
    card.alpha_composite(head, (int(430 - head.width / 2), 70))
    line(d, (110, 190), (750, 196), INK, 5, 2.0, 9.0)
    big = text_layer("88888", fit(230, "88888", 600, 0), RED, 0, 0)
    card.alpha_composite(big, (int(430 - big.width / 2), 250))
    for i in range(4):
        y = 640 + i * 54
        line(d, (110, y), (rnd_end(i), y + 3), (170, 158, 132), 6, 1.6, 3 + i)
    paste(img, card, W / 2, 930 + 34 * (1 - e), rot=-2.6, shadow=85)
    caption(img, "ONE SECRET ACCOUNT", 1520, 56, INK, 3, -0.5, drift=40 * (1 - e))
    return img


def rnd_end(i):
    return 700 - (i % 3) * 90


def scene_money(img, t):
    e = ease(t / 0.5)
    caption(img, "SENT TO JAPAN", 700, 58, INK, 3, -0.4)
    card = lay(880, 620)
    d = ImageDraw.Draw(card)
    rect(d, (30, 30, 850, 590), INK, 7, 2.2, 5.0)
    line(d, (110, 110), (110, 520), INK, 6, 1.8, 2.0)
    line(d, (110, 520), (800, 520), INK, 6, 1.8, 4.0)
    pts = [(150, 180), (300, 250), (430, 330), (560, 390), (700, 470)]
    for i in range(len(pts) - 1):
        line(d, pts[i], pts[i + 1], RED, 8, 2.2, 1.5 + i * 2)
    for p in pts:
        d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=RED)
    lab = text_layer("£800m", marker(64), INK, 0, 0)
    card.alpha_composite(lab, (int(700 - lab.width / 2), 85))
    paste(img, card, W / 2, 1080 + 30 * (1 - e), rot=1.8, shadow=80)
    caption(img, "LOSSES  £208,000,000", 1470, 58, RED, 2, 0.6, drift=40 * (1 - e))
    return img


def scene_stamp(img, t):
    e = ease(t / 0.5)
    caption(img, "A 233-YEAR-OLD BANK", 720, 58, INK, 3, -0.4)
    card = lay(800, 620)
    d = ImageDraw.Draw(card)
    rect(d, (30, 30, 770, 590), RED, 12, 3.0, 2.0)
    rect(d, (62, 62, 738, 558), RED, 5, 3.0, 6.0)
    sold = text_layer("SOLD", marker(110), RED, 6, 0)
    card.alpha_composite(sold, (int(400 - sold.width / 2), 110))
    pound = text_layer("£1", hand(250), RED, 0, 0)
    card.alpha_composite(pound, (int(400 - pound.width / 2), 250))
    paste(img, card, W / 2, 1080 + 26 * (1 - e), rot=-7.0, shadow=75)
    caption(img, "1762  —  1995", 1500, 56, INK, 4, -0.5, drift=40 * (1 - e))
    return img


def scene_end(img, t):
    e = ease(t / 0.6)
    caps(img, "WATCH THE", 780, 118, INK, -1.2, drift=40 * (1 - e))
    caps(img, "FULL FILM", 930, 132, RED, 1.4, drift=40 * (1 - e))
    underline(img, W / 2, 1040, 620, GREEN, 9, 5.0)

    # hand-drawn arrow, pointing down
    d = ImageDraw.Draw(img)
    line(d, (W / 2, 1130), (W / 2, 1330), GREEN, 9, 3.0, 2.0)
    line(d, (W / 2, 1330), (W / 2 - 62, 1246), GREEN, 9, 2.4, 4.0)
    line(d, (W / 2, 1330), (W / 2 + 62, 1246), GREEN, 9, 2.4, 6.0)

    caption(img, "STICKORA  ·  DOCUMENTARIES", 1520, 56, INK, 5, -0.4, drift=30 * (1 - e))
    return img


SCENES = [scene_title, scene_account, scene_money, scene_stamp, scene_end]


def frame(n):
    idx = n // FRAMES_PER_SCENE
    t = (n % FRAMES_PER_SCENE) / FRAMES_PER_SCENE
    img = STAGE.copy().convert("RGBA")
    img = SCENES[idx](img, t)

    # gentle push-in, like the film's slow camera drift
    scale = 1.0 + 0.022 * t
    if scale > 1.0:
        zw, zh = int(W * scale), int(H * scale)
        big = img.convert("RGB").resize((zw, zh), Image.BICUBIC)
        img = big.crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H)).convert("RGBA")

    gx, gy = (n * 37) % 200, (n * 61) % 140
    grain = GRAIN.crop((gx, gy, gx + W - 200, gy + H - 140)).resize((W, H), Image.BILINEAR)
    img = Image.blend(img.convert("RGB"), grain, 0.028).convert("RGBA")

    # trim bars last so the push-in crop never eats them
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, BAR_TOP], fill=GREEN)
    d.rectangle([0, H - BAR_BOTTOM, W, H], fill=GREEN)
    return img.convert("RGB")


def main():
    import imageio_ffmpeg

    total = FRAMES_PER_SCENE * N_SCENES
    tmp = os.path.join(ROOT, ".preview", "stills")
    os.makedirs(tmp, exist_ok=True)
    cmd = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for n in range(total):
        f = frame(n)
        if n % FRAMES_PER_SCENE == FRAMES_PER_SCENE - 6:
            f.save(os.path.join(tmp, f"still_{n:03d}.png"))
        p.stdin.write(f.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "replace")
    if p.wait() != 0:
        raise SystemExit(err[-2000:])
    print(f"wrote {OUT} ({total} frames, {total / FPS:.2f}s)")
    print("stills:", tmp)


if __name__ == "__main__":
    main()
