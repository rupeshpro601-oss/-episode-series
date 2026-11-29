#!/usr/bin/env python3
"""STICKORA trailer: "Instagram Knows More About You Than You Think".

1080x1920, 24 fps, five hard cuts, paper stage from teaser_5s, characters from
brand/characters.py, male documentary VO (edge-tts), pulse bed + paper SFX,
muxed with loudnorm. Also renders a 1280x720 thumbnail.

Run:  ./.venv/bin/python documentaries/instagram-knows/trailer.py
Out:  documentaries/instagram-knows/trailer.mp4
      documentaries/instagram-knows/thumbnail.png
"""
import math
import os
import struct
import subprocess
import sys
import wave

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "documentaries", "nick-leeson", "shorts"))
sys.path.insert(0, os.path.join(ROOT, "brand"))

import teaser_5s as art            # noqa: E402  paper stage, type, palette
import teaser_5s_motion as mo      # noqa: E402  kick / whoosh / thud / riser
import characters as cast          # noqa: E402  the cast

W, H, FPS = art.W, art.H, 24
INK, RED, GREEN, PAPER = art.INK, art.RED, art.GREEN, art.PAPER
BAR_TOP, BAR_BOTTOM = art.BAR_TOP, art.BAR_BOTTOM
VOICE = "en-GB-RyanNeural"
VO_DIR = os.path.join(HERE, "vo")
OUT = os.path.join(HERE, "trailer.mp4")
THUMB = os.path.join(HERE, "thumbnail.png")
WORK = os.path.join(ROOT, ".preview")
STILLS = os.path.join(WORK, "ig_stills")

# ---------------------------------------------------------------- the cast
SPECS = {
    # the viewer: grey tee, young, five o'clock shadow
    "you": dict(
        skin=(218, 168, 130), skin_line=(140, 94, 64), hair=(34, 29, 26),
        hair_line=(18, 14, 12), brow=(44, 34, 28), iris=(52, 38, 28),
        style="short", glasses=None, age=0.20, male=True, beard=0.5,
        outer="shirt", cloth=(198, 198, 192), shirt=(248, 246, 240), tie=None,
        trousers=(58, 60, 68), shoes=(34, 32, 32),
    ),
    # the company: dark suit, rimless glasses, no face given away
    "system": dict(
        skin=(230, 190, 158), skin_line=(148, 100, 72), hair=(42, 38, 36),
        hair_line=(20, 18, 16), brow=(52, 44, 40), iris=(46, 40, 36),
        style="swept", glasses="rect", age=0.62, male=True,
        outer="blazer", cloth=(36, 38, 44), shirt=(242, 240, 232), tie=(44, 88, 66),
        trousers=(48, 50, 56), shoes=(28, 28, 30), pocket=(238, 236, 226),
    ),
}

_lines = [
    "You think the feed is yours.",
    "It isn't. It's a list, and you wrote it, one pause at a time.",
    "Almost all of Meta's money, ninety-eight percent, comes from ads.",
    "So there is a file. It's in your settings. Almost nobody opens it.",
    "Download it. Read what it says about you. Then ask who told it that.",
]

# ---------------------------------------------------------------- helpers
def ease(p):
    p = max(0.0, min(1.0, p))
    return 1.0 - (1.0 - p) ** 3


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


_cache = {}


def figure(name, height=880, pose="stand", expr="neutral", prop=None):
    key = (name, height, pose, expr, prop)
    if key not in _cache:
        _cache[key] = cast.render(SPECS[name], height=height, pose=pose,
                                  expr=expr, prop=prop).convert("RGBA")
    return _cache[key]


def paste_char(img, name, cx=W // 2, bottom=1560, dy=0.0, dx=0.0,
               height=880, pose="stand", expr="neutral", prop=None, scale=1.0):
    im = figure(name, height, pose, expr, prop)
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))),
                       Image.BICUBIC)
    img.alpha_composite(im, (int(cx - im.width / 2 + dx), int(bottom - im.height + dy)))


def wrap(dr, text, fnt, maxw):
    out, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if dr.textlength(trial, font=fnt) <= maxw or not line:
            line = trial
        else:
            out.append(line)
            line = word
    if line:
        out.append(line)
    return out


