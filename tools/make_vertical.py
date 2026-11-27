"""Compose the 16:9 ReachMora short into a 1080x1920 vertical with CTA end card.
Usage: python3 make_vertical.py <src_16x9.mp4> <out_vertical.mp4> <thumb.png> [cta_start_s]
"""
import subprocess, sys, os, re, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

P = "/workspace/short-comeback"
SRC, OUT, CARD = sys.argv[1], sys.argv[2], sys.argv[3]
SEG = float(sys.argv[4]) if len(sys.argv) > 4 else 46.0

W, H = 1080, 1920
INK = (24, 22, 27)
CREAM = (238, 230, 214)
LIME = (143, 210, 63)
RED = (200, 36, 44)
NAVY = (16, 19, 27)

FF = os.path.expanduser("~/.local/bin/ffmpeg")
FDIR = "/tmp/skill-extract/mora/reachmora-2d-longform/fonts"
MARKER = lambda s: ImageFont.truetype(os.path.join(FDIR, "PermanentMarker-Regular.ttf"), s)
KALAM = lambda s: ImageFont.truetype(os.path.join(FDIR, "Kalam-Bold.ttf"), s)


def probe(src):
    r = subprocess.run([FF, "-i", src], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3)) if m else 0.0


def ink_spots(dr, seed=7):
    random.seed(seed)
    for _ in range(140):
        x, y = random.uniform(0, W), random.uniform(0, H)
        r = random.uniform(1, 4)
        dr.ellipse([x-r, y-r, x+r, y+r], fill=(238, 230, 214, random.randint(14, 40)))


def base_canvas():
    canvas = Image.new("RGBA", (W, H), NAVY + (255,))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    ink_spots(dr)
    for yy in range(560, 1560, 150):
        dr.line([(60, yy), (W-60, yy)], fill=(238, 230, 214, 14), width=3)
    return Image.alpha_composite(canvas, ov)


def title_band(canvas):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.rectangle([0, 0, W, 330], fill=(16, 19, 27, 245))
    dr.line([(0, 330), (W, 330)], fill=INK + (255,), width=8)
    t1, t2 = "THE 11 DAYS", "NVIDIA FIRED ITS FOUNDER"
    f1, f2 = MARKER(112), KALAM(52)
    dr.text(((W - dr.textlength(t1, f1))//2, 28), t1, font=f1, fill=LIME + (255,))
    dr.text(((W - dr.textlength(t2, f2))//2, 192), t2, font=f2, fill=CREAM + (255,))
    dr.rectangle([60, 262, 76 + dr.textlength("TRUE TALL TALES", KALAM(34)), 318],
                 outline=(238, 230, 214, 70), width=3)
    dr.text((78, 268), "TRUE TALL TALES", font=KALAM(34), fill=(200, 195, 185, 255))
    return Image.alpha_composite(canvas, ov)


def content(canvas, frame):
    fw = 960
    fh = int(fw * frame.height / frame.width)
    fr = frame.resize((fw, fh)).convert("RGBA")
    x, y = 60, 470
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x+14, y+20, x+fw+14, y+fh+20], fill=(0, 0, 0, 170))
    canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(9)))
    dr = ImageDraw.Draw(canvas)
    dr.rounded_rectangle([x-10, y-10, x+fw+10, y+fh+10], 16, fill=CREAM + (255,))
    canvas.paste(fr, (x, y))
    dr.rounded_rectangle([x-10, y-10, x+fw+10, y+fh+10], 16, outline=INK + (255,), width=8)
    return canvas


