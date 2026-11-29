#!/usr/bin/env python3
"""Render the STICKORA 5-second vertical teaser as MOTION + SOUND (not a slideshow).

Same paper-and-marker look as the channel's film, but every scene is animated
frame by frame at 1080x1920 / 30fps: objects drop, slam, swing and wobble, the
chart draws itself, digits count, the stamp impacts, the arrow draws. A 48 kHz
stereo bed is synthesised with the picture (kicks, paper whooshes, ink ticks,
stamp thud, riser, final hit) and muxed in as AAC.

Run:  ./.venv/bin/python documentaries/nick-leeson/shorts/teaser_5s_motion.py
Out:  documentaries/nick-leeson/shorts/The_Teaser_5s_Motion_1080x1920.mp4
Deps: pillow, imageio-ffmpeg (fonts in brand/fonts)
"""
import math
import os
import random
import struct
import subprocess
import sys
import wave

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import teaser_5s as art  # noqa: E402  (shared paper stage, ink strokes, type)

W, H, FPS, FPS_SCENE = art.W, art.H, art.FPS, art.FRAMES_PER_SCENE
TOTAL = FPS_SCENE * art.N_SCENES
BAR_TOP, BAR_BOTTOM = art.BAR_TOP, art.BAR_BOTTOM
GREEN, INK, RED, YELLOW, PAPER = art.GREEN, art.INK, art.RED, art.YELLOW, art.PAPER
OUT = os.path.join(HERE, "The_Teaser_5s_Motion_1080x1920.mp4")
AUDIO = os.path.join(ROOT, ".preview", "teaser_5s_motion.wav")

_txt = {}


def txt(text, size, color, track=3, rot=0.0):
    key = (text, size, color, track, rot)
    if key not in _txt:
        _txt[key] = art.text_layer(text, art.marker(size), color, track, rot)
    return _txt[key]


def place(img, layer, cx, cy, scale=1.0, rot=0.0, alpha=1.0, shadow=65):
    L = layer
    if abs(scale - 1.0) > 0.001:
        L = L.resize((max(1, int(L.width * scale)), max(1, int(L.height * scale))), Image.LANCZOS)
    if rot:
        L = L.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        L = L.copy()
        L.putalpha(L.split()[3].point(lambda v: int(v * max(0.0, min(1.0, alpha)))))
    if shadow:
        a = L.split()[3]
        sh = Image.new("RGBA", L.size, (120, 106, 82, 0))
        sh.putalpha(a.point(lambda v: int(v * shadow / 255)))
        sh = sh.filter(ImageFilter.GaussianBlur(12))
        img.alpha_composite(sh, (int(cx - L.width / 2) + 7, int(cy - L.height / 2) + 11))
    img.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))


def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1.0 - (1.0 - p) ** 3


def ease_back(p):
    p = max(0.0, min(1.0, p))
    c = 1.70158
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def ease_in(p):
    p = max(0.0, min(1.0, p))
    return p * p


def splat(d, cx, cy, r, n=9, seed=4, color=RED):
    rnd = random.Random(seed)
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        dd = rnd.uniform(0.55, 1.0) * r
        x, y = cx + math.cos(a) * dd, cy + math.sin(a) * dd * 0.8
        rr = rnd.uniform(3, 8)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color + (rnd.randint(150, 225),))


def dust(img, cx, cy, k, spread=180):
    if k <= 0 or k >= 1:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(21)
    for _ in range(14):
        a = rnd.uniform(math.pi * 1.05, math.pi * 1.95)
        dd = spread * ease_out(k) * rnd.uniform(0.4, 1.0)
        x, y = cx + math.cos(a) * dd, cy + math.sin(a) * dd * 0.35
        rr = rnd.uniform(2, 9) * (0.6 + k)
        alpha = int(90 * (1 - k) ** 2)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(150, 138, 112, alpha))
    img.alpha_composite(layer)


# --------------------------------------------------------------------- scenes

