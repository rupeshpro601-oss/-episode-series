# McMillions: The Man Who Sold Millionaires — 31-minute documentary

The true story of Uncle Jerry — the security officer who ran the McDonald's Monopoly fraud
for over a decade, and the FBI agent who flipped him. Delivered in the PaperBillions TV
style: hand-drawn 2D art, cutout photo faces on paper cutouts, doodle annotations,
and a long-form narrator voice.

The main film is available as a **single full file** via Git LFS:
[`McMillions_The_Man_Who_Sold_Millionaires.mp4`](McMillions_The_Man_Who_Sold_Millionaires.mp4)
(232 MB — open the file page and use the "Download raw file" button while logged in;
Git LFS has a bandwidth quota, so parts remain as fallback). If it is unavailable, use the
3 numbered parts — see [`REASSEMBLE.md`](REASSEMBLE.md) to rebuild it with one command.

## Files

| file | what it is |
|---|---|
| [`McMillions_The_Man_Who_Sold_Millionaires.mp4`](McMillions_The_Man_Who_Sold_Millionaires.mp4) | **The full film as one file — 31:16, 1280x720 (Git LFS)** |
| `*.part` + [`REASSEMBLE.md`](REASSEMBLE.md) | The full film in 3 parts (fallback), voice narration + music + SFX, -14 LUFS |
| [`thumbnail.png`](thumbnail.png) | YouTube thumbnail, 1280x720 (Uncle Jerry closeup + navy text panel) |
| [`script.txt`](script.txt) | Full 6,178-word narration script (cold open + 8 chapters) |

## Shorts (device-ready vertical)

| file | what it is |
|---|---|
| [`shorts/The_McMillions_Short_1080x1920.mp4`](shorts/The_McMillions_Short_1080x1920.mp4) | 67 s, 1080x1920 — title band, letterboxed episode, blurred CTA end card with the film's thumbnail centered and a "31:16" duration badge, "CLICK HERE — TO WATCH THE FULL VIDEO" and a hand-drawn arrow pointing at the linked-video slot below it |
| [`shorts/script.txt`](shorts/script.txt) | ~185-word retelling of the most interesting beat (the switch on highway I-75) |
| [`shorts/The_McMillions_Short_v2_1080x1920.mp4`](shorts/The_McMillions_Short_v2_1080x1920.mp4) | 89 s, 1080x1920 — native full-bleed vertical retelling of the whole arc (hook, Uncle Jerry, the seal switch, the fall) with burned-in captions |
| [`shorts/The_McMillions_Short_v3_1080x1920.mp4`](shorts/The_McMillions_Short_v3_1080x1920.mp4) | 76 s, 1080x1920, 30 fps — native full-bleed 9:16 (ready for YouTube Shorts and Instagram Reels) on the takedown: the informant, the FBI's fake prize-claim trap with trace powder on the winning piece, the August sweep, "FINAL ANSWER" label, burned-in Kalam captions in the lower safe zone, blurred "CHECK OUT MY CHANNEL" end card with thumbnail, "31:16" badge and arrow. The storyboard is composed for the vertical column, so nothing is cut off |
| [`shorts/script_v3.txt`](shorts/script_v3.txt) | ~230-word script for the v3 takedown Short |

Vertical Shorts are composed with [`tools/make_vertical_native.py`](../../../tools/make_vertical_native.py):
center-crop the render to full-bleed 9:16 (the storyboard is composed for that column so nothing
important is cropped), burn caption groups from the project's `timing.json` in the lower safe zone,
and append the CTA end card. The voiceover tool strips `#`-header lines before synthesis so they are
never spoken. The same file uploads as-is to YouTube Shorts and Instagram Reels.

The end card mimics a YouTube suggestion card on purpose: blurred freeze-frame background,
the full video's thumbnail centered with a duration badge, CTA text, and an arrow that points
just below the card — that is where you put the full-length video as a linked video when you
upload the Short.

## YouTube titles

- Full: "McMillions: The Man Who Sold Millionaires \| The McDonald's Monopoly Scam (Full Documentary)"
- Short: "Nobody Won McDonald's Monopoly — One Man Held Every Piece 🍟 Criminals Sold the Wins"
- Short v3: "The FBI Trap That Caught the McDonald's Monopoly Scam 🍟 One Powdered Piece Brought Them All Down"