def headline(img, lines, size, cy, fill=INK, tilt=1.2, lead=1.04):
    f = art.marker(size)
    lh = int(size * lead)
    lyr = Image.new("RGBA", (W, lh * len(lines) + size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, i * lh), ln, font=f, fill=fill)
    centre = (W // 2, lyr.height // 2)
    lyr = lyr.rotate(tilt, resample=Image.BICUBIC, center=centre)
    img.alpha_composite(lyr, (0, int(cy - lyr.height / 2)))


def kicker(img, text, cy=286, fill=GREEN):
    f = art.hand(38)
    d = ImageDraw.Draw(img)
    t = "  ".join(text.upper())
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, cy), t, font=f, fill=fill)


def caption(img, text, cy=1650, fill=INK, size=52, p=1.0, maxw=880):
    if p <= 0:
        return
    f = art.hand(size)
    lyr = Image.new("RGBA", (W, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    lines = wrap(d, text, f, maxw)
    y = 0
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y), ln, font=f, fill=fill)
        y += int(size * 1.16)
    img.alpha_composite(lyr, (0, int(cy)))


def tag(img, text, cx, cy, tilt=0.0, size=34, fill=(246, 240, 225), ink=INK):
    f = art.hand(size)
    d = ImageDraw.Draw(img)
    w = d.textlength(text, font=f)
    pad = 18
    lyr = Image.new("RGBA", (int(w + pad * 2), int(size * 1.7)), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lyr)
    dl.rounded_rectangle([0, 0, lyr.width - 1, lyr.height - 1], radius=10,
                         fill=fill, outline=ink, width=3)
    dl.text((pad, size * 0.22), text, font=f, fill=ink)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(lyr, (int(cx - lyr.width / 2), int(cy - lyr.height / 2)))
    if tilt:
        layer = layer.rotate(tilt, resample=Image.BICUBIC, center=(cx, cy))
    img.alpha_composite(layer)


def glow(img, cx, cy, rx, ry, col=(240, 206, 120), strength=90):
    lyr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    for k in range(5, 0, -1):
        a = int(strength * (k / 5) ** 2 * 0.55)
        d.ellipse([cx - rx * k / 4, cy - ry * k / 4, cx + rx * k / 4, cy + ry * k / 4],
                  fill=col + (a,))
    img.alpha_composite(lyr)


def phone(img, cx, cy, w=300, ratio=2.04, rows=5, head=None, p=1.0, light=True):
    h = int(w * ratio)
    x0, y0, x1, y1 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 - 12, y0 - 12, x1 + 12, y1 + 12], radius=46,
                        fill=(32, 34, 38), outline=(18, 18, 20), width=4)
    d.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=(22, 23, 27))
    if light:
        d.rounded_rectangle([x0 + 40, y0 + 16, x1 - 40, y0 + 26], radius=6,
                            fill=(58, 60, 66))
    yy = y0 + 66
    if head:
        f = art.hand(34)
        d.text((x0 + 34, yy), head, font=f, fill=(226, 222, 210))
        yy += 70
        d.line([(x0 + 30, yy - 12), (x1 - 30, yy - 12)], fill=(74, 76, 82), width=3)
    n = int(rows * ease(p))
    for i in range(n):
        if yy + 60 > y1 - 40:
            break
        d.rounded_rectangle([x0 + 30, yy, x1 - 30, yy + 56], radius=8,
                            fill=(44, 46, 52))
        d.rounded_rectangle([x0 + 44, yy + 14, x0 + 44 + int((w - 120) * 0.62), yy + 26],
                            radius=6, fill=(196, 190, 176))
        d.rounded_rectangle([x0 + 44, yy + 34, x0 + 44 + int((w - 120) * 0.34), yy + 44],
                            radius=5, fill=(116, 112, 104))
        yy += 74


# ---------------------------------------------------------------- scenes
def s1(img, p):
    kicker(img, "stickora")
    headline(img, ["THE FEED", "IS NOT YOURS"], 104, 470, INK, tilt=-1.4)
    paste_char(img, "you", cx=384, bottom=1560, height=880, pose="stand",
               expr="neutral", dy=(1 - ease(p / 0.18)) * 90)
    glow(img, 812, 1240, 300, 420, strength=70)
    phone(img, 812, 1240, w=250, rows=4, p=min(1.0, p * 1.4))
    if p > 0.14:
        tag(img, "11:48 PM", 812, 930, tilt=-4, size=30)
    caption(img, "You think the feed is yours.", 1658, p=min(1, max(0, (p - 0.05) * 6)))


