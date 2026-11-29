#!/usr/bin/env python3
"""Render the STICKORA 5-second vertical teaser: 1080x1920, 30fps, 5 scenes x 1s.

House look: near-black stage, cream/gold/red condensed caps, cream nametag pill,
gold hairlines, paper grain, stamp. No external footage needed.

Run:  ./.venv/bin/python documentaries/nick-leeson/shorts/teaser_5s.py
Deps: pillow, imageio-ffmpeg (see brand/fonts for the bundled type)
"""
import os
import random
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FONTS = os.path.join(ROOT, "brand", "fonts")
ENDCARD = os.path.join(ROOT, "brand", "stickora_endcard.png")
OUT = os.path.join(HERE, "The_Teaser_5s_1080x1920.mp4")

W, H, FPS, SCENE = 1080, 1920, 30, 1.0
N_SCENES = 5
FRAMES_PER_SCENE = int(FPS * SCENE)

CREAM = (247, 242, 230)
GOLD = (240, 197, 90)
RED = (205, 40, 40)
INK = (11, 12, 14)

_cache = {}


def font(name, size):
    key = (name, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _cache[key]


def anton(size):
    return font("Anton-Regular.ttf", size)


def bebas(size):
    return font("BebasNeue-Regular.ttf", size)


def ease(t):
    return 1.0 - (1.0 - max(0.0, min(1.0, t))) ** 3


def backdrop():
    """Vertical gradient stage plus a faint warm glow behind the subject."""
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        a = int(6 + 14 * (1 - abs(k - 0.45) * 2))
        d.line([(0, y), (W, y)], fill=(INK[0] + a // 4, INK[1] + a // 5, INK[2] + a // 6))
    glow = Image.new("L", (24, 43), 0)
    gp = glow.load()
    for y in range(43):
        for x in range(24):
            dx = (x - 11.5) / 12.0
            dy = (y - 19.0) / 21.5
            r = (dx * dx + dy * dy) ** 0.5
            gp[x, y] = int(60 * max(0.0, 1.0 - r) ** 2)
    warm = Image.new("RGB", (W, H), (74, 52, 18))
    img = Image.composite(warm, img, glow.resize((W, H), Image.BICUBIC).point(lambda v: v))
    return img


def vignette():
    sm = Image.new("L", (16, 28), 0)
    px = sm.load()
    for y in range(28):
        for x in range(16):
            dx = (x - 7.5) / 8.6
            dy = (y - 13.5) / 15.0
            px[x, y] = int(150 * max(0.0, ((dx * dx + dy * dy) ** 0.5) - 0.22) ** 1.5)
    return sm.resize((W, H), Image.BICUBIC)


def noise_tile():
    random.seed(7)
    return Image.effect_noise((W, H), 26).convert("RGB")


VIG = vignette()
GRAIN = noise_tile()
STAGE = backdrop()


def text_layer(text, fnt, fill, tracking=0, rot=0.0):
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    bbox = probe.textbbox((0, 0), text, font=fnt)
    if tracking:
        widths = [probe.textlength(c, font=fnt) for c in text]
        total = sum(widths) + tracking * (len(text) - 1)
    else:
        total = bbox[2] - bbox[0]
    hgt = bbox[3] - bbox[1]
    pad = 60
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


def put(img, layer, cx, cy, shadow=0.55):
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", layer.size, (0, 0, 0, int(255 * shadow))), (0, 0), layer)
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        img.alpha_composite(sh, (int(cx - layer.width / 2) + 5, int(cy - layer.height / 2) + 9))
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def kicker(img, text, cx, y, color=GOLD, size=46, tracking=7):
    put(img, text_layer(text, bebas(size), color, tracking), cx, y, shadow=0.35)


def headline(img, text, cx, y, color=CREAM, size=150, rot=0.0, drift=0.0):
    put(img, text_layer(text, anton(size), color, rot=rot), cx, y + drift)


def chrome(img, tag, badge="FULL FILM"):
    """Nametag pill top-left, gold hairlines, gold badge bottom."""
    d = ImageDraw.Draw(img)
    d.line([(64, 150), (W - 64, 150)], fill=GOLD + (150,), width=3)
    d.line([(64, H - 150), (W - 64, H - 150)], fill=GOLD + (150,), width=3)

    f = bebas(52)
    track = 5
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    tw = sum(probe.textlength(c, font=f) for c in tag) + track * (len(tag) - 1)
    pad_x, h = 34, 84
    x0, y0 = 76, 196
    d.rounded_rectangle([x0, y0, x0 + tw + 2 * pad_x, y0 + h], radius=h // 2, fill=CREAM)
    x = x0 + pad_x
    for c in tag:
        d.text((x, y0 + 12), c, font=f, fill=(16, 16, 18))
        x += probe.textlength(c, font=f) + track

    bf = bebas(44)
    btrack = 6
    bw = sum(probe.textlength(c, font=bf) for c in badge) + btrack * (len(badge) - 1)
    bx0, by0 = W - 76 - (bw + 68), H - 268
    d.rounded_rectangle([bx0, by0, bx0 + bw + 68, by0 + 76], radius=38, fill=GOLD)
    x = bx0 + 34
    for c in badge:
        d.text((x, by0 + 12), c, font=bf, fill=(18, 16, 10))
        x += probe.textlength(c, font=bf) + btrack
    return img


def scene_title(img, t):
    e = ease(t / 0.55)
    chrome(img, "STICKORA")
    kicker(img, "A STICKORA DOCUMENTARY", W / 2, 640, CREAM, 44, 9)
    headline(img, "THE TRADER", W / 2, 810, CREAM, 140, -1.5, 70 * (1 - e))
    headline(img, "WHO BROKE", W / 2, 960, CREAM, 140, 1.5, 70 * (1 - e))
    headline(img, "THE BANK", W / 2, 1120, GOLD, 150, -2.0, 70 * (1 - e))
    kicker(img, "BARINGS  ·  1995", W / 2, 1300, (247, 242, 230), 44, 8)
    return img


def scene_account(img, t):
    e = ease(t / 0.5)
    chrome(img, "THE ACCOUNT")
    d = ImageDraw.Draw(img)
    r = int(355 * (0.92 + 0.08 * e))
    d.ellipse([W / 2 - r, 950 - r, W / 2 + r, 950 + r], outline=GOLD + (110,), width=8)
    kicker(img, "ONE TRADER.", W / 2, 500, CREAM, 66, 8)
    headline(img, "88888", W / 2, 950, RED, 300, -3.0, 60 * (1 - e))
    kicker(img, "ONE SECRET ACCOUNT.", W / 2, 1400, GOLD, 66, 8)
    kicker(img, "ESC  88888", W / 2, 1490, (247, 242, 230), 34, 12)
    return img


def scene_money(img, t):
    e = ease(t / 0.5)
    chrome(img, "THE BET")
    kicker(img, "SENT TO JAPAN", W / 2, 620, CREAM, 64, 8)
    headline(img, "£800,000,000", W / 2, 880, GOLD, 128, -1.5, 70 * (1 - e))
    d = ImageDraw.Draw(img)
    d.line([(300, 1030), (W - 300, 1030)], fill=RED + (200,), width=6)
    kicker(img, "IN ONE YEAR", W / 2, 1120, CREAM, 50, 10)
    kicker(img, "LOSSES  £208,000,000", W / 2, 1300, RED, 56, 6)
    return img


def scene_stamp(img, t):
    e = ease(t / 0.5)
    chrome(img, "THE END")
    kicker(img, "A 233-YEAR-OLD BANK", W / 2, 660, CREAM, 60, 7)
    kicker(img, "SOLD FOR ONE POUND", W / 2, 760, CREAM, 60, 7)
    layer = text_layer("SOLD £1", anton(150), RED)
    box = Image.new("RGBA", (layer.width + 40, layer.height + 40), (0, 0, 0, 0))
    box.alpha_composite(layer, (20, 20))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([18, 18, box.width - 18, box.height - 18], radius=26, outline=RED + (235,), width=10)
    box = box.rotate(-6.0, resample=Image.BICUBIC, expand=True)
    put(img, box, W / 2, 1030, shadow=0.35)
    kicker(img, "1762  —  1995", W / 2, 1400, GOLD, 46, 9)
    return img


def scene_end(img, t):
    e = ease(t / 0.6)
    card = Image.open(ENDCARD).convert("RGB").resize((W, H), Image.LANCZOS)
    zoom = 1.0 + 0.03 * e
    if zoom > 1.0:
        zw, zh = int(W * zoom), int(H * zoom)
        big = card.resize((zw, zh), Image.LANCZOS)
        card = big.crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    img.paste(card, (0, 0))
    return img


SCENES = [scene_title, scene_account, scene_money, scene_stamp, scene_end]


def frame(n):
    idx = n // FRAMES_PER_SCENE
    t = (n % FRAMES_PER_SCENE) / FRAMES_PER_SCENE
    img = STAGE.copy().convert("RGBA")
    img = SCENES[idx](img, t)

    # gentle push-in on every scene
    scale = 1.0 + 0.02 * t
    if scale > 1.0:
        zw, zh = int(W * scale), int(H * scale)
        big = img.convert("RGB").resize((zw, zh), Image.BICUBIC)
        img = big.crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H)).convert("RGBA")

    black = Image.new("L", VIG.size, 0)
    img.alpha_composite(Image.merge("RGBA", (black, black, black, VIG)))

    # paper grain, drifting per frame
    gx, gy = (n * 37) % 220, (n * 61) % 160
    grain = GRAIN.crop((gx, gy, gx + W - 220, gy + H - 160)).resize((W, H), Image.BILINEAR)
    img = Image.blend(img.convert("RGB"), grain, 0.045).convert("RGBA")

    # cut flash
    local = n % FRAMES_PER_SCENE
    if local < 3:
        flash = Image.new("RGBA", (W, H), CREAM + (max(0, 22 - local * 8),))
        img.alpha_composite(flash)
    return img.convert("RGB")


def main():
    import imageio_ffmpeg

    total = FRAMES_PER_SCENE * N_SCENES
    tmp = tempfile.mkdtemp(prefix="teaser_")
    cmd = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for n in range(total):
        f = frame(n)
        if n in (0, FRAMES_PER_SCENE * 1, FRAMES_PER_SCENE * 2, FRAMES_PER_SCENE * 3, FRAMES_PER_SCENE * 4 + 8):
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
