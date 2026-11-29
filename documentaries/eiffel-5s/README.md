# The Man Who Sold the Eiffel Tower — 5-second micro documentary

A tiny, end-to-end example of how every documentary package in this repo is built.
It is the full pipeline compressed to 5 seconds so you can read every piece in one glance.

## What's in the box

| File | Role in the full pipeline |
|---|---|
| `script.txt` | The beat sheet: 5 beats (hook → subject → con → turn → outro), each with visual, caption, and VO. Long docs use the same shape, just 100+ beats. |
| `genstory.py` | The renderer: draws flat-vector Stickora silhouettes (dusk palette), applies Ken Burns motion, safe-zone captions, and encodes with ffmpeg. The bigger projects (see `vibe/nvidia-docu-136c25`, `vibe/theranos-docu-f9961a`) use the same render-then-encode flow. |
| `demo_5s.mp4` | The film: 9:16, 720x1280, 30 fps, H.264 `yuv420p`, `+faststart` for mobile playback. |
| `thumbnail.png` | Frame 1 of the film re-lit as a cover: bold title over the hook scene. |
| `DejaVuSans-Bold.ttf` | Bundled font so the render is reproducible anywhere (same approach as `skill/reachmora-2d-longform/fonts/`). |

## The 5 beats

1. **Hook (0–1s)** — Eiffel Tower at dusk. Caption: `PARIS, 1925`. VO: "He sold the Eiffel Tower. Twice."
2. **Subject (1–2s)** — The con man. Caption: `VICTOR LUSTIG HAD A PLAN`.
3. **Con (2–3s)** — Five dealers, glowing OFFICIAL seal. Caption: `5 DEALERS BOUGHT THE TOWER'S SCRAP`.
4. **Turn (3–4s)** — Banknotes over a wire-transfer receipt. Caption: `TOO EMBARRASSED TO REPORT HIM`.
5. **Outro (4–5s)** — Stickora end card. Caption: `FOLLOW FOR PART 2`.

## Rebuild it

```bash
pip install pillow numpy imageio-ffmpeg
python3 genstory.py
```

No ffmpeg on the system? `imageio-ffmpeg` supplies a static binary automatically, or
point `FFMPEG=/path/to/ffmpeg python3 genstory.py` at your own.

## Where this fits

- Same documentary format: `documentaries/` with script, render script, film, thumbnail, SEO.
- Full-length examples live on the other branches (`nvidia`, `theranos`, `mcmillions`,
  `nick-leeson`, `india-feed`); the 32-minute Chip King cut shows the split-`REASSEMBLE`
  pattern for large films.
