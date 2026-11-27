# Theranos: The Nine Billion Dollar Lie — 41-minute documentary

The true story of Elizabeth Holmes — the Stanford dropout who promised a blood test that
needed one drop, raised $945 million on a machine that never worked, and the 23-year-old
whistleblower whose math problem brought a $9 billion company down. Delivered in the
PaperBillions TV style: hand-drawn 2D art, puppet characters with identifying features and
name tags, doodle annotations, and a long-form narrator voice.

The film is available as a **single full file** via Git LFS:
[`Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4`](Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4)
(390 MB — open the file page and use the "Download raw file" button while logged in;
Git LFS has a bandwidth quota, so parts remain as fallback). If it is unavailable, use the
numbered parts — see [`REASSEMBLE.md`](REASSEMBLE.md) to rebuild the single file with one command.

## Files

| file | what it is |
|---|---|
| [`Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4`](Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4) | **The full film as one file — 41:21, 1920x1080 (Git LFS)** |
| `Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4.*.part` + [`REASSEMBLE.md`](REASSEMBLE.md) | The full film in 4 parts (fallback), 1920x1080, 390 MB total, voice narration + music + SFX, -14 LUFS |
| [`thumbnail.png`](thumbnail.png) | YouTube thumbnail, 1280x720 (Elizabeth Holmes puppet closeup + navy text panel) |
| [`contact_sheet_1.jpg`](contact_sheet_1.jpg) / [`contact_sheet_2.jpg`](contact_sheet_2.jpg) | QA contact sheets of sample shots (opening + across the film) |
| [`script.txt`](script.txt) | Full 7,855-word narration script (cold open + 11 chapters) |
| [`genstory.py`](genstory.py) | Deterministic storyboard builder → `story.json` (489 shots) |
| [`story.json`](story.json) | The shot-by-shot timeline the engine renders |

## Shorts (device-ready vertical)

| file | what it is |
|---|---|
| [`shorts/Theranos_The_Short_1080x1920.mp4`](shorts/Theranos_The_Short_1080x1920.mp4) | 90 s, 1080x1920, 30 fps — native full-bleed 9:16 (ready for YouTube Shorts and Instagram Reels) suspense retelling: the hook ("For twelve years, this woman scammed the richest men in America... and the thing that finally caught her was a math problem"), the $9B rise, Tyler Shultz printing the emails, the WSJ takedown, the perjury verdict. Burned-in Kalam captions in the lower safe zone, "CHECK OUT MY CHANNEL" end card with the film's thumbnail, "41:21" duration badge and arrow. The storyboard is composed for the vertical column, so nothing is cut off |
| [`shorts/The_Theranos_Short_v2_1080x1920.mp4`](shorts/The_Theranos_Short_v2_1080x1920.mp4) | **83 s, 1080x1920 — second Short, new angle**: "How she fooled the smartest men in the world" — the turtleneck persona, the untouchable board (Kissinger), the doctored demo trick, 41 Walgreens pharmacies, the intern who did the math. All-new script, 23 vertical-composed shots, 5-word burned-in captions timed from word-level ASR, spoken CTA + "CHECK OUT THE FULL STORY" end card with thumbnail, duration badge and arrow |
| [`shorts/script_v2.txt`](shorts/script_v2.txt) | 245-word script for the second Short || [`shorts/script.txt`](shorts/script.txt) | ~273-word suspense script for the Short |
| [`shorts/story.json`](shorts/story.json) | Vertical-composed storyboard (23 shots) |
| [`shorts/thumb.png`](shorts/thumb.png) | The film's thumbnail used on the Short's end card |

Vertical Shorts are composed with [`tools/make_vertical_native.py`](../../../tools/make_vertical_native.py):
center-crop the render to full-bleed 9:16 (the storyboard is composed for that column so nothing
important is cropped), burn caption groups from the project's `timing.json` in the lower safe zone,
and append the CTA end card. The voiceover tool strips `#`-header lines before synthesis so they are
never spoken. The same file uploads as-is to YouTube Shorts and Instagram Reels.

The end card mimics a YouTube suggestion card on purpose: blurred freeze-frame background,
the full video's thumbnail centered with a duration badge, CTA text, and an arrow that points
just below the card — that is where you put the full-length video as a linked video when you
upload the Short.

## Fact base (checked against court records and reporting)

- $945 million raised; peak valuation $9 billion; ~200 tests offered, only 1 (herpes) FDA-cleared
- Walgreens voided 31,000 reports; Safeway paid $350M for 800 store clinics it never got
- Trial: 11 counts guilty + 1 acquittal (January 2022); sentence 135 months (11y3m) + $452M restitution
- Sentencing cut by 12 months in March 2026; halfway house from August 23, 2027; release February 22, 2030
- Sunny Balwani: 12 years 11 months; Tyler Shultz and Erika Cheung blew the whistle; John Carreyrou broke the story in the WSJ

## YouTube titles

- Full: "The 19-Year-Old Who Scammed Silicon Valley for $9 Billion | Theranos (Full Documentary)"
- Short: "She Scammed America's Richest Men With One Drop of Blood 🩸 Then a Math Problem Caught Her"