def bottom_band(canvas, pulse):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.rectangle([0, 1580, W, H], fill=(16, 19, 27, 245))
    dr.line([(0, 1580), (W, 1580)], fill=INK + (255,), width=8)
    txt = "THE FULL 32-MINUTE STORY"
    f = MARKER(56)
    col = LIME if pulse else CREAM
    dr.text(((W - dr.textlength(txt, f))//2, 1640), txt, font=f, fill=col + (255,))
    sub = "WATCH IT BELOW"
    dr.text(((W - dr.textlength(sub, KALAM(46)))//2, 1760), sub, font=KALAM(46), fill=CREAM + (255,))
    return Image.alpha_composite(canvas, ov)


def hand_arrow(dr, cx, top, bot, col, w=20):
    j = lambda: random.uniform(-2.2, 2.2)
    for off in (-24, 0, 24):
        dr.line([(cx+off+j(), top), (cx+off+j(), bot-95)], fill=col + (255,), width=w)
    dr.polygon([(cx-74, bot-118), (cx+74, bot-118), (cx, bot-18)], fill=col + (255,))


def cta_frame(last_frame, thumb_path):
    # blurred, darkened live-action-like background from the last visual frame
    bg = last_frame.resize((W, int(W*last_frame.height/last_frame.width)))
    canvas = Image.new("RGBA", (W, H), NAVY + (255,))
    canvas.paste(bg.filter(ImageFilter.GaussianBlur(20)).convert("RGBA"),
                 (0, (H - bg.height)//2))
    if bg.height < H:
        top = bg.crop((0, 0, W, 1)).resize((W, (H-bg.height)//2 + 1))
        bot = bg.crop((0, bg.height-1, W, bg.height)).resize((W, (H-bg.height)//2 + 1))
        canvas.paste(top.convert("RGBA"), (0, 0))
        canvas.paste(bot.convert("RGBA"), (0, H - bot.height))
    canvas = canvas.point(lambda v: int(v*0.5)).convert("RGBA")

    t1 = "WANT THE FULL STORY?"
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    f1 = MARKER(80)
    x1 = (W - dr.textlength(t1, f1))//2
    dr.text((x1+5, 89), t1, font=f1, fill=(0, 0, 0, 220))
    dr.text((x1, 84), t1, font=f1, fill=LIME + (255,))
    canvas = Image.alpha_composite(canvas, ov)

    thumb = Image.open(thumb_path).convert("RGBA")
    tw = 900
    thh = int(round(tw * thumb.height / thumb.width))
    thm = thumb.resize((tw, thh))
    mask = Image.new("L", (tw, thh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw, thh], 26, fill=255)
    x, y = (W - tw)//2, 260
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x+14, y+22, x+tw+14, y+thh+22], 26, fill=(0, 0, 0, 200))
    canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(12)))
    canvas.paste(thm, (x, y), mask)
    dr = ImageDraw.Draw(canvas)
    dr.rounded_rectangle([x-8, y-8, x+tw+8, y+thh+8], 32, outline=CREAM + (255,), width=8)
    bd = "31:55"
    bw, bh2 = 156, 70
    bx, by = x + tw - bw - 20, y + thh - bh2 - 20
    dr.rounded_rectangle([bx, by, bx+bw, by+bh2], 12, fill=RED + (255,))
    dr.text((bx + (bw - dr.textlength(bd, KALAM(42)))//2, by + 6), bd, font=KALAM(42), fill=CREAM + (255,))

    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)
    t2, t3 = "CLICK HERE", "TO WATCH THE FULL VIDEO"
    f2, f3 = MARKER(96), KALAM(56)
    x2 = (W - d2.textlength(t2, f2))//2
    d2.text((x2+5, 1235), t2, font=f2, fill=(0, 0, 0, 220))
    d2.text((x2, 1230), t2, font=f2, fill=CREAM + (255,))
    d2.text(((W - d2.textlength(t3, f3))//2, 1370), t3, font=f3, fill=CREAM + (255,))
    canvas = Image.alpha_composite(canvas, ov2)

    ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(ov3)
    random.seed(3)
    hand_arrow(d3, W//2, 1500, 1690, CREAM)
    canvas = Image.alpha_composite(canvas, ov3)
    d4 = ImageDraw.Draw(canvas)
    d4.text((W//2 - 250, 1720), "the linked video lands here", font=KALAM(34), fill=(200, 195, 185, 255))
    return canvas


def main():
    dur = probe(SRC)
    cta_dur = 6.0
    total = dur + cta_dur
    fps = 30
    n = int(total * fps)
    print("src", round(dur, 2), "s ->", n, "frames (CTA at", round(dur, 2), "s)")
    proc = subprocess.Popen(
        [FF, "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = open(f"{P}/frames_rgb.raw", "wb")
    last_frame = Image.new("RGB", (1280, 720), NAVY)
    thumb_cache = None
    for i in range(n):
        t = i / fps
        raw = proc.stdout.read(1280*720*3)
        if len(raw) == 1280*720*3:
            last_frame = Image.frombytes("RGB", (1280, 720), raw)
        cv = base_canvas()
        cv = title_band(cv)
        cv = content(cv, last_frame)
        cv = bottom_band(cv, (t * 2) % 2 < 1.4)
        if t >= dur:
            if thumb_cache is None:
                thumb_cache = cta_frame(last_frame, CARD)
            cv = thumb_cache
        out.write(cv.convert("RGB").tobytes())
    out.close()
    proc.wait()
    enc = subprocess.run(
        [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
         "-i", f"{P}/frames_rgb.raw", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
         "-pix_fmt", "yuv420p", f"{P}/silent_vertical.mp4"])
    print("encoded", enc.returncode)
    os.remove(f"{P}/frames_rgb.raw")


main()
