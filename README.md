# Documentary Studio

This repo is a self-contained studio for making 2D animated "money story" documentaries
(the flat ink-outline, round-head puppet style) with code only — no stock footage, no AI images.

## What is in here

| path | what it is |
|---|---|
| [`skill/`](skill/) | The `reachmora-2d-longform` skill: engine (Python + skia), storyboard format, fonts, example project. This is the video factory. |
| [`style/`](style/) | **How the videos should look**: the style bible plus 15 example frames from the latest video, one per shot kind. |
| [`tools/`](tools/) | Environment setup (ffmpeg, skia GL stubs, ASR model) and the voiceover generator. |
| [`documentaries/`](documentaries/) | Finished deliverables — MP4s with their scripts, storyboards and QA sheets. |

## How to make a video (exact pipeline)

Works on a normal Linux/Mac/Windows box with Python 3.10+ and ffmpeg. In a locked-down sandbox, run
[`tools/setup_sandbox.sh`](tools/setup_sandbox.sh) first (installs deps, vendors a static ffmpeg, builds GL stubs for skia, downloads the 460 MB ASR model) and prefix every engine command with `LD_LIBRARY_PATH=~/.local/skia-stubs`.

```bash
# 0. one-time setup (normal machines: scripts/setup.sh inside the skill folder)
bash tools/setup_sandbox.sh

# 1. write the script -> <project>/script.txt   (one paragraph per line, ~150 words per minute)
#    speech-like sentences, numbers as words, re-hooks every 60-90 s

# 2. voiceover (record your own mp3, or generate one)
python3 tools/inference/tts_voiceover.py <project>/script.txt <project>/voice.mp3 "+6%"

# 3. word-level alignment (prints method=asr matched=NN%; >=85% is good)
cd skill/reachmora-2d-longform
python3 -m engine align /abs/path/<project>

# 4. storyboard -> <project>/story.json   (shot kinds + fields; read skill/references/story-format.md)

# 5. plan check - fix every warning (uncovered sentences, bad cue words, shots < 1.5 s)
python3 -m engine plan /abs/path/<project>

# 6. look check BEFORE rendering - inspect work/sheet_N.jpg, fix labels/faces/cropping
python3 -m engine stills /abs/path/<project>

# 7. render  (1080p ~ 3-4 min per minute of video; --res 720 halves it)
python3 -m engine render /abs/path/<project>

# 8. music + SFX + final MP4
python3 -m engine audio /abs/path/<project>
python3 -m engine final  /abs/path/<project>
# -> <project>/out/<Title>.mp4
```

Step 4 is the only creative coding step: pick shot kinds from
[`skill/references/story-format.md`](skill/references/story-format.md) (wide, closeup, table, counter,
chart, icon, versus, walk, skyline, crowd, map, title) and wire their `at:` cues to words from the script.
His full worked example lives in [`skill/examples/marshmallow/`](skill/examples/marshmallow/).

## How the video should look

Read [`style/STYLE.md`](style/STYLE.md) — one page: the style bible (ink look, puppets, camera, labels,
stamps, numbers, pacing) and 15 reference frames under [`style/frames/`](style/frames/), one per shot kind.
Short version: flat cel-shaded puppets with one thick ink outline, moody night sets or soft cream paper
sets, a camera that never stops pushing in, lime hand-lettered labels, red rubber stamps, every number counted
on screen, and a polaroid ending with the payoff caption.

## Hard rules (from the skill)

- Original characters only — copy the *style*, never a channel's characters or shot list.
- Fact-check true stories; never invent statistics for charts/counters.
- Never edit the voice — the picture aligns to it.
- Contact-sheet the look before the long render; you can't hear audio, so verify via alignment numbers and frame checks.

## Deliverables so far

| video | file | length |
|---|---|---|
| **The Chip King Who Fell for a Spy (32-min documentary) + thumbnail + Short** | [`documentaries/chip-king-32m/`](documentaries/chip-king-32m/) | 31:55 + 0:52 Short |
| The Chip King Who Fell for a Spy (3-min example) | [`documentaries/chip-king/`](documentaries/chip-king/) | 3:42 |
| 60 s — paper-Billions style example | [`documentaries/chip-king-60s/`](documentaries/chip-king-60s/) | 0:59 |
| 60 s — ReachMora skill (reference style) | [`documentaries/reachmora-60s/`](documentaries/reachmora-60s/) | 0:58 |

The 32-minute film (242 MB) is over GitHub's 100 MB push limit, so it ships as 3 re-assemblable parts —
see [`REASSEMBLE.md`](documentaries/chip-king-32m/REASSEMBLE.md); the Shorts, thumbnail and storyboards are in
[`documentaries/chip-king-32m/`](documentaries/chip-king-32m/).

---
Skill credit: `reachmora-2d-longform` by ReachMora (see `skill/CREDITS.md`, fonts under OFL/Apache).
