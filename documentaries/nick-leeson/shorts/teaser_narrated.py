#!/usr/bin/env python3
"""Narrated version of the STICKORA Barings teaser: motion + a male voice + score.

Five animated scenes, paced to a real voiceover (en-GB documentary read), with
the paper/ink picture from teaser_5s_motion stretched to each line, the bed
ducked under the voice, SFX landing on the picture's impacts, muxed as AAC.

Voice lines live in vo/line1..5.wav (trimmed, loudness-normalised). If an .mp3
source is present and a .wav is missing, it is rebuilt with edge-tts.

Run:  ./.venv/bin/python documentaries/nick-leeson/shorts/teaser_narrated.py
Out:  documentaries/nick-leeson/shorts/The_Teaser_Narrated_1080x1920.mp4
"""
import math
import os
import struct
import subprocess
import sys
import wave

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import teaser_5s as art      # noqa: E402
import teaser_5s_motion as mo  # noqa: E402

W, H, FPS = art.W, art.H, art.FPS
BAR_TOP, BAR_BOTTOM, GREEN, PAPER = art.BAR_TOP, art.BAR_BOTTOM, art.GREEN, art.PAPER
VO_DIR = os.path.join(HERE, "vo")
VOICE = "en-GB-RyanNeural"
LINES = [
    "In 1992, Barings sent him to Singapore.",
    "He buried the losses in account 88888.",
    "Eight hundred million pounds. Gone.",
    "A 233-year-old bank, sold for a pound.",
    "Watch the full film.",
]
OUT = os.path.join(HERE, "The_Teaser_Narrated_1080x1920.mp4")
WORK = os.path.join(ROOT, ".preview")


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def ensure_voice(ff):
    """Trim/normalise each line to a mono 48k wav; returns list of (path, dur)."""
    out = []
    os.makedirs(VO_DIR, exist_ok=True)
    for i, line in enumerate(LINES, 1):
        wav = os.path.join(VO_DIR, f"line{i}.wav")
        mp3 = os.path.join(VO_DIR, f"line{i}.mp3")
        if not os.path.exists(mp3):
            import asyncio
            import edge_tts

            async def gen(text=line, path=mp3):
                await edge_tts.Communicate(text, VOICE, rate="+10%").save(path)

            asyncio.run(gen())
        if not os.path.exists(wav):
            filt = (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,loudnorm=I=-16:TP=-1.5:LRA=7"
            )
            r = subprocess.run([ff, "-y", "-i", mp3, "-af", filt, "-ar", "48000", "-ac", "1", wav],
                               capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stderr[-1500:])
        w = wave.open(wav)
        out.append((wav, w.getnframes() / w.getframerate()))
        w.close()
    return out


def build_timeline(voice):
    """Scene lengths follow the narration: lead-in + line + a beat to breathe."""
    lead, pad = 0.18, 0.42
    frames, starts = [], []
    for _, dur in voice:
        fr = max(66, int(round((dur + lead + pad) * FPS)))
        frames.append(fr)
        starts.append(sum(frames[:-1]) / FPS)
    return frames, starts


VOICE_LEAD = 0.18


def scene_of(n, frames):
    acc = 0
    for i, fr in enumerate(frames):
        if n < acc + fr:
            return i, n - acc
        acc += fr
    return len(frames) - 1, frames[-1] - 1


class Reel:
    def __init__(self, frames, starts, voice):
        self.frames, self.starts, self.voice = frames, starts, voice
        self.total = sum(frames)
        self.dur = self.total / FPS
        # actions play fast at the top of a scene, then the frame holds
        self.action = [max(0.9, f / FPS * 0.74) for f in frames]

    def vf(self, i, local):
        t = local / FPS
        return min(29.55, (t / self.action[i]) * 30.0)

    def at(self, i, vf):
        """Seconds for a virtual frame inside scene i."""
        return self.starts[i] + (vf / 30.0) * self.action[i]

    def frame(self, n):
        i, local = scene_of(n, self.frames)
        f = self.vf(i, local)
        img = art.STAGE.copy().convert("RGBA")
        mo.SCENES[i](img, f, local / self.frames[i])

        done = min(1.0, local / self.frames[i])
        scale = 1.0 + 0.03 * (0.3 * done + 0.7 * done * done)
        zw, zh = int(W * scale), int(H * scale)
        big = img.convert("RGB").resize((zw, zh), Image.BICUBIC)
        img = big.crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H)).convert("RGBA")

        gx, gy = (n * 41) % 200, (n * 67) % 140
        grain = art.GRAIN.crop((gx, gy, gx + 330, gy + 280)).resize((W, H), Image.BILINEAR)
        img = Image.blend(img.convert("RGB"), grain, 0.03)

        amp = 0.0
        for hit in self.impact_times():
            if self.starts[i] + local / FPS >= hit:
                amp = max(amp, 8.0 * math.exp(-(self.starts[i] + local / FPS - hit) * 9))
        dx = int(round(1.6 * math.sin(n * 0.9) + 0.8 * math.sin(n * 2.3 + 1.1)))
        dy = int(round(1.4 * math.sin(n * 1.3 + 0.4) + 0.7 * math.sin(n * 3.1)))
        if amp > 0.2:
            dx += int(round(amp * math.sin(n * 5.3)))
            dy += int(round(amp * math.cos(n * 4.7)))

        if dx or dy:
            img = img.transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy),
                                resample=Image.BILINEAR, fillcolor=PAPER)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, BAR_TOP], fill=GREEN)
        d.rectangle([0, H - BAR_BOTTOM, W, H], fill=GREEN)
        return img

    def impact_times(self):
        if getattr(self, "_impacts", None) is None:
            out = []
            for i, vfs in enumerate(EVENT_VF):
                out += [self.at(i, v) for v in vfs]
            self._impacts = out
        return self._impacts


