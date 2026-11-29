#!/usr/bin/env python3
"""Watch a YouTube video from the terminal: metadata, transcript, and a frame sheet.

What "watch" can mean without eyes and ears:
  * metadata  - title, channel, duration, description, chapters (oEmbed + yt-dlp)
  * transcript - uploaded/auto captions when YouTube serves them, otherwise the
                 audio is downloaded and transcribed locally with faster-whisper
  * frames     - evenly spaced stills pulled with ffmpeg, stitched into one sheet
                 (so the look of the video can be described from the sheet)

Usage
  python tools/watch_youtube.py <url-or-id> [--frames 12] [--out DIR]
                               [--whisper base] [--cookies cookies.txt]
                               [--lang en] [--no-video] [--max-seconds N]

Notes
  * YouTube blocks anonymous downloads from many datacenter IPs ("Sign in to
    confirm you're not a bot"). If that happens, export cookies from a signed-in
    browser (a Netscape cookies.txt, e.g. via the "Get cookies.txt" extension)
    and pass --cookies. On a normal home connection no cookies are needed.
  * faster-whisper caches models in ~/.cache/huggingface; the first run per model
    downloads it (tiny ~75 MB, base ~145 MB, small ~480 MB).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def video_id(s):
    s = s.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", s):
        return s
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})", s)
    if not m:
        raise SystemExit(f"cannot find a video id in {s!r}")
    return m.group(1)


def oembed(vid):
    url = f"https://www.youtube.com/oembed?url=https://youtu.be/{vid}&format=json"
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.load(r)
    except Exception:
        return {}


def ydl_opts(outdir, cookies, lang):
    o = {
        "outtmpl": os.path.join(outdir, "%(id)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "retries": 3,
        "socket_timeout": 30,
        "ffmpeg_location": ffmpeg_exe(),
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": [lang, lang + ".*", "en", "en.*"],
        "subtitlesformat": "vtt",
    }
    if cookies:
        o["cookiefile"] = cookies
    return o


def parse_vtt(path):
    cues = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    blocks = re.split(r"\n\s*\n", raw)
    for b in blocks:
        lines = [l for l in b.splitlines() if l.strip()]
        if not lines:
            continue
        stamp = next((l for l in lines if "-->" in l), None)
        if not stamp:
            continue
        t0 = stamp.split("-->")[0].strip().split(" ")[0]
        text = " ".join(l for l in lines if "-->" not in l and not l.strip().isdigit())
        text = re.sub(r"<[^>]+>", "", text).strip()
        text = re.sub(r"\s+", " ", text)
        if text:
            cues.append((t0, text))
    # dedupe the rolling captions YouTube auto-subs repeat
    out, prev = [], None
    for t, s in cues:
        if s != prev:
            out.append((t, s))
        prev = s
    return out


def transcribe(audio, model, lang):
    """Decode to 16 kHz mono ourselves (av versions disagree), then transcribe."""
    import numpy as np
    from faster_whisper import WhisperModel

    ff = ffmpeg_exe()
    pcm = subprocess.run([ff, "-v", "error", "-i", audio, "-f", "s16le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True)
    if pcm.returncode != 0 or not pcm.stdout:
        raise RuntimeError(pcm.stderr.decode("utf-8", "replace")[-400:])
    samples = np.frombuffer(pcm.stdout, np.int16).astype(np.float32) / 32768.0

    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(samples, language=lang, vad_filter=True, beam_size=1)
    out = []
    for s in segs:
        mm, ss = divmod(int(s.start), 60)
        out.append((f"{mm:02d}:{ss:02d}.000", s.text.strip()))
    return out


def hhmmss(t):
    t = float(t)
    h, r = divmod(int(t), 3600)
    m, s = divmod(r, 60)
    return f"{h:d}:{m:02d}:{s:02d}" if h else f"{m:d}:{s:02d}"


def contact_sheet(video, out_png, count, ff, columns=4, width=320):
    from PIL import Image

    probe = subprocess.run([ff, "-i", video], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", probe)
    if not m:
        return None
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    tmp = os.path.join(os.path.dirname(out_png), "frame_%02d.png")
    for f in glob.glob(os.path.join(os.path.dirname(out_png), "frame_*.png")):
        os.remove(f)
    times = [dur * (i + 0.5) / count for i in range(count)]
    ims = []
    for i, t in enumerate(times):
        p = tmp % i
        subprocess.run([ff, "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                        "-vf", f"scale={width}:-1", p], capture_output=True)
        if os.path.exists(p):
            ims.append((t, Image.open(p).convert("RGB")))
    if not ims:
        return None
    tw, th = ims[0][1].size
    rows = (len(ims) + columns - 1) // columns
    sheet = Image.new("RGB", (tw * min(columns, len(ims)), th * rows), (255, 255, 255))
    for i, (_, im) in enumerate(ims):
        sheet.paste(im, ((i % columns) * tw, (i // columns) * th))
    sheet.save(out_png)
    return out_png, [(t, hhmmss(t)) for t, _ in ims]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--frames", type=int, default=12)
    ap.add_argument("--out", default=None)
    ap.add_argument("--whisper", default="base")
    ap.add_argument("--cookies", default=None)
    ap.add_argument("--lang", default="en")
    ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--max-seconds", type=float, default=None)
    args = ap.parse_args()

    vid = video_id(args.url)
    outdir = args.out or os.path.join(ROOT, ".preview", "yt", vid)
    os.makedirs(outdir, exist_ok=True)
    ff = ffmpeg_exe()
    url = f"https://www.youtube.com/watch?v={vid}"

    meta = oembed(vid)
    info, video_path = {}, None
    try:
        import yt_dlp
    except ImportError:
        raise SystemExit("yt-dlp missing: ./.venv/bin/pip install -U yt-dlp")

    opts = ydl_opts(outdir, args.cookies, args.lang)
    try:
        with yt_dlp.YoutubeDL({**opts, "skip_download": True}) as y:
            info = y.extract_info(url, download=False) or {}
    except Exception as e:
        print(f"[warn] extraction failed: {str(e).splitlines()[0][:200]}")

    title = info.get("title") or meta.get("title") or vid
    channel = info.get("uploader") or meta.get("author_name") or "?"
    dur = info.get("duration")
    chapters = info.get("chapters") or []

    transcript, source = [], None
    if not info:
        print("[warn] no media/subs available from this network (bot check). "
              "Pass --cookies cookies.txt or run on a normal connection.")

    # captions first
    if info:
        try:
            with yt_dlp.YoutubeDL({**opts, "skip_download": True, "writeautomaticsub": True,
                                   "writesubtitles": True}) as y:
                y.download([url])
            vtts = sorted(glob.glob(os.path.join(outdir, "*.vtt")))
            if vtts:
                transcript = parse_vtt(vtts[0])
                source = os.path.basename(vtts[0])
        except Exception as e:
            print(f"[warn] caption fetch failed: {str(e).splitlines()[0][:160]}")

    # audio + whisper fallback
    if info and not transcript:
        try:
            audio_opts = {**opts, "format": "bestaudio/best", "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": "wav", "preferredquality": "0"}]}
            with yt_dlp.YoutubeDL(audio_opts) as y:
                y.download([url])
            wavs = glob.glob(os.path.join(outdir, "*.wav"))
            if wavs:
                print("[info] transcribing with faster-whisper ...")
                transcript = transcribe(wavs[0], args.whisper, args.lang)
                source = "whisper:" + args.whisper
        except Exception as e:
            print(f"[warn] audio/whisper failed: {str(e).splitlines()[0][:160]}")

    # a low-res copy + frame sheet
    sheet = None
    if info and not args.no_video:
        try:
            vopts = {**opts, "format": "bv*[height<=480]+ba/b[height<=480]/b"}
            if args.max_seconds:
                vopts["download_ranges"] = yt_dlp.utils.download_range_func(
                    None, [[0, args.max_seconds]])
            with yt_dlp.YoutubeDL(vopts) as y:
                y.download([url])
            cands = [p for p in glob.glob(os.path.join(outdir, "*.mp4"))]
            if cands:
                video_path = max(cands, key=os.path.getsize)
                sheet = contact_sheet(video_path, os.path.join(outdir, "sheet.png"), args.frames, ff)
        except Exception as e:
            print(f"[warn] video fetch failed: {str(e).splitlines()[0][:160]}")

    # report
    lines = [f"# {title}", ""]
    lines.append(f"- channel: {channel}")
    if dur:
        lines.append(f"- duration: {dur}s ({hhmmss(dur)})")
    lines.append(f"- video: https://youtu.be/{vid}")
    if source:
        lines.append(f"- transcript source: {source} ({len(transcript)} cues)")
    lines.append(f"- output: {outdir}")
    if chapters:
        lines.append("")
        lines.append("## Chapters")
        for c in chapters:
            lines.append(f"- {hhmmss(c.get('start_time', 0))}  {c.get('title', '')}")
    if transcript:
        lines.append("")
        lines.append("## Transcript")
        step = 40 if len(transcript) > 400 else 1
        for i in range(0, len(transcript), step):
            t, s = transcript[i]
            chunk = " ".join(x[1] for x in transcript[i:i + step])
            lines.append(f"[{t}] {chunk}")
    if sheet:
        lines.append("")
        lines.append(f"## Frames\n{sheet[0]}")
        lines.append("times: " + ", ".join(t for _, t in sheet[1]))
    if info.get("description"):
        lines.append("")
        lines.append("## Description")
        lines.append(info["description"][:4000])

    md = os.path.join(outdir, "watch.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))
    print(f"\nwrote {md}")
    if transcript:
        print(f"transcript words: {sum(len(s.split()) for _, s in transcript)}")


if __name__ == "__main__":
    main()
