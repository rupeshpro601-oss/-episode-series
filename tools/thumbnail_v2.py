"""PaperBillions-style YouTube thumbnails 1280x720, deterministic layout.
Usage: python3 thumbnail_v2.py <hero.png> <out.png> <spec.json>
"""
import json, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

FDIR = "/tmp/skill-extract/mora/reachmora-2d-longform/fonts"
F1 = f"{FDIR}/PermanentMarker-Regular.ttf"
F2 = f"{FDIR}/Kalam-Bold.ttf"
INK = (24, 22, 27)
CREAM = (247, 242, 230)
LIME = (176, 224, 84)
RED = (196, 46, 40)
GOLD = (216, 178, 66)
NAVY = (18, 22, 44)
W, H = 1280, 720

hero_path, out_path, spec_path = sys.argv[1], sys.argv[2], sys.argv[3]
spec = json.load(open(spec_path))

def tup(v): return tuple(v) if isinstance(v, list) else v

def fit(s, size, font, avail, floor=16):
    f = ImageFont.truetype(font, size)
    while f.getbbox(s)[2] > avail and size > floor:
        size -= 2
        f = ImageFont.truetype(font, size)
    return f, size

hero = Image.open(hero_path).convert("RGB")
hero = ImageEnhance.Color(hero).enhance(1.18)
hero = ImageEnhance.Contrast(hero).enhance(1.08)
hw = int(H * 1.15 / hero.height * hero.width)
hero = hero.resize((hw, int(H * 1.15)), Image.LANCZOS)
cx = spec.get("hero_cx_frac", 0.5)
hero_w = spec.get("hero_w", 620)
hero_x = spec.get("hero_x", -30)
x0 = int(hero.width * cx - hero_w // 2)
hero = hero.crop((x0, int(hero.height * 0.06), x0 + hero_w, int(hero.height * 0.06) + H))

img = Image.new("RGB", (W, H), tup(spec.get("bg", NAVY)))
img.paste(hero, (hero_x, 0))
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rectangle([hero_x + hero_w - 10, 40, hero_x + hero_w + 46, H], fill=(0, 0, 0, 150))
shadow = shadow.filter(ImageFilter.GaussianBlur(16))
img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")

panel_x = spec.get("panel_x", 560)
fade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(fade)
fd.rectangle((panel_x, 0, W, H), fill=NAVY + (248,))
fd.rectangle((panel_x - 46, 0, panel_x, H), fill=NAVY + (190,))
for i in range(46):
    a = int(190 * (46 - i) / 46)
    fd.line([(panel_x - 46 + i, 0), (panel_x - 46 + i, H)], fill=NAVY + (a,))
img = Image.alpha_composite(img.convert("RGBA"), fade).convert("RGB")
d = ImageDraw.Draw(img)

random.seed(spec.get("seed", 5))
for _ in range(160):
    x, y = random.randint(panel_x - 30, W - 1), random.randint(0, H - 1)
    d.point((x, y), fill=CREAM if random.random() < .55 else GOLD)

d.line([(panel_x - 8, 0), (panel_x - 8, H)], fill=INK, width=10)

name = spec.get("nametag")
if name:
    f4, _ = fit(name, 34, F2, 560)
    bb = f4.getbbox(name)
    nw = bb[2] + 44
    d.rounded_rectangle([hero_x + 28, 26, hero_x + 28 + nw, 76], 8, fill=CREAM)
    d.text([hero_x + 50, 30], name, font=f4, fill=INK)

badge = spec.get("badge")
badge_x = w_badge = None
if badge:
    f3, _ = fit(badge, 44, F2, 420)
    bb = f3.getbbox(badge)
    w_badge = bb[2] + 72
    badge_x = W - w_badge - 48
    d.rounded_rectangle([badge_x, H - 108, badge_x + w_badge, H - 44], 12, fill=GOLD)
    d.text((badge_x + 36, H - 104), badge, font=f3, fill=INK)

tx = panel_x + 46
avail = W - 36 - tx
y = spec.get("text_y0", 44)
for scale in (1.0, 0.85, 0.72, 0.62):
    total = 0
    f_sizes = []
    for (s, col, size, ang) in spec["lines"]:
        f, size = fit(s, int(size * scale), F1, avail)
        bb = f.getbbox(s)
        t_h = bb[3] + 44
        if ang:
            import math as _m
            rad = _m.radians(abs(ang))
            t_h = int(t_h * _m.cos(rad) + bb[2] * _m.sin(rad))
        f_sizes.append((f, size, t_h))
        total += t_h + spec.get("line_gap", 14)
    if y + total <= 470:
        break
ring_at = spec.get("ring_at", -1)
for i, ((s, col, size, ang), (f, size, lh2)) in enumerate(zip(spec["lines"], f_sizes)):
    bb = f.getbbox(s)
    lw = bb[2]
    t = Image.new("RGBA", (lw + 30, bb[3] + 44), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.text((14, 16), s, font=f, fill=tup(col), stroke_width=7, stroke_fill=INK)
    if ang:
        t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    d._image.paste(t, (tx, y), t)
    lw2, lh2 = t.size
    if i == ring_at:
        d.arc([tx - 18, y - 8, tx + lw2 - 6, y + lh2 - 14], start=300, end=250, fill=GOLD, width=9)
        d.arc([tx - 10, y - 14, tx + lw2 + 2, y + lh2 - 6], start=290, end=262, fill=GOLD, width=9)
    y += lh2 + spec.get("line_gap", 14)

st = spec.get("stamp")
if st:
    avail_s = (badge_x - 40 - (panel_x + 60)) if badge_x else (W - 60 - (panel_x + 60))
    f, size = fit(st["text"], st.get("size", 90), F1, avail_s - 100, floor=30)
    bb = f.getbbox(st["text"])
    box_w = bb[2] + 84
    box_h = bb[3] + 52
    t = Image.new("RGBA", (box_w + 20, box_h + 20), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.rounded_rectangle([4, 8, box_w + 8, box_h + 4], 10, outline=tup(st.get("border", RED)), width=8)
    td.text((36, 20), st["text"], font=f, fill=tup(st.get("color", RED)), stroke_width=5, stroke_fill=INK)
    t = t.rotate(-4, expand=True, resample=Image.BICUBIC)
    sy = min(spec.get("stamp_y", y + 14), H - t.size[1] - 30)
    sx = panel_x + 60
    d._image.paste(t, (sx, sy), t)
    print("stamp at", sx, sy, "size", t.size, "stack ended", y)

d.rectangle((0, 0, W - 1, H - 1), outline=INK, width=16)
img.save(out_path, quality=95)
print("thumbnail ->", out_path)