def s2(img, p):
    kicker(img, "signals")
    headline(img, ["EVERY", "PAUSE"], 126, 466, INK, tilt=1.6)
    paste_char(img, "you", cx=330, bottom=1580, height=900, pose="point",
               expr="talk", dx=(1 - ease(p / 0.2)) * -70)
    notes = [("PAUSE  1.4s", 826, 858, -4), ("REPLAY", 812, 984, 3),
             ("SAVED", 832, 1110, -3), ("2:47 AM", 818, 1236, 4),
             ("SHARED", 834, 1362, -2)]
    for i, (t, x, y, r) in enumerate(notes):
        if p > 0.08 + i * 0.09:
            tag(img, t, x, y, tilt=r, size=32)
    caption(img, "It writes down every pause.", 1658, p=min(1, max(0, (p - 0.08) * 6)))


def s3(img, p):
    kicker(img, "the money")
    headline(img, ["98%"], 250, 560, RED, tilt=1.0)
    f = art.hand(46)
    d = ImageDraw.Draw(img)
    sub = "OF META'S REVENUE IS ADS"
    w = d.textlength(sub, font=f)
    d.text(((W - w) / 2, 700), sub, font=f, fill=INK)
    paste_char(img, "system", cx=752, bottom=1580, height=800, pose="stand",
               expr="neutral", dy=(1 - ease(p / 0.2)) * 80)
    # a receipt-like card of ad money
    if p > 0.22:
        a = ease((p - 0.22) / 0.3)
        ly = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(ly)
        dl.rounded_rectangle([120, 980, 470, 1400], radius=6,
                             fill=(250, 245, 228, int(255 * a)),
                             outline=(150, 140, 120, int(255 * a)), width=4)
        small = art.hand(30)
        rows = ["ADVERTISING", "160 BILLION", "EVERYTHING ELSE", "4 BILLION"]
        for i, r in enumerate(rows):
            dl.text((150, 1020 + i * 92), r, font=small,
                    fill=(58, 52, 44) if i % 2 == 0 else (120, 110, 96))
        img.alpha_composite(ly)
    caption(img, "Ads are the product. You are the file.", 1658,
            p=min(1, max(0, (p - 0.1) * 6)))


def s4(img, p):
    kicker(img, "your settings")
    headline(img, ["YOUR FILE"], 118, 452, INK, tilt=-1.2)
    glow(img, 540, 1140, 380, 560, strength=55)
    phone(img, 540, 1130, w=392, rows=7, p=p, head="ADS  /  INTERESTS")
    f = art.hand(28)
    d = ImageDraw.Draw(img)
    hint = "ACCOUNT CENTRE  >  YOUR INFORMATION"
    w = d.textlength(hint, font=f)
    d.text(((W - w) / 2, 1602), hint, font=f, fill=(96, 88, 76))
    caption(img, "Almost nobody opens it.", 1664, p=min(1, max(0, (p - 0.25) * 5)))


def s5(img, p):
    kicker(img, "full film")
    headline(img, ["INSTAGRAM", "KNOWS MORE", "ABOUT YOU"], 108, 700, INK,
             tilt=-1.0, lead=1.02)
    if p > 0.12:
        headline(img, ["THAN YOU THINK"], 112, 1080, RED, tilt=1.4)
    d = ImageDraw.Draw(img)
    if p > 0.34:
        a = ease((p - 0.34) / 0.25)
        d.line([(150, 1176), (150 + int(780 * a), 1176)], fill=RED, width=10)
    if p > 0.5:
        f = art.hand(52)
        t = "Part one  ·  Stickora"
        w = d.textlength(t, font=f)
        d.text(((W - w) / 2, 1250), t, font=f, fill=(74, 68, 58))
    paste_char(img, "you", cx=884, bottom=1808, height=440, pose="point",
               expr="smirk", prop="paper", dy=(1 - ease(p / 0.25)) * 70)


SCENES = [s1, s2, s3, s4, s5]
SFX = {"kick": 0.5, "whoosh": 0.72, "click": 0.8}


