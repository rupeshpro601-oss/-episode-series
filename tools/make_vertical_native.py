#!/usr/bin/env python3
"""Compose a 16:9 ReachMora render into a native full-bleed 1080x1920 vertical.

YouTube-Shorts / Instagram-Reels style, like a native vertical story video: the
scene fills the whole frame (center 9:16 window of the render, storyboard is
composed for that column), bold white outlined captions sit in the lower-center
safe zone, and a blurred CTA end card points at the linked-video slot.

Usage: python3 make_vertical_native.py <project_dir> <src_16x9.mp4> <out_vertical.mp4> <thumb.png> [badge]
       (project_dir holds timing.json; CTA card is appended after the voice ends)
"""
import json, os, random, re, subprocess, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

PROJ, SRC, OUT, CARD = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
BADGE = sys.argv[5] if len(sys.argv) > 5 else None

W, H, FPS = 1080, 1920, 30
CROP_W = 608          # center 9:16 window of the 1920x1080 design space
CAP_Y = 1395          # caption block top; bottom ~260px stays clear of Shorts/Reels UI
INK = (24, 22, 27)
CREAM = (238, 230, 214)
LIME = (143, 210, 63)
RED = (200, 36, 44)
NAVY = (16, 19, 27)
CTA_DUR = 5.5

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FDIR = os.path.join(REPO, "skill", "reachmora-2d-longform", "fonts")
MARKER = lambda s: ImageFont.truetype(os.path.join(FDIR, "PermanentMarker-Regular.ttf"), s)
KALAM = lambda s: ImageFont.truetype(os.path.join(FDIR, "Kalam-Bold.ttf"), s)

FF = os.path.expanduser("~/.local/bin/ffmpeg")


