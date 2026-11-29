# watch_youtube

Terminal "watch" tool for YouTube: metadata, chapters, full transcript and a frame
sheet from any video. Built for this repo's research work.

## Install (already done in this workspace)

```bash
python -m pip install -U yt-dlp faster-whisper
```

`ffmpeg` comes from `imageio-ffmpeg` (already a dependency), PIL for the sheet.

## Use

```bash
./.venv/bin/python tools/watch_youtube.py "https://youtu.be/VIDEO_ID" --frames 12
./.venv/bin/python tools/watch_youtube.py VIDEO_ID --whisper small --max-seconds 600
./.venv/bin/python tools/watch_youtube.py VIDEO_ID --cookies cookies.txt
```

Output goes to `.preview/yt/<video_id>/`:

- `watch.md` — title, channel, duration, chapters, timestamped transcript, frame times, description
- `sheet.png` — evenly spaced frames in one contact sheet (so the visuals can be judged)
- `<id>.mp4` — a <=480p copy used for the frames
- `<id>.en.vtt` — captions when YouTube serves them

## Transcript sources, in order

1. Uploaded captions, then auto captions (fast, exact).
2. No captions → audio is downloaded and transcribed locally with Whisper
   (`--whisper tiny|base|small|medium`; base is ~145 MB and about 0.4x realtime on
   this CPU).

## When YouTube says "Sign in to confirm you're not a bot"

That is an IP-level block; it happens on datacenter/cloud networks, not on normal
home connections. Two fixes:

- **Cookies.** Sign in to YouTube in a browser, export a Netscape `cookies.txt`
  (extension: "Get cookies.txt LOCALLY"), put the file in the repo root and run
  with `--cookies cookies.txt`. Never commit it — it is a live session.
- **Run locally.** On a home connection no cookies are needed.

The tool reports this cleanly instead of failing: metadata still comes through, and
`watch.md` says the media was unavailable.

## Verified

- `parse_vtt` on sample cues: exact timestamps and text.
- `contact_sheet` on a local 1080x1920 mp4: 8 frames across the file, correct times.
- `transcribe` (Whisper `base`, CPU int8) on this repo's teaser audio: 15.6 s of
  speech transcribed in 5.7 s, wording correct.
- `oembed` metadata for `_MG4v3foET8`: title/channel correct.
- Known limit: media/captions are blocked from this cloud VM's IP, so watching
  here needs a `cookies.txt`.
