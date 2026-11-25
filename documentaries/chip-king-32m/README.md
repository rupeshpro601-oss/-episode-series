# The Chip King Who Fell for a Spy — 32-minute documentary

The main film is too large for a normal git push (242 MB, GitHub blocks files > 100 MB),
so it is attached to the repo's **[GitHub Release `documentaries-v1`](../../releases/tag/documentaries-v1)**.
The Shorts and the thumbnail live in this folder directly.

## Files

| file | what it is |
|---|---|
| *Release asset:* `The_Chip_King_Who_Fell_for_a_Spy_720p.mp4` | **The full film — 31:55, 1280x720, 30 fps**, voice + original music + SFX, -14 LUFS |
| [`thumbnail.png`](thumbnail.png) | YouTube thumbnail, 1280x720 (hero closeup + navy text panel) |
| [`script.txt`](script.txt) | Full 5,950-word narration script (cold open + 8 chapters) |
| [`story.json`](story.json) | 474-shot storyboard that produced the film |
| [`genstory.py`](genstory.py) | The deterministic shot director that wrote story.json from script + timing |
| [`contact_sheet_1.jpg`](contact_sheet_1.jpg), [`contact_sheet_2.jpg`](contact_sheet_2.jpg) | QA contact sheets (mid-frame of each shot) |

## Shorts: "The 11 Days" (device-ready vertical)

| file | what it is |
|---|---|
| [`shorts/The_11_Days_Short_1080x1920.mp4`](shorts/The_11_Days_Short_1080x1920.mp4) | 52 s, 1080x1920 — title band, letterboxed episode, blurred CTA end card with the film's thumbnail centered, "CLICK HERE TO WATCH THE FULL VIDEO" and a hand-drawn arrow pointing at the linked-video slot below it |
| [`shorts/script.txt`](shorts/script.txt) | 133-word retelling of the most interesting beat (the night the board fired him) |
| [`shorts/story.json`](shorts/story.json) | 16-shot storyboard, same art style as the film |

The end card mimics a YouTube suggestion card on purpose: blurred freeze-frame background, the full
video's thumbnail centered with a duration badge, CTA text, and an arrow that points just below the card —
that is where you put the full-length video as a linked video when you upload the Short.

## Why `tools/memory_safe_audio_long.py` exists

`engine audio` builds four full-length stereo float buffers; on a 32-minute timeline that peaked past
6 GB and got OOM-killed. The tool rebuilds the exact same mix in four low-memory stages
(voice / music / SFX / mix) with chunked float32 filtering and overlap-written filter tails, writing
`work/stem_*.wav` + `work/mix_raw.wav`. Then finish with the engine's normal loudness + mux:

```bash
python3 tools/memory_safe_audio_long.py 1 && ... 2 && ... 3 && ... 4
python3 -m engine final <project> --title My_Documentary
```