def scene_title(img, f, t):
    drop = 8
    k = min(1.0, (f + 1) / drop)
    y = -260 + (470 + 260) * ease_back(k)
    if drop <= f < drop + 1:
        y = 470 + 16
        dust(img, W / 2, 640, 0.15, 220)
    elif drop + 1 <= f < drop + 2:
        y = 470 - 6
        dust(img, W / 2, 640, 0.45, 260)
    elif drop + 2 <= f < drop + 3:
        dust(img, W / 2, 640, 0.8, 290)

    card = Image.new("RGBA", (440, 430), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    art.poly(d, [(220, 40), (410, 360), (30, 360)], YELLOW, INK, 7, 2.2, 1.0)
    bang = txt("!", 210, INK, 0)
    card.alpha_composite(bang, (int(220 - bang.width / 2), int(165 - bang.height / 2)))
    place(img, card, W / 2, y + 90, scale=1.0 + 0.12 * (1 - ease_out(k)), rot=-4 * (1 - k), shadow=50)

    for i, (text, col, yy, at) in enumerate(
        [("THE TRADER", INK, 830, 10), ("WHO BROKE", INK, 960, 14), ("THE BANK", RED, 1100, 18)]
    ):
        p = (f - at + 1) / 4.0
        if p <= 0:
            continue
        place(img, txt(text, 122 if i < 2 else 132, col, 3, -1.4 if i % 2 == 0 else 1.2),
              W / 2, yy, scale=1.0 + 0.28 * (1 - ease_out(p)), alpha=min(1.0, p * 2.2), shadow=0)
    p = (f - 22 + 1) / 4.0
    if p > 0:
        place(img, txt("BARINGS  ·  1995", 54, INK, 3, -0.6), W / 2, 1265,
              alpha=min(1.0, p * 2.0), shadow=0)


def scene_account(img, f, t):
    p = min(1.0, (f + 1) / 9.0)
    cx = W / 2 + 620 * (1 - ease_back(p))
    rot = -2.6 - 9 * (1 - p)
    card = Image.new("RGBA", (880, 920), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    art.rect(d, (30, 30, 850, 890), INK, 7, 2.4, 1.0)
    head = txt("ERROR ACCOUNT", 66, INK, 2)
    card.alpha_composite(head, (int(440 - head.width / 2), 70))
    art.line(d, (110, 190), (770, 196), INK, 5, 2.0, 9.0)
    if f >= 12:
        for i in range(4):
            y = 660 + i * 54
            art.line(d, (110, y), (720 - (i % 3) * 90, y + 3), (170, 158, 132), 6, 1.6, 3 + i)

    digits = "88888"
    big_font = art.fit(230, digits, 600, 0)
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    widths = [probe.textlength(c, font=big_font) for c in digits]
    total = sum(widths)
    x = 440 - total / 2
    for i, ch in enumerate(digits):
        q = (f - (9 + i * 2) + 1) / 4.0
        if q > 0:
            layer = txt(ch, big_font.size, RED, 0)
            wx = x + widths[i] / 2 + (layer.width - probe.textlength(ch, font=big_font)) / 2 - 60
            place(card, layer, x + widths[i] / 2, 400, scale=1.0 + 0.7 * (1 - ease_out(q)),
                  rot=-8 * (1 - ease_out(q)), alpha=min(1.0, q * 2.4), shadow=0)
        x += widths[i]

    place(img, card, cx, 930, rot=rot, shadow=80)
    q = (f - 21 + 1) / 4.0
    if q > 0:
        place(img, txt("ONE SECRET ACCOUNT", 56, INK, 3, -0.5), W / 2, 1520,
              alpha=min(1.0, q * 2.0), shadow=0)


def scene_money(img, f, t):
    q = (f + 1) / 9.0
    if q > 0:
        place(img, txt("SENT TO JAPAN", 58, INK, 3, -0.4), W / 2, 700,
              scale=1.0 + 0.2 * (1 - ease_out(q)), alpha=min(1.0, q * 2), shadow=0)

    card = Image.new("RGBA", (900, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    art.rect(d, (30, 30, 870, 610), INK, 7, 2.2, 5.0)
    art.line(d, (110, 120), (110, 530), INK, 6, 1.8, 2.0)
    art.line(d, (110, 530), (820, 530), INK, 6, 1.8, 4.0)
    pts = [(150, 180), (300, 250), (430, 330), (560, 390), (690, 470), (790, 500)]
    drawn = ease_out((f - 4) / 14.0) * (len(pts) - 1)
    for i in range(len(pts) - 1):
        if drawn <= i:
            break
        frac = min(1.0, drawn - i)
        a, b = pts[i], pts[i + 1]
        end = (a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac)
        art.line(d, a, end, RED, 8, 2.2, 1.5 + i * 2)
        if frac >= 1.0:
            d.ellipse([b[0] - 9, b[1] - 9, b[0] + 9, b[1] + 9], fill=RED)
    d.ellipse([pts[0][0] - 9, pts[0][1] - 9, pts[0][0] + 9, pts[0][1] + 9], fill=RED)
    val = int(800 * ease_out((f - 6) / 12.0))
    lab = txt(f"£{val}m", 64, INK, 0)
    card.alpha_composite(lab, (int(730 - lab.width / 2), 85))

    place(img, card, W / 2, 1080 + 330 * (1 - ease_back(q)), rot=1.8, shadow=75)
    if f >= 20:
        p = (f - 20 + 1) / 4.0
        place(img, txt("LOSSES  £208,000,000", 58, RED, 2, 0.6), W / 2, 1470,
              scale=1.0 + 0.2 * (1 - ease_out(p)), alpha=min(1.0, p * 2), shadow=0)


def scene_stamp(img, f, t):
    place(img, txt("A 233-YEAR-OLD BANK", 58, INK, 3, -0.4), W / 2, 720, shadow=0)

    card = Image.new("RGBA", (820, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    art.rect(d, (30, 30, 790, 610), RED, 12, 3.0, 2.0)
    art.rect(d, (66, 66, 754, 574), RED, 5, 3.0, 6.0)
    sold = txt("SOLD", 110, RED, 6)
    card.alpha_composite(sold, (int(410 - sold.width / 2), 110))
    pound = art.text_layer("£1", art.hand(250), RED, 0, 0)
    card.alpha_composite(pound, (int(410 - pound.width / 2), 250))

    land = 7
    if f < land:
        p = (f + 1) / land
        scale, rot, cy, alpha = 1.0 + 1.9 * (1 - ease_in(p)), 16 - 23 * ease_in(p), 980, 0.55
    else:
        k = min(1.0, (f - land) / 6.0)
        scale, rot, cy, alpha = 1.0 + 0.05 * (1 - ease_out(k)), -7, 1080, 1.0
    place(img, card, W / 2, cy, scale=scale, rot=rot, alpha=alpha, shadow=40 if f < land else 80)

    if land <= f < land + 2:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        splat(ImageDraw.Draw(layer), W / 2, 1080, 330, 12, 4, RED)
        img.alpha_composite(layer)
    if f >= 16:
        q = (f - 16 + 1) / 4.0
        place(img, txt("1762  —  1995", 56, INK, 4, -0.5), W / 2, 1500,
              alpha=min(1.0, q * 2), shadow=0)


def scene_end(img, f, t):
    for text, col, yy, at, size in [("WATCH THE", INK, 780, 1, 118), ("FULL FILM", RED, 930, 5, 132)]:
        p = (f - at + 1) / 4.0
        if p > 0:
            place(img, txt(text, size, col, 3, -1.2 if col == INK else 1.4), W / 2, yy,
                  scale=1.0 + 0.3 * (1 - ease_out(p)), alpha=min(1.0, p * 2.2), shadow=0)
    if f >= 11:
        w = 620 * ease_out((f - 11) / 7.0)
        d = ImageDraw.Draw(img)
        art.line(d, (W / 2 - w / 2, 1042), (W / 2 + w / 2, 1048), GREEN, 9, 2.6, 5.0)
    if f >= 18:
        p = ease_out((f - 18) / 7.0)
        d = ImageDraw.Draw(img)
        y_end = 1130 + 200 * p
        art.line(d, (W / 2, 1130), (W / 2, y_end), GREEN, 9, 3.0, 2.0)
        if p > 0.75:
            q = (p - 0.75) / 0.25
            art.line(d, (W / 2, y_end), (W / 2 - 62 * q, y_end - 84 * q), GREEN, 9, 2.4, 4.0)
            art.line(d, (W / 2, y_end), (W / 2 + 62 * q, y_end - 84 * q), GREEN, 9, 2.4, 6.0)
    if f >= 23:
        q = (f - 23 + 1) / 4.0
        place(img, txt("STICKORA  ·  DOCUMENTARIES", 56, INK, 5, -0.4), W / 2, 1520,
              alpha=min(1.0, q * 2), shadow=0)


SCENES = [scene_title, scene_account, scene_money, scene_stamp, scene_end]

# frame numbers where the picture lands an impact, reused by the audio bed
IMPACTS = [8, 12, 16, 21, 9 + 8, 22, 24, 3 * FPS_SCENE + 7, 4 * FPS_SCENE + 5]


def head_offset(n):
    """Hand-held camera wobble, in pixels."""
    dx = int(round(1.6 * math.sin(n * 0.9) + 0.8 * math.sin(n * 2.3 + 1.1)))
    dy = int(round(1.4 * math.sin(n * 1.3 + 0.4) + 0.7 * math.sin(n * 3.1)))
    return dx, dy


def shake_amount(n):
    amp = 0.0
    for hit in IMPACTS:
        if n >= hit:
            amp = max(amp, 7.0 * math.exp(-(n - hit) / 2.2))
    return amp


def frame(n):
    idx = n // FPS_SCENE
    f = n % FPS_SCENE
    t = f / FPS_SCENE
    img = art.STAGE.copy().convert("RGBA")
    SCENES[idx](img, f, t)  # scenes draw in place

    scale = 1.0 + 0.022 * t
    if scale > 1.0:
        zw, zh = int(W * scale), int(H * scale)
        big = img.convert("RGB").resize((zw, zh), Image.BICUBIC)
        img = big.crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H)).convert("RGBA")

    gx, gy = (n * 41) % 200, (n * 67) % 140
    grain = art.GRAIN.crop((gx, gy, gx + W - 200, gy + H - 140)).resize((W, H), Image.BILINEAR)
    img = Image.blend(img.convert("RGB"), grain, 0.03)

    amp = shake_amount(n)
    dx, dy = head_offset(n)
    if amp > 0.2:
        dx += int(round(amp * math.sin(n * 5.3)))
        dy += int(round(amp * math.cos(n * 4.7)))

    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, BAR_TOP], fill=GREEN)
    d.rectangle([0, H - BAR_BOTTOM, W, H], fill=GREEN)

    if dx or dy:
        img = img.transform(
            (W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy),
            resample=Image.BILINEAR, fillcolor=PAPER,
        )
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, BAR_TOP], fill=GREEN)
        d.rectangle([0, H - BAR_BOTTOM, W, H], fill=GREEN)
    return img