# ---------------------------------------------------------------- audio
def ensure_voice(ff):
    os.makedirs(VO_DIR, exist_ok=True)
    out = []
    for i, line in enumerate(_lines, 1):
        wav, mp3 = os.path.join(VO_DIR, f"l{i}.wav"), os.path.join(VO_DIR, f"l{i}.mp3")
        if not os.path.exists(mp3):
            import asyncio
            import edge_tts

            async def gen(text=line, path=mp3):
                await edge_tts.Communicate(text, VOICE, rate="+6%").save(path)

            asyncio.run(gen())
        if not os.path.exists(wav):
            filt = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                    "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                    "areverse,loudnorm=I=-16:TP=-1.5:LRA=7")
            r = subprocess.run([ff, "-y", "-i", mp3, "-af", filt, "-ar", "48000",
                                "-ac", "1", wav], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stderr[-1500:])
        w = wave.open(wav)
        out.append((wav, w.getnframes() / w.getframerate()))
        w.close()
    return out


def build_audio(dur, starts, voice, path, ff):
    SR = 48000
    N = int(round(dur * SR)) + SR // 2
    bed = [[0.0] * N, [0.0] * N]
    vox = [0.0] * N

    def mix(t0, samples, pan=0.0, gain=1.0):
        i0 = int(t0 * SR)
        lg, rg = (1 - max(0.0, pan)) * gain, (1 + min(0.0, pan)) * gain
        for k, v in enumerate(samples):
            j = i0 + k
            if 0 <= j < N:
                bed[0][j] += v * lg
                bed[1][j] += v * rg

    t, k = 0.0, 0
    while t < dur - 0.06:
        mix(t, mo.kick(), pan=0.0 if k % 2 == 0 else 0.16, gain=0.5)
        t += 0.5
        k += 1
    for s in starts[1:]:
        mix(max(0.0, s - 0.34), mo.whoosh(), pan=-0.3, gain=SFX["whoosh"])
    mix(starts[2], mo.thud(), pan=0.05, gain=0.9)
    mix(starts[2] + 0.04, mo.crash(), pan=-0.2, gain=0.42)
    mix(max(0.0, starts[4] - 0.4), mo.riser(), pan=0.25, gain=0.75)
    mix(starts[4] + 0.1, mo.thud(), pan=-0.05, gain=0.85)

    for i in range(N):
        tt = i / SR
        v = (math.sin(2 * math.pi * 55 * tt)
             + 0.5 * math.sin(2 * math.pi * 82.5 * tt + 0.6)
             + 0.26 * math.sin(2 * math.pi * 110 * tt + 1.2))
        bed[0][i] += v * 0.034
        bed[1][i] += v * 0.034

    for idx, wav in enumerate(voice):
        w = wave.open(wav)
        raw = w.readframes(w.getnframes())
        w.close()
        start = int((starts[idx] + 0.16) * SR)
        samples = struct.unpack("<%dh" % (len(raw) // 2), raw)
        for k2, s in enumerate(samples):
            j = start + k2
            if 0 <= j < N:
                vox[j] += s / 32768.0

    peak = max(1e-6, max(abs(v) for v in vox))
    duck, run = [0.0] * N, 0.0
    for i in range(N):
        run = max(abs(vox[i]) / peak, run * 0.9992)
        duck[i] = run

    bed_peak = max(1e-6, max(max(abs(v) for v in bed[0]), max(abs(v) for v in bed[1])))
    bed_gain = 0.34 / bed_peak
    fade = int(SR * 0.14)
    out = bytearray()
    for i in range(N):
        env = 1.0 if i < N - fade else max(0.0, (N - i) / fade)
        g = bed_gain * (1.0 - 0.55 * duck[i])
        l = math.tanh((bed[0][i] * g + vox[i] * 0.74) * 1.05) * env
        r = math.tanh((bed[1][i] * g + vox[i] * 0.74) * 1.05) * env
        out += struct.pack("<hh", int(l * 32767), int(r * 32767))
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(out))
    return path


# ---------------------------------------------------------------- frame
def compose(i, local, p):
    img = art.STAGE.copy().convert("RGBA")
    SCENES[i](img, p)

    sc = 1.0 + 0.048 * ease(p)
    zw, zh = int(W * sc), int(H * sc)
    big = img.convert("RGB").resize((zw, zh), Image.BICUBIC)
    ox = int((zw - W) / 2 + 10 * (i % 2 * 2 - 1) * ease(p))
    oy = int((zh - H) / 2)
    img = big.crop((ox, oy, ox + W, oy + H)).convert("RGBA")

    gx, gy = (local * 37) % 200, (local * 59) % 140
    grain = art.GRAIN.crop((gx, gy, gx + 330, gy + 280)).resize((W, H), Image.BILINEAR)
    img = Image.blend(img.convert("RGB"), grain, 0.032).convert("RGBA")

    dx = int(round(1.4 * math.sin(local * 0.7) + 0.6 * math.sin(local * 1.9 + 1.1)))
    dy = int(round(1.2 * math.sin(local * 1.1 + 0.4)))
    if dx or dy:
        img = img.transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy),
                            resample=Image.BILINEAR, fillcolor=PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, BAR_TOP], fill=GREEN)
    d.rectangle([0, H - BAR_BOTTOM, W, H], fill=GREEN)
    return img.convert("RGB")