def probe(src):
    r = subprocess.run([FF, "-i", src], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def caption_groups(timing, max_words=4, max_gap=0.65):
    groups, cur = [], []

    def flush():
        groups.append({"t0": cur[0][1] - 0.08, "t1": cur[-1][1] + 0.5, "text": " ".join(w[0] for w in cur)})
        cur.clear()

    for sent in timing["sentences"]:
        words = sent["words"]
        i = 0
        while i < len(words):
            wd = words[i]
            if len(wd["w"].strip(".,")) == 1:
                letters, t0 = [], wd["t"]
                while i < len(words) and len(words[i]["w"].strip(".,")) == 1:
                    letters.append(words[i]["w"].strip(".,"))
                    t = words[i]["t"]
                    i += 1
                wd = {"w": "".join(letters), "t": t0}
                if cur and (t0 - cur[-1][1] > max_gap or len(cur) >= max_words):
                    flush()
                cur.append((wd["w"], wd["t"]))
                if len(cur) >= max_words + 1:
                    flush()
                continue
            if cur and (wd["t"] - cur[-1][1] > max_gap or len(cur) >= max_words):
                flush()
            cur.append((wd["w"].strip(".,"), wd["t"]))
            i += 1
        flush()
    return groups


def draw_caption(dr, text):
    f = KALAM(62)
    words = text.split()
    lines, line = [], ""
    for wd in words:
        trial = (line + " " + wd).strip()
        if dr.textlength(trial, f) > W - 160 and line:
            lines.append(line); line = wd
        else:
            line = trial
    lines.append(line)
    yy = CAP_Y - (len(lines) - 1) * 78
    for ln in lines:
        x = (W - dr.textlength(ln, f)) / 2
        dr.text((x, yy), ln, font=f, fill=CREAM + (255,), stroke_width=9, stroke_fill=INK + (255,))
        yy += 78


def hand_arrow(dr, cx, top, bot, col, w=18):
    j = lambda: random.uniform(-2.2, 2.2)
    for off in (-22, 0, 22):
        dr.line([(cx + off + j(), top), (cx + off + j(), bot - 85)], fill=col + (255,), width=w)
    dr.polygon([(cx - 66, bot - 105), (cx + 66, bot - 105), (cx, bot - 15)], fill=col + (255,))


def cta_frame(last_frame, thumb_path, badge):
    bg = last_frame.resize((1080, 1920))
    canvas = Image.new("RGBA", (W, H), NAVY + (255,))
    canvas.paste(bg.filter(ImageFilter.GaussianBlur(22)).convert("RGBA"), (0, 0))
    canvas = canvas.point(lambda v: int(v * 0.45)).convert("RGBA")
    dr = ImageDraw.Draw(canvas)

    t1 = "CHECK OUT MY CHANNEL"
    f1 = MARKER(76)
    x1 = (W - dr.textlength(t1, f1)) / 2
    dr.text((x1 + 4, 96), t1, font=f1, fill=(0, 0, 0, 220))
    dr.text((x1, 92), t1, font=f1, fill=LIME + (255,))

    thumb = Image.open(thumb_path).convert("RGBA")
    tw = 880
    thh = int(round(tw * thumb.height / thumb.width))
    thm = thumb.resize((tw, thh))
    mask = Image.new("L", (tw, thh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw, thh], 24, fill=255)
    x, y = (W - tw) // 2, 320
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x + 12, y + 20, x + tw + 12, y + thh + 20], 24, fill=(0, 0, 0, 200))
    canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(12)))
    canvas.paste(thm, (x, y), mask)
    dr = ImageDraw.Draw(canvas)
    dr.rounded_rectangle([x - 8, y - 8, x + tw + 8, y + thh + 8], 30, outline=CREAM + (255,), width=7)
    if badge:
        f = KALAM(40)
        bw, bh = int(dr.textlength(badge, f)) + 44, 66
        bx, by = x + tw - bw - 18, y + thh - bh - 18
        dr.rounded_rectangle([bx, by, bx + bw, by + bh], 12, fill=RED + (255,))
        dr.text((bx + 22, by + 5), badge, font=f, fill=CREAM + (255,))

    random.seed(3)
    hand_arrow(dr, W // 2, y + thh + 60, y + thh + 330, CREAM)
    t2 = "the full documentary"
    f2 = KALAM(42)
    dr.text(((W - dr.textlength(t2, f2)) / 2, y + thh + 360), t2, font=f2, fill=(200, 195, 185, 255))
    return canvas


def main():
    timing = json.load(open(os.path.join(PROJ, "timing.json")))
    caps = caption_groups(timing)
    dur = probe(SRC)
    total = dur + CTA_DUR
    n = int(total * FPS)
    print(f"src {dur:.2f}s + CTA {CTA_DUR}s -> {n} frames")

    proc = subprocess.Popen([FF, "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)
    out = open(f"{PROJ}/frames_rgb.raw", "wb")
    last_frame = Image.new("RGB", (1920, 1080), NAVY)
    cta_cache = None
    for i in range(n):
        t = i / FPS
        raw = proc.stdout.read(1920 * 1080 * 3)
        if len(raw) == 1920 * 1080 * 3:
            last_frame = Image.frombytes("RGB", (1920, 1080), raw)
        if t >= dur:
            if cta_cache is None:
                cta_cache = cta_frame(last_frame, CARD, BADGE)
            frame = cta_cache
        else:
            cx = (1920 - CROP_W) // 2
            fr = last_frame.crop((cx, 0, cx + CROP_W, 1080)).resize((W, H), Image.LANCZOS)
            frame = fr.convert("RGBA")
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            cap = next((c for c in caps if c["t0"] <= t < c["t1"]), None)
            if cap:
                draw_caption(d, cap["text"])
            frame = Image.alpha_composite(frame, ov)
        out.write(frame.convert("RGB").tobytes())
    out.close()
    proc.wait()
    enc = subprocess.run(
        [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", f"{PROJ}/frames_rgb.raw", "-i", os.path.join(PROJ, "work", "mix.wav"),
         "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-af", "apad", "-t", f"{total:.3f}", OUT])
    os.remove(f"{PROJ}/frames_rgb.raw")
    print("wrote", OUT, enc.returncode)


main()