# virtual frames at which the picture lands something, per scene
EVENT_VF = [
    [8.6, 11, 15, 19, 23],      # triangle drop, title slams, caption
    [9, 11, 13, 15, 17, 21],    # card land, five digits, caption
    [4, 20, 22],                # card up, chart starts, losses line
    [7, 16],                    # stamp impact, date line
    [1, 5, 11, 18, 23],         # text slams, underline, arrow, footer
]


def build_audio(reel, voice, path, ff):
    SR = 48000
    N = int(round(reel.dur * SR))
    bed = [[0.0] * N, [0.0] * N]
    vox = [0.0] * N

    def mix(t0, samples, pan=0.0, gain=1.0):
        i0 = int(t0 * SR)
        lg = (1 - max(0.0, pan)) * gain
        rg = (1 + min(0.0, pan)) * gain
        for k, v in enumerate(samples):
            j = i0 + k
            if 0 <= j < N:
                bed[0][j] += v * lg
                bed[1][j] += v * rg

    # pulse bed, 120 bpm
    t, k = 0.0, 0
    while t < reel.dur - 0.08:
        mix(t, mo.kick(), pan=0.0 if k % 2 == 0 else 0.14, gain=0.55)
        t += 0.25
        k += 1

    # paper whoosh into every cut
    for s in reel.starts[1:]:
        mix(max(0.0, s - 0.34), mo.whoosh(), pan=-0.35, gain=0.7)

    # ink ticks on the picture's impacts
    for hit in reel.impact_times():
        mix(hit, mo.click(0.26, 2100), pan=0.22, gain=0.9)

    # stamp thud, riser into the end card, final hit
    mix(reel.at(3, 7), mo.thud(), pan=0.05, gain=0.95)
    mix(reel.at(3, 7) + 0.03, mo.crash(), pan=-0.15, gain=0.5)
    mix(max(0.0, reel.starts[4] - 0.42), mo.riser(), pan=0.2, gain=0.8)
    mix(reel.at(4, 5), mo.thud(), pan=-0.1, gain=0.85)

    # warm drone bed
    for i in range(N):
        t = i / SR
        v = (math.sin(2 * math.pi * 55 * t)
             + 0.5 * math.sin(2 * math.pi * 82.5 * t + 0.6)
             + 0.28 * math.sin(2 * math.pi * 110 * t + 1.2))
        bed[0][i] += v * 0.038
        bed[1][i] += v * 0.038

    # voice: mono wavs, centred, kept out of the ducked bed
    for idx, (wav, _dur) in enumerate(voice):
        w = wave.open(wav)
        raw = w.readframes(w.getnframes())
        w.close()
        start = int((reel.starts[idx] + VOICE_LEAD) * SR)
        samples = struct.unpack("<%dh" % (len(raw) // 2), raw)
        for k, s in enumerate(samples):
            j = start + k
            if 0 <= j < N:
                vox[j] += s / 32768.0

    # 90 ms peak-follow envelope -> bed ducks under speech
    peak = max(1e-6, max(abs(v) for v in vox))
    hold = int(SR * 0.09)
    duck = [0.0] * N
    run = 0.0
    for i in range(N):
        run = max(abs(vox[i]) / peak, run * 0.9992)
        duck[i] = run

    # normalise bed and voice separately, then sum: voice ~9 dB above the bed
    bed_peak = max(1e-6, max(max(abs(v) for v in bed[0]), max(abs(v) for v in bed[1])))
    bed_gain = 0.36 / bed_peak
    fade = int(SR * 0.12)
    frames = bytearray()
    for i in range(N):
        envf = 1.0 if i < N - fade else max(0.0, (N - i) / fade)
        g = bed_gain * (1.0 - 0.55 * duck[i])
        l = math.tanh((bed[0][i] * g + vox[i] * 0.72) * 1.05) * envf
        r = math.tanh((bed[1][i] * g + vox[i] * 0.72) * 1.05) * envf
        frames += struct.pack("<hh", int(l * 32767), int(r * 32767))

    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))
    return path


def main():
    ff = ffmpeg()
    os.makedirs(WORK, exist_ok=True)
    voice = ensure_voice(ff)
    frames, starts = build_timeline(voice)
    reel = Reel(frames, starts, voice)
    print("scene frames:", frames, "total", reel.total, f"({reel.dur:.2f}s)")

    silent = os.path.join(WORK, "narrated_silent.mp4")
    stills = os.path.join(WORK, "narrated_stills")
    os.makedirs(stills, exist_ok=True)
    for f in os.listdir(stills):
        os.remove(os.path.join(stills, f))

    cmd = [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", silent]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    marks = {int(reel.starts[i] * FPS) + 4 for i in range(len(frames))}
    marks |= {int(reel.at(3, 7) * FPS), int(reel.at(4, 20) * FPS)}
    for n in range(reel.total):
        img = reel.frame(n)
        p.stdin.write(img.tobytes())
        if n in marks:
            img.save(os.path.join(stills, f"still_{n:04d}.png"))
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "replace")
    if p.wait() != 0:
        raise SystemExit(err[-2000:])

    wav = os.path.join(WORK, "narrated_mix.wav")
    build_audio(reel, voice, wav, ff)
    r = subprocess.run([ff, "-y", "-i", silent, "-i", wav, "-c:v", "copy", "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    print(f"wrote {OUT} ({reel.total} frames, {reel.dur:.2f}s)")
    print("stills:", stills)


if __name__ == "__main__":
    main()
