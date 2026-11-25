"""YouTube thumbnail 1280x720: hero closeup left + navy text panel right."""
import random
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/tmp/skill-extract/mora/reachmora-2d-longform/fonts/PermanentMarker-Regular.ttf"
FONT2 = "/tmp/skill-extract/mora/reachmora-2d-longform/fonts/Kalam-Bold.ttf"
INK = (24, 22, 27)
CREAM = (247, 242, 230)
LIME = (176, 224, 84)
RED = (196, 46, 40)
NAVY = (18, 22, 44)

hero_path, out_path = sys.argv[1], sys.argv[2]
W, H = 1280, 720

img = Image.new("RGB", (W, H), NAVY)
hero = Image.open(hero_path).convert("RGB")
from PIL import ImageEnhance
hero = ImageEnhance.Color(hero).enhance(1.12)
hero = ImageEnhance.Contrast(hero).enhance(1.06)
scale = H * 1.06 / hero.height
hero = hero.resize((int(hero.width * scale), int(H * 1.06)), Image.LANCZOS)
hero = hero.crop((hero.width // 2 - 400, 20, hero.width // 2 + 400, 20 + H)).resize((560, H), Image.LANCZOS)
img.paste(hero, (40, 0))

overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
od.rectangle((710, 0, W, H), fill=NAVY + (238,))
fade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(fade)
for i in range(60):
    fd.line([(650 + i, 0), (650 + i, H)], fill=NAVY + (int(238 * (60 - i) / 60),))
overlay = Image.alpha_composite(overlay, fade)
img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
d = ImageDraw.Draw(img)

random.seed(7)
for _ in range(140):
    x, y = random.randint(660, W - 1), random.randint(0, H - 1)
    d.point((x, y), fill=CREAM if random.random() < .5 else LIME)

d.line([(650, 0), (650, H)], fill=INK, width=10)


def stamp(dd, s, size, fill, ang, pos, font=FONT):
    f = ImageFont.truetype(font, size)
    bb = f.getbbox(s)
    t = Image.new("RGBA", (bb[2] + 26, bb[3] + 34), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.text((13, 14), s, font=f, fill=fill, stroke_width=6, stroke_fill=INK)
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    dd._image.paste(t, pos, t)


stamp(d, "THE CHIP KING", 94, CREAM, -3, (692, 55))
stamp(d, "FELL FOR", 70, CREAM, 2, (700, 205))
stamp(d, "A SPY?", 96, RED, -4, (700, 300))
stamp(d, "NVIDIA'S DARKEST WEEK", 34, LIME, 0, (690, 465), font=FONT2)
stamp(d, "the 11 days of panic", 30, CREAM, 0, (695, 515), font=FONT2)

f3 = ImageFont.truetype(FONT2, 40)
bb = f3.getbbox("TRUE  STORY")
d.text(((660 + 1230) // 2 - (bb[2] - bb[0]) // 2, 604), "TRUE  STORY", font=f3, fill=LIME)
d.rectangle((660, 590, 1230, 660), outline=CREAM, width=6)

d.rectangle((0, 0, W - 1, H - 1), outline=INK, width=14)
img.save(out_path, quality=95)
print("thumbnail ->", out_path)
