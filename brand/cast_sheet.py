#!/usr/bin/env python3
"""Render the cast sheet: one character per person, with name plates.

Run:  ./.venv/bin/python brand/cast_sheet.py
Out:  brand/cast_sheet.png  (2400x1620)
"""
import os

from PIL import Image, ImageDraw, ImageFilter

from characters import CHARACTERS, render

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "brand", "fonts")
OUT = os.path.join(ROOT, "brand", "cast_sheet.png")

W, H = 2400, 1680
PAPER = (243, 233, 209)
INK = (42, 38, 32)
DIM = (120, 110, 96)
RED = (168, 58, 48)
GREEN = (47, 107, 70)

CAST = [
    ("jensen", "JENSEN HUANG", "NVIDIA · the man with the key"),
    ("alice", "ALICE HUANG", "the customer in Singapore"),
    ("leeson", "NICK LEESON", "the trader"),
    ("chairman", "THE CHAIRMAN", "Barings, 233 years old"),
    ("auditor", "THE EXAMINER", "Singapore, 1995"),
    ("trader", "THE FLOOR", "everyone else"),
]


def font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # paper speckle
    import random
    rnd = random.Random(5)
    for _ in range(9000):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = rnd.uniform(0.6, 2.2)
        d.ellipse([x, y, x + r, y + r], fill=(226, 216, 192))

    # header
    big = font("PermanentMarker-Regular.ttf", 96)
    d.text((110, 80), "STICKORA", font=big, fill=INK)
    d.text((110 + d.textlength("STICKORA", font=big) + 34, 108), "CAST", font=big, fill=RED)
    sub = font("PatrickHand-Regular.ttf", 44)
    d.text((116, 200), "one character per person  ·  flat cut-out  ·  soft ink  ·  warm light",
           font=sub, fill=DIM)
    d.line([(110, 262), (W - 110, 262)], fill=INK, width=4)

    # characters
    n = len(CAST)
    slot = (W - 220) / n
    base_y = 1290
    for i, (key, name, role) in enumerate(CAST):
        fig = render(CHARACTERS[key], height=860, pose="talk" if i in (0, 3) else "stand",
                     expr="talk" if i in (0, 1) else "neutral")
        cx = 110 + slot * (i + 0.5)
        img.paste(fig, (int(cx - fig.width / 2), int(base_y - fig.height)), fig)
        nf = font("PermanentMarker-Regular.ttf", 34 if len(name) < 14 else 28)
        nm = d.textlength(name, font=nf)
        d.text((cx - nm / 2, base_y + 26), name, font=nf, fill=INK)
        rf = font("PatrickHand-Regular.ttf", 30)
        rw = d.textlength(role, font=rf)
        d.text((cx - rw / 2, base_y + 74), role, font=rf, fill=DIM)

    # expression strip
    y = 1480
    d.line([(110, y - 24), (W - 110, y - 24)], fill=(214, 202, 178), width=3)
    lab = font("PatrickHand-Regular.ttf", 34)
    d.text((110, y + 30), "expressions:", font=lab, fill=DIM)
    x = 330
    for expr in ("neutral", "talk", "smile", "worry", "angry"):
        head = render(CHARACTERS["jensen"], height=560, pose="stand", expr=expr)
        head = head.crop((0, 0, head.width, int(head.height * 0.30)))
        img.paste(head, (x, y - 10), head)
        t = expr.upper()
        tw = d.textlength(t, font=lab)
        d.text((x + head.width / 2 - tw / 2, y + head.height + 6), t, font=lab, fill=INK)
        x += head.width + 46

    img.save(OUT)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
