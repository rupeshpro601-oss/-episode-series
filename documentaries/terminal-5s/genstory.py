#!/usr/bin/env python3
"""Render 'The Terminal Man' — 5-second Stickora micro documentary (9:16, 1080x1920, 30fps).

Stickora style per the master prompts: dark navy environments, cream/yellow/red accents,
thick outlines, unique designed cast, scene variety (wide/closeup/medium/detail/end card),
safe-zone captions, curiosity-gap CTA on the official brand end card.
Outputs demo_5s.mp4 and thumbnail.png in this folder.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
DRAW_W, DRAW_H = 1296, 2304
FPS = 30
SECONDS = 5
FONT_SIZE = 64

NAVY_TOP = (11, 18, 32)
NAVY_MID = (22, 32, 58)
GLOW = (196, 128, 74)
CREAM = (247, 242, 230, 255)
YELLOW = (245, 205, 100, 255)
RED = (235, 80, 70, 255)
OUTLINE = (8, 10, 18, 255)

FONT_CANDIDATES = [
    os.path.join(HERE, "DejaVuSans-Bold.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size=FONT_SIZE):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    try:
        import matplotlib
        return ImageFont.truetype(
            os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf"),
            size)
    except ImportError:
        sys.exit("No bold TTF font found; drop DejaVuSans-Bold.ttf next to this script.")


def navy_gradient():
    top = np.array(NAVY_TOP, dtype=float)
    mid = np.array(NAVY_MID, dtype=float)
    glow = np.array(GLOW, dtype=float)
    img = np.zeros((DRAW_H, DRAW_W, 3), dtype=np.uint8)
    for y in range(DRAW_H):
        f = y / DRAW_H
        if f < 0.55:
            c = top + (mid - top) * (f / 0.55)
        elif f < 0.80:
            c = mid + (glow - mid) * ((f - 0.55) / 0.25) ** 2
        else:
            c = glow + (np.array([30, 22, 40]) - glow) * ((f - 0.80) / 0.20)
        img[y, :] = c
    return Image.fromarray(img).convert("RGBA")


def thick_ellipse(d, box, fill, width=6):
    d.ellipse(box, fill=fill, outline=OUTLINE, width=width)


def thick_rect(d, box, fill, width=6, radius=0):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=OUTLINE, width=width)


def draw_mehran(d, cx, base, s=1.0, emotion="serene", head_cy=None):
    """Designed cast character: long grey hair, full beard, tan coat."""
    head_r = int(74 * s)
    if head_cy is not None:
        head_y = head_cy
        base = head_cy + int(430 * s)
    else:
        head_y = base - int(430 * s)
    skin = (201, 160, 106, 255)
    hair = (184, 180, 172, 255)
    hair_dark = (148, 144, 136, 255)
    coat = (138, 122, 94, 255)
    # shoulders / long coat
    d.polygon([(cx - int(120 * s), base), (cx + int(120 * s), base),
               (cx + int(88 * s), head_y + head_r + int(30 * s)),
               (cx - int(88 * s), head_y + head_r + int(30 * s))], fill=coat, outline=OUTLINE)
    d.line([cx, head_y + head_r + int(30 * s), cx, base - int(10 * s)], fill=OUTLINE, width=int(4 * s) + 2)
    # long hair falling behind the shoulders
    d.rounded_rectangle([cx - int(100 * s), head_y - int(30 * s), cx + int(100 * s), head_y + int(185 * s)],
                        radius=int(48 * s), fill=hair_dark, outline=OUTLINE, width=int(5 * s) + 2)
    # face
    thick_ellipse(d, [cx - head_r, head_y - head_r, cx + head_r, head_y + head_r], skin, width=int(5 * s) + 2)
    # hair cap over the crown
    d.pieslice([cx - int(84 * s), head_y - int(88 * s), cx + int(84 * s), head_y + int(52 * s)],
               180, 360, fill=hair, outline=OUTLINE, width=int(4 * s) + 2)
    # full grey beard from the jaw down
    d.rounded_rectangle([cx - int(66 * s), head_y + int(26 * s), cx + int(66 * s), head_y + int(140 * s)],
                        radius=int(52 * s), fill=hair, outline=OUTLINE, width=int(4 * s) + 2)
    # eyes + brows
    ey = head_y - int(20 * s)
    for ex in (-28, 28):
        thick_ellipse(d, [cx + int(ex * s) - int(9 * s), ey - int(9 * s),
                          cx + int(ex * s) + int(9 * s), ey + int(9 * s)], (20, 18, 24, 255), width=0)
        d.line([cx + int((ex - 18) * s), ey - int(26 * s), cx + int((ex + 18) * s),
                ey - int((26 if emotion != "worried" else 20) * s)], fill=OUTLINE, width=int(6 * s) + 2)


def draw_officer(d, cx, base, s=1.0):
    head_r = int(64 * s)
    head_y = base - int(400 * s)
    skin = (217, 168, 118, 255)
    navy = (38, 48, 74, 255)
    d.polygon([(cx - int(110 * s), base), (cx + int(110 * s), base),
               (cx + int(78 * s), head_y + head_r + int(24 * s)),
               (cx - int(78 * s), head_y + head_r + int(24 * s))], fill=navy, outline=OUTLINE)
    thick_ellipse(d, [cx - head_r, head_y - head_r, cx + head_r, head_y + head_r], skin, width=int(5 * s) + 2)
    # moustache
    d.rounded_rectangle([cx - int(30 * s), head_y + int(28 * s), cx + int(30 * s), head_y + int(44 * s)],
                        radius=int(8 * s), fill=(26, 20, 16, 255))
    for ex in (-24, 24):
        thick_ellipse(d, [cx + int(ex * s) - int(8 * s), head_y - int(4 * s),
                          cx + int(ex * s) + int(8 * s), head_y + int(12 * s)], (20, 18, 24, 255), width=0)
    # peaked cap
    d.rounded_rectangle([cx - int(74 * s), head_y - head_r - int(34 * s), cx + int(74 * s), head_y - head_r + int(16 * s)],
                        radius=int(16 * s), fill=navy, outline=OUTLINE, width=int(5 * s) + 2)
    d.rounded_rectangle([cx - int(96 * s), head_y - head_r - int(2 * s), cx + int(96 * s), head_y - head_r + int(18 * s)],
                        radius=int(8 * s), fill=(20, 26, 42, 255), outline=OUTLINE, width=int(4 * s) + 2)


def scene_terminal(t01):
    """Beat 1 (wide): glass wall, departure board, tiny mehran with suitcase."""
    bg = navy_gradient()
    d = ImageDraw.Draw(bg)
    floor = int(DRAW_H * 0.78)
    d.rectangle([0, floor, DRAW_W, DRAW_H], fill=(24, 30, 48, 255), outline=OUTLINE, width=6)
    # glass wall mullions with night windows
    for i in range(5):
        x = int(40 + i * (DRAW_W - 80) / 4)
        d.line([x, int(DRAW_H * 0.06), x, floor], fill=(60, 74, 110, 255), width=8)
    # runway lights through glass
    for i in range(12):
        x = int(60 + i * (DRAW_W - 120) / 11)
        y = int(DRAW_H * 0.68) + (8 if i % 3 else 0)
        thick_ellipse(d, [x - 7, y - 7, x + 7, y + 7], YELLOW if i % 2 else CREAM, width=0)
    # departure board
    bx, by = int(DRAW_W * 0.10), int(DRAW_H * 0.10)
    thick_rect(d, [bx, by, bx + int(DRAW_W * 0.42), by + 250], (14, 18, 30, 255), width=8, radius=14)
    f = load_font(44)
    for row, col in enumerate((YELLOW, CREAM, RED)):
        d.text((bx + 28, by + 26 + row * 72), ["CDG  23:59", "FLIGHT  DELAYED", "STATUS  ? ? ?"][row],
               font=f, fill=col)
    # lone figure with suitcase
    draw_mehran(d, int(DRAW_W * 0.62), floor + 8, s=0.62, emotion="serene")
    sx = int(DRAW_W * 0.62) + int(150 * 0.62)
    thick_rect(d, [sx - 52, floor - 118, sx + 52, floor + 4], (94, 62, 44, 255), width=6, radius=12)
    caption = "18 YEARS IN ONE AIRPORT"
    return bg, caption


def scene_closeup(t01):
    """Beat 2 (closeup): mehran's face fills the frame, serene."""
    bg = navy_gradient()
    d = ImageDraw.Draw(bg)
    draw_mehran(d, DRAW_W // 2, 0, s=6.2, emotion="serene", head_cy=int(DRAW_H * 0.42))
    caption = "HIS PAPERS VANISHED IN 1988"
    return bg, caption


def scene_bench(t01):
    """Beat 3 (medium): red benches, officer checking papers, mehran seated with suitcase."""
    bg = navy_gradient()
    d = ImageDraw.Draw(bg)
    floor = int(DRAW_H * 0.82)
    d.rectangle([0, floor, DRAW_W, DRAW_H], fill=(24, 30, 48, 255), outline=OUTLINE, width=6)
    # red bench: chunky backrest, seat plank, two legs
    bx, by = int(DRAW_W * 0.06), int(DRAW_H * 0.58)
    thick_rect(d, [bx, by - 330, bx + int(DRAW_W * 0.52), by - 250], (150, 46, 40, 255), width=6, radius=14)
    thick_rect(d, [bx, by, bx + int(DRAW_W * 0.52), by + 64], (168, 54, 48, 255), width=6, radius=14)
    for lx in range(2):
        lx0 = bx + 40 + lx * int(DRAW_W * 0.44)
        thick_rect(d, [lx0, by + 64, lx0 + 44, floor], (110, 34, 30, 255), width=6, radius=8)
    # seated mehran on the bench, suitcase at his feet
    draw_mehran(d, int(DRAW_W * 0.26), by + 40, s=1.05, emotion="serene")
    sx = int(DRAW_W * 0.26) + 130
    thick_rect(d, [sx - 60, by - 80, sx + 60, by + 44], (94, 62, 44, 255), width=6, radius=14)
    # officer standing, papers held at chest height
    draw_officer(d, int(DRAW_W * 0.74), floor + 6, s=1.15)
    ocy = floor - int(240 * 1.15)
    thick_rect(d, [int(DRAW_W * 0.74) - 110, ocy, int(DRAW_W * 0.74) + 50, ocy + 110],
               CREAM, width=5, radius=8)
    d.line([int(DRAW_W * 0.74) - 110, ocy + 28, int(DRAW_W * 0.74) - 20, ocy + 28], fill=(140, 156, 176, 255), width=7)
    d.line([int(DRAW_W * 0.74) - 110, ocy + 60, int(DRAW_W * 0.74) - 40, ocy + 60], fill=(140, 156, 176, 255), width=7)
    caption = "NEITHER COUNTRY WOULD TAKE HIM"
    return bg, caption


def scene_passport(t01):
    """Beat 4 (detail): worn passport with red stamp, airliner past the window."""
    bg = navy_gradient()
    d = ImageDraw.Draw(bg)
    # window with climbing jet
    wx, wy = int(DRAW_W * 0.08), int(DRAW_H * 0.08)
    thick_rect(d, [wx, wy, wx + int(DRAW_W * 0.84), wy + int(DRAW_H * 0.34)], (16, 24, 44, 255), width=8, radius=20)
    jx = wx + int(DRAW_W * 0.16) + int(t01 * DRAW_W * 0.42)
    jy = wy + int(DRAW_H * 0.24) - int(t01 * DRAW_H * 0.12)
    d.polygon([(jx, jy), (jx + 170, jy), (jx + 210, jy + 18), (jx + 40, jy + 18)], fill=(210, 214, 224, 255), outline=OUTLINE)
    d.polygon([(jx + 70, jy + 10), (jx + 10, jy - 26), (jx + 90, jy + 6)], fill=(160, 166, 180, 255), outline=OUTLINE)
    d.line([jx + 150, jy - 2, jx + 196, jy - 44], fill=(220, 150, 90, 255), width=8)
    # worn passport
    px, py = int(DRAW_W * 0.24), int(DRAW_H * 0.50)
    thick_rect(d, [px, py, px + int(DRAW_W * 0.52), py + int(DRAW_H * 0.30)], (52, 74, 96, 255), width=8, radius=16)
    d.text((px + 60, py + 56), "PASSEPORT", font=load_font(56), fill=(214, 200, 160, 255))
    for i in range(5):
        d.line([px + 60, py + 170 + i * 52, px + int(DRAW_W * 0.52) - 60 - (i % 2) * 80, py + 170 + i * 52],
               fill=(140, 156, 176, 255), width=6)
    stamp_a = -18
    sx, sy = px + int(DRAW_W * 0.30), py + int(DRAW_H * 0.06)
    stamp = Image.new("RGBA", (360, 160), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([4, 4, 356, 156], radius=24, outline=RED, width=10)
    sd.text((58, 44), "REFUSE", font=load_font(64), fill=RED)
    stamp = stamp.rotate(stamp_a, expand=True, resample=Image.BICUBIC)
    bg.alpha_composite(stamp, (sx, sy))
    caption = "HOLLYWOOD MADE HIS STORY A FILM"
    return bg, caption


def scene_endcard(t01):
    """Beat 5: official Stickora end card, slow zoom, curiosity-gap overlay."""
    card = Image.open(os.path.join(HERE, "stickora_endcard.png")).convert("RGBA")
    card = card.resize((DRAW_W, DRAW_H), Image.LANCZOS)
    zoom = 1.05 + 0.06 * t01
    cw, ch = int(DRAW_W / zoom), int(DRAW_H / zoom)
    card = card.crop(((DRAW_W - cw) // 2, (DRAW_H - ch) // 2,
                      (DRAW_W - cw) // 2 + cw, (DRAW_H - ch) // 2 + ch)).resize((DRAW_W, DRAW_H), Image.LANCZOS)
    d = ImageDraw.Draw(card)
    f = load_font(58)
    txt = "HE NEVER WATCHED THE FILM."
    tw = d.textlength(txt, font=f)
    x, y = (DRAW_W - tw) / 2, int(DRAW_H * 0.52)
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4)]:
        d.text((x + dx, y + dy), txt, font=f, fill=(0, 0, 0, 230))
    d.text((x, y), txt, font=f, fill=YELLOW)
    caption = None
    return card, caption


def caption_layer(text, font):
    layer = Image.new("RGBA", (DRAW_W, DRAW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    max_w = int(DRAW_W * 0.84)
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    total = len(lines) * int(FONT_SIZE * 1.3)
    y = int(DRAW_H * 0.885) - total
    for line in lines:
        wpx = d.textlength(line, font=font)
        x = (DRAW_W - wpx) / 2
        for dx, dy in [(-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, 4), (-4, 4), (4, -4)]:
            d.text((x + dx, y + dy), line, font=font, fill=(0, 0, 0, 220))
        d.text((x, y), line, font=font, fill=CREAM)
        y += int(FONT_SIZE * 1.3)
    return layer


def vignette():
    yy, xx = np.mgrid[0:DRAW_H, 0:DRAW_W]
    cx, cy = DRAW_W / 2, DRAW_H / 2
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    a = np.clip((r - 0.70) / 0.58, 0, 1) ** 1.6 * 150
    v = np.zeros((DRAW_H, DRAW_W, 4), dtype=np.uint8)
    v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, "RGBA")


SCENES = [scene_terminal, scene_closeup, scene_bench, scene_passport, scene_endcard]


def ken_burns(img, idx, t01):
    zoom = 1.06 + 0.12 * t01 if idx % 2 == 0 else 1.18 - 0.12 * t01
    if idx == 4:
        return img.resize((W, H), Image.LANCZOS)
    cw, ch = int(DRAW_W / zoom), int(DRAW_H / zoom)
    max_x, max_y = DRAW_W - cw, DRAW_H - ch
    ox = int(max_x * (0.5 + 0.5 * math.sin(idx * 2.1) * t01))
    oy = int(max_y * (0.5 + 0.5 * math.cos(idx * 1.7) * t01))
    return img.crop((ox, oy, ox + cw, oy + ch)).resize((W, H), Image.LANCZOS)


def render_thumbnail():
    spec = json.load(open(os.path.join(HERE, "thumbnail_spec.json")))
    font = load_font()
    hero_scene, _ = scene_closeup(0.35)
    hero = hero_scene.crop((0, 0, DRAW_W, DRAW_H)).resize((H, H), Image.LANCZOS)
    thumb = Image.new("RGBA", (1280, 720), NAVY_TOP + (255,))
    hero_side = hero.crop((int(hero.width * 0.30), 0, int(hero.width * 0.30) + 720, 720)).resize((720, 720), Image.LANCZOS)
    thumb.alpha_composite(hero_side, (0, 0))
    # panel
    px = spec["panel_x"]
    d = ImageDraw.Draw(thumb)
    d.rectangle([px - 26, 0, 1280, 720], fill=(13, 18, 32, 235))
    fbig = load_font(70)
    y = spec["text_y0"]
    for text, rgb, size, rot in spec["lines"]:
        f = load_font(size)
        tw = d.textlength(text, font=f)
        x = px + (1280 - px - tw) / 2 - 20
        for ddx, ddy in [(-4, 0), (4, 0), (0, -4), (0, 4)]:
            d.text((x + ddx, y + ddy), text, font=f, fill=(0, 0, 0, 230))
        d.text((x, y), text, font=f, fill=tuple(rgb) + (255,))
        y += int(size * 1.18) + spec["line_gap"]
    fsub = load_font(34)
    for sub in spec["sub"]:
        tw = d.textlength(sub, font=fsub)
        d.text((px + (1280 - px - tw) / 2 - 20, y + 8), sub, font=fsub, fill=(168, 174, 190, 255))
        y += 46
    # stamp
    st = spec["stamp"]
    fst = load_font(st["size"])
    stw = d.textlength(st["text"], font=fst)
    sx, sy = px + 30, 620
    d.rounded_rectangle([sx - 18, sy - 12, sx + stw + 18, sy + st["size"] + 12], radius=16,
                        outline=tuple(st["border"]) + (255,), width=6)
    d.text((sx, sy), st["text"], font=fst, fill=tuple(st["color"]) + (255,))
    # badge + nametag on hero side
    fbadge = load_font(30)
    d.rounded_rectangle([24, 24, 24 + d.textlength(spec["badge"], font=fbadge) + 36, 78], radius=16,
                        fill=(235, 80, 70, 255), outline=OUTLINE, width=4)
    d.text((42, 32), spec["badge"], font=fbadge, fill=(24, 20, 24, 255))
    fnam = load_font(34)
    nw = d.textlength(spec["nametag"], font=fnam)
    d.rounded_rectangle([24, 640, 24 + nw + 36, 696], radius=14, fill=(13, 18, 32, 240), outline=(245, 205, 100, 255), width=4)
    d.text((42, 648), spec["nametag"], font=fnam, fill=(245, 205, 100, 255))
    thumb.convert("RGB").save(os.path.join(HERE, "thumbnail.png"))


def main():
    font = load_font()
    cap_font = load_font(FONT_SIZE)
    vig = vignette()
    total = FPS * SECONDS
    per = total // 5
    frames = []
    for i in range(total):
        idx = min(i // per, 4)
        t01 = (i % per) / per
        bg, caption = SCENES[idx](t01)
        bg = Image.alpha_composite(bg, vig)
        frame = bg
        if caption:
            cap = caption_layer(caption, cap_font)
            pop = min(1.0, t01 / 0.18)
            if pop < 1.0:
                cap.putalpha(cap.getchannel("A").point(lambda a: int(a * pop)))
            frame = Image.alpha_composite(frame, cap)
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
         "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in frames:
        proc.stdin.write(f.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg encode failed")

    render_thumbnail()
    print("wrote", mp4, "and thumbnail.png")


if __name__ == "__main__":
    main()