# ---------------------------------------------------------------- thumbnail
def thumbnail():
    src = art.STAGE.crop((0, 560, W, 560 + 608)).resize((1280, 720), Image.LANCZOS)
    img = src.convert("RGBA")
    glow(img, 1010, 330, 300, 380, strength=55)

    ch = figure("you", 760, "point", "smirk", "paper")
    img.alpha_composite(ch, (int(1010 - ch.width / 2), 790 - ch.height))

    d = ImageDraw.Draw(img)
    f = art.marker(88)
    for i, ln in enumerate(["IT KNOWS", "MORE", "ABOUT YOU."]):
        col = RED if i == 2 else INK
        d.text((58, 250 + i * 100), ln, font=f, fill=col)
    d.line([(62, 566), (612, 558)], fill=RED, width=8)
    hf = art.hand(40)
    d.text((60, 594), "the file in your settings", font=hf, fill=(72, 66, 56))
    kf = art.hand(30)
    d.text((60, 40), "S T I C K O R A", font=kf, fill=GREEN)
    d.rectangle([0, 0, 1280, 10], fill=GREEN)
    d.rectangle([0, 710, 1280, 720], fill=GREEN)
    img.convert("RGB").save(THUMB)
    return THUMB


# ---------------------------------------------------------------- main
def main():
    ff = ffmpeg()
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(STILLS, exist_ok=True)
    for f in os.listdir(STILLS):
        os.remove(os.path.join(STILLS, f))

    voice = ensure_voice(ff)
    frames, starts, acc = [], [], 0.0
    for _wav, dur in voice:
        fr = max(int(2.6 * FPS), int(round((dur + 0.62) * FPS)))
        frames.append(fr)
        starts.append(acc)
        acc += fr / FPS
    total, dur = sum(frames), sum(frames) / FPS
    print("scenes", frames, "total", total, f"{dur:.2f}s")

    silent = os.path.join(WORK, "ig_trailer_silent.mp4")
    if os.path.exists(silent) and not os.environ.get("RERENDER"):
        print("reusing", silent)
        frames = []  # skip the picture pass; only audio + mux below
    cmd = [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", silent]
    if not frames:
        p = None
    else:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                             stderr=subprocess.PIPE)
    marks = {int(starts[i] * FPS) + int(frames[i] * 0.6) for i in range(len(frames))}
    n = 0
    for i, fr in enumerate(frames):
        for local in range(fr):
            img = compose(i, local, local / fr)
            p.stdin.write(img.tobytes())
            if n in marks:
                img.save(os.path.join(STILLS, f"s{i + 1}_{n:04d}.png"))
            n += 1
    if p is not None:
        p.stdin.close()
        err = p.stderr.read().decode("utf-8", "replace")
        if p.wait() != 0:
            raise SystemExit(err[-2000:])

    wav = os.path.join(WORK, "ig_trailer_mix.wav")
    build_audio(dur, starts, [v[0] for v in voice], wav, ff)
    r = subprocess.run([ff, "-y", "-i", silent, "-i", wav, "-c:v", "copy", "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    print("wrote", OUT, f"({total} frames, {dur:.2f}s)")
    print("wrote", thumbnail())


if __name__ == "__main__":
    main()
