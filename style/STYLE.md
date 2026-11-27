# How the videos should look — style guide

Reference implementation: `documentaries/reachmora-60s/The_Chip_King_Who_Fell_for_a_Spy.mp4`.
Example frames: `style/frames/` (one still per shot kind below).

## Style bible (copy when writing storyboards or extending the engine)

- **Look:** flat, cel-shaded 2D cartoon "money-story" documentary. One uniform near-black ink line (#18161B, ~6 px at 1080p) around everything.
- **Characters:** original round-head puppets, generic on purpose (real people get a name tag, never a likeness). Distinct silhouette per character: hair shape + outfit colour. 2–4 recurring characters.
- **Sets:** moody navy night with warm lamp pools, or soft cream day. Office, home, street, boardroom, map, top-down desk. Every set is drawn, never photographic.
- **Camera:** never still — every shot slowly pushes in (zoom ≈ 1.0 → 1.12). Whip-pans only when the place changes.
- **Hand-lettering:** lime/cream pop-in labels (marker font), 1–4 words, max 3 per shot. Red marker rings and rubber stamps (ASSET?, UNPROVEN, REINSTATED) that slam in with a thud and camera shake.
- **Documents:** top-down desk shots with newspapers, letters, receipts sliding in — the go-to shot for evidence.
- **Numbers:** every number in the script gets on screen — a counter (big marker numeral counting up), a chalk chart, or a label.
- **Dialogue:** thought/speech bubbles with icons; a talking character's mouth follows the voiceover.
- **Chapter cards:** black cards with white typed handwriting (0–1 in a 3-min video).
- **Ending:** polaroid — camera flash, frame freezes into a tilted polaroid, red ring around the character, handwritten payoff caption.
- **Sound:** voiceover untouched; original synthesized music bed ducked under speech (−18 to −21 dB during speech), SFX on events (pops, thuds, whooshes, ticks, booms), mastered ≈ −14 LUFS.
- **Pacing:** one shot per 3–8 s; rotate world shots (wide, closeup, walk) with graphics (counter, chart, table, icon); a reaction closeup after every big claim; re-hook every 60–90 s; never two same-kind shots in a row.

## Example frames

| frame | shot kind | what to notice |
|---|---|---|
| 01 | wide | street set at dusk, tag, ONE BOOTH label |
| 02 | closeup | shocked emotion, red SPY STORY label off the open side |
| 03 | counter | big lime marker numeral counting to $5.7T + caption |
| 04 | table | NYT newspaper + photo slide in on the desk, red ring |
| 05 | closeup | lower-third name card (generic puppet, real person) |
| 06 | counter | $4.8B with moneybag icon |
| 07 | icon | warning icon + slammed ASSET? stamp |
| 08 | table | FBI letter with UNPROVEN stamp, NO PROOF label |
| 09 | wide | boardroom, AFFAIR NO. 2 red label, stressed pose |
| 10 | chart | chalkboard line chart, NVIDIA MARKET CAP −$2.7T |
| 11 | closeup | talking puppet delivering the quote, SECOND CHANCES label |
| 12 | wide | REINSTATED green stamp over the day boardroom |
| 13 | counter | +$950B IN ONE DAY · A RECORD |
| 14 | icon | big house icon YOUR INDEX FUND + YOU PAID red label |
| 15 | polaroid | flash, tilted polaroid, THE BOOTH IS BACK. handwritten |
