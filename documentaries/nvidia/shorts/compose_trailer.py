#!/usr/bin/env python3
"""Compose Nvidia Trailer: 1080p master -> full-bleed 9:16 + chunked captions + CTA end card."""
import json, re, subprocess, os

P = "/workspace/nvidia-short4"
REPO = "/workspace/github__rupeshpro601-oss__-episode-series"
FONTS = "/workspace/fonts"
KALAM = f"{FONTS}/Kalam-Bold.ttf"
MARKER = f"{FONTS}/PermanentMarker-Regular.ttf"
FF = os.path.expanduser("~/.local/bin/ffmpeg")
MASTER = f"{P}/out/Nvidia_Trailer.mp4"
THUMB = f"{REPO}/documentaries/nvidia/thumbnail.png"
FINAL = f"{P}/The_Nvidia_Trailer_1080x1920.mp4"

# ---------- 1. caption chunks: 5 words, word-level timing ----------
T = json.load(open(f"{P}/timing.json"))
chunks = []
for s in T["sentences"]:
    ws = s["words"]
    for i in range(0, len(ws), 5):
        grp = ws[i:i + 5]
        t0 = grp[0]["t"]
        if i + 5 < len(ws):
            t1 = ws[i + 5]["t"] - 0.08
        else:
            t1 = s["end"] + 0.25
        text = " ".join(w["w"] for w in grp)
        chunks.append((t0, t1, text))

def esc(t):
    t = t.replace("'", "\u2019")
    t = t.replace(":", "\\:")
    return t

dur = T["duration"]
print(f"{len(chunks)} caption chunks, voice {dur:.1f}s")

# ---------- 2. Stickora end card (prebuilt 4.5s) ----------
CTA = f"{P}/endcard.mp4"; CTADUR = 7.0

# ---------- 3. reframe + captions + concat ----------
fd = []
fd.append("[0:v]scale=3413:1920:flags=lanczos,crop=1080:1920,setsar=1,")
for i, (t0, t1, text) in enumerate(chunks):
    fd.append(
        f"drawtext=fontfile={KALAM}:text='{esc(text)}':"
        f"fontsize=58:fontcolor=white:borderw=6:bordercolor=black@0.9:"
        f"box=1:boxcolor=black@0.45:boxborderw=18:"
        f"x=(w-text_w)/2:y=1480:"
        f"enable='between(t,{t0:.2f},{t1:.2f})',")
fd.append("null[v0];[1:v]scale=1080:1920,setsar=1[v1];[v0][v1]concat=n=2:v=1:a=0,format=yuv420p[vout]")
cmd = [FF, "-v", "error", "-y", "-i", MASTER, "-i", f"{P}/endcard.mp4",
       "-filter_complex", "".join(fd), "-map", "[vout]",
       "-map", "0:a", "-af", f"apad=whole_dur={dur + CTADUR:.2f}",
       "-t", f"{dur + CTADUR:.2f}",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20",
       "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", FINAL]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print("FFMPEG STDERR TAIL:", r.stderr[-1500:]); raise SystemExit(1)
print("final ->", FINAL)