# ---------------------------------------------------------------------- audio

SR = 48000
DUR = TOTAL / FPS
N = int(SR * DUR)


def mix(buf, start, samples, pan=0.0):
    i0 = int(start * SR)
    lg, rg = 0.5 * (1 - max(0.0, pan)), 0.5 * (1 + max(0.0, pan))
    for k, v in enumerate(samples):
        i = i0 + k
        if 0 <= i < N:
            buf[0][i] += v * lg * 2
            buf[1][i] += v * rg * 2


def kick():
    out = []
    ph = 0.0
    dur = 0.26
    for i in range(int(SR * dur)):
        t = i / SR
        f = 46 + 110 * math.exp(-t * 18)
        ph += 2 * math.pi * f / SR
        out.append(0.85 * math.sin(ph) * math.exp(-t * 11))
    return out


def click(amp=0.35, freq=1900):
    out = []
    for i in range(int(SR * 0.035)):
        t = i / SR
        n = random.uniform(-1, 1)
        out.append(amp * (0.6 * n * math.exp(-t * 220) + 0.4 * math.sin(2 * math.pi * freq * t) * math.exp(-t * 90)))
    return out


def whoosh():
    out = []
    dur = 0.38
    prev = 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        p = t / dur
        a = math.sin(math.pi * p) ** 2
        n = random.uniform(-1, 1)
        cutoff = 0.04 + 0.30 * (1 - p) ** 2
        prev = prev + cutoff * (n - prev)
        out.append(0.5 * prev * a)
    return out


