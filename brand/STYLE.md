# STICKORA — house style

The channel's look, locked. Everything here comes from the reference film we studied
(Paper Billions' Nvidia doc) rebuilt with our own characters and palette.

## Frame

- 1080×1920 vertical, 24–30 fps, hard cuts. No fades between scenes.
- One idea per shot. A prop, a face, or a number — never three at once.
- Slow push-in (1.02–1.05×) on the frame that holds; the camera never sits still.
- Cream paper stage (#F3E9D1), deep-green trim bars top and bottom, paper grain over
  everything at ~3%. Same as `documentaries/nick-leeson/shorts/teaser_5s.py`.

## Characters

`brand/characters.py` — one figure, built from traits, drawn in head radii.

- Flat cut-out, soft ink (outline is a darkened tint of the fill, never pure black),
  one warm light pass from the upper left.
- Big head, short body (~4.5 heads tall), mitten hands, no knees or elbows drawn.
- Traits: skin, hair colour, hair style (`short|swept|bob|long|ponytail|receding|bald`),
  beard, glasses, age, suit/blouse/jacket, tie, trousers, shoes.
- Poses: `stand`, `talk`, `point`. Props: `chip`, `cup`, `paper`, `folder`.
- Expressions: `neutral`, `smile`, `smirk`, `talk`, `worry`, `shock`, `angry`, `sad`.
- **Rule: one character per real person.** Reuse them across shots; never invent a
  second look for the same name. New people get added to `CHARACTERS` with a distinct
  silhouette (hair shape + garment colour is enough).

Cast so far: Jensen Huang, Alice Huang, Nick Leeson, the Chairman, the Examiner, the Floor.

## Words on screen

- Titles: Permanent Marker, caps, 2–3 words a line, slight ±2° tilt, red for the turn.
- Captions: Patrick Hand, sentence case, one line, under the action.
- Numbers live in the scene as objects (a stamp, a card, a sticky note), and are always
  converted: `£800m` → "£13 from every person in Britain"; `60,000 chips` → "a car park
  of new cars". A bare figure is a wasted beat.

## Story grammar

1. Open on the strangest true image, not the background. Name the stakes in 20 seconds.
2. Introduce the person before the company: one human detail, drawn as a prop.
3. Explain the machine with a physical metaphor (line cooks, a car park, a lemonade stand).
4. Repeat a phrase as structure — the phrase pays off at the end.
5. Refuse to answer one question on purpose, and ask it again at the end.
6. Last card: the ask, in three words.

## Sound

- One narrator, male, documentary register (edge-tts `en-GB-RyanNeural`), ducked under
  nothing: the bed drops ~8 dB whenever the voice is present.
- Bed: 120 BPM kick + drone, paper whoosh on every cut, ink tick on impacts, one riser
  into the end card. `loudnorm=I=-14:TP=-1.5`.

## Files

- `brand/characters.py` — the cast system (`CHARACTERS`, `render`).
- `brand/cast_sheet.py` — renders `brand/cast_sheet.png`.
- `brand/fonts/` — Permanent Marker, Patrick Hand.