def thud():
    out = []
    dur = 0.45
    ph = 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        f = 38 + 75 * math.exp(-t * 14)
        ph += 2 * math.pi * f / SR
        body = math.sin(ph) * math.exp(-t * 8)
        n = random.uniform(-1, 1) * math.exp(-t * 60) * 0.5
        out.append(0.95 * (body + n))
    return out


def riser():
    out = []
    dur = 0.42
    ph = 0.0
    prev = 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        p = t / dur
        f = 160 + 700 * p * p
        ph += 2 * math.pi * f / SR
        n = random.uniform(-1, 1)
        prev = prev + (0.05 + 0.25 * p) * (n - prev)
        out.append((0.22 * p * p) * (0.55 * prev + 0.45 * math.sin(ph)))
    return out


def crash():
    out = []
    dur = 0.55
    prev = 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        n = random.uniform(-1, 1)
        prev = prev + 0.55 * (n - prev)
        hi = n - prev
        out.append(0.55 * (hi * math.exp(-t * 9) + 0.4 * math.sin(2 * math.pi * 62 * t) * math.exp(-t * 6)))
    return out


def build_audio(path):
    buf = [[0.0] * N, [0.0] * N]

    # pulse bed: 8th notes at 120bpm
    step = 0.25
    k = 0
    t = 0.0
    while t < DUR - 0.06:
        mix(buf, t, kick(), pan=0.0 if k % 2 == 0 else 0.12)
        t += step
        k += 1

    # paper whooshes before each cut
    for cut in (0.84, 1.84, 2.84, 3.84):
        if cut + 0.4 < DUR:
            mix(buf, cut, whoosh(), pan=-0.35)

    # ink ticks on text/digit landings
    for hit in IMPACTS:
        tt = hit / FPS
        mix(buf, tt, click(0.30, 2100), pan=0.25)
    for i in range(5):
        mix(buf, (FPS_SCENE + 9 + i * 2) / FPS, click(0.18, 2600), pan=-0.2)

    # stamp impact + riser + final hit
    mix(buf, (3 * FPS_SCENE + 7) / FPS, thud(), pan=0.05)
    mix(buf, (3 * FPS_SCENE + 8) / FPS, crash(), pan=-0.15)
    mix(buf, (4 * FPS_SCENE - 6) / FPS, riser(), pan=0.2)
    mix(buf, (4 * FPS_SCENE + 1) / FPS, thud(), pan=-0.1)

    # warm low bed
    for i in range(N):
        t = i / SR
        amp = 0.045 * (0.75 + 0.25 * math.sin(2 * math.pi * 0.7 * t))
        v = (
            math.sin(2 * math.pi * 55 * t)
            + 0.5 * math.sin(2 * math.pi * 82.5 * t + 0.6)
            + 0.28 * math.sin(2 * math.pi * 110 * t + 1.2)
        )
        buf[0][i] += v * amp
        buf[1][i] += v * amp

    # soft limit + normalise, fade the last 60ms
    peak = max(1e-6, max(max(abs(v) for v in buf[0]), max(abs(v) for v in buf[1])))
    gain = 0.92 / peak
    fade = int(SR * 0.06)
    frames = bytearray()
    for i in range(N):
        env = 1.0
        if i > N - fade:
            env = (N - i) / fade
        l = math.tanh(buf[0][i] * gain * 1.15) * env
        r = math.tanh(buf[1][i] * gain * 1.15) * env
        frames += struct.pack("<hh", int(l * 32767), int(r * 32767))

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))
    return path


# ----------------------------------------------------------------------- main

def main():
    import imageio_ffmpeg

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    silent = os.path.join(ROOT, ".preview", "teaser_5s_motion_silent.mp4")
    os.makedirs(os.path.dirname(silent), exist_ok=True)
    stills = os.path.join(ROOT, ".preview", "motion_stills")
    os.makedirs(stills, exist_ok=True)
    for f in os.listdir(stills):
        os.remove(os.path.join(stills, f))

    cmd = [
        ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", silent,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for n in range(TOTAL):
        fr = frame(n)
        p.stdin.write(fr.tobytes())
        if n in (9, 12, 26, 40, 70, 100, 106, 128, 145):
            fr.save(os.path.join(stills, f"still_{n:03d}.png"))
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "replace")
    if p.wait() != 0:
        raise SystemExit(err[-2000:])

    build_audio(AUDIO)
    mux = [
        ff, "-y", "-i", silent, "-i", AUDIO,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart", OUT,
    ]
    r = subprocess.run(mux, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr[-2000:])
    print(f"wrote {OUT} ({TOTAL} frames, {DUR:.2f}s, h264+aac)")
    print("stills:", stills)


if __name__ == "__main__":
    main()
