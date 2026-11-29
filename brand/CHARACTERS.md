# STICKORA — Character Design System (MANDATORY for every documentary)

## Rule 1: New designs every film
Never reuse a previous documentary's cast. Each film gets a fresh CAST sheet built
from that story's real people. No default round-head + black hair + dark outfit fallback.

## Rule 2: Design from the story
Before generating story.json, write a design sheet per key person:
- Age / facial structure -> skin hex, face proportions
- Hairstyle, hair color, hairline, facial hair -> hair, hair_col, moustache, beard
- Era- and profession-accurate clothing -> outfit, color, shirt, tie/bowtie, hat
- Personality -> default expression per scene type
- Recognizable silhouette (e.g., Jensen = black tee; Leeson = loosened tie; Jewish grandmother = bun + dress)

## Rule 3: Available engine parameters (engine/kit.py)
skin (hex or preset + auto shading), outfit: suit|hoodie|tshirt|dress|sweater,
color, shirt, tie, bowtie, hair: slick|short|bun|long|curly|bald|none, hair_col,
glasses, moustache, beard, hat: fedora|cap|none, hat_col, hat_band.
Per-shot: emotion (varies with story beat), talk, face angle, scale.

## Rule 4: Consistency
- WITHIN one film: identical CAST dict everywhere; same face/hair/outfit every scene.
- ACROSS films: zero reuse.

## Rule 5: Scene-based expressions
Never leave a neutral face through the whole film. Map emotions to story beats:
confidence -> success scenes; anxiety -> losses; shock -> scandal reveal;
suspicion -> investigation; frustration -> conflict; sadness -> aftermath.

## Rule 6: Workflow per documentary
1. Research real people -> write cast design sheet (age, hair, era clothing).
2. Build unique CAST dict with distinct silhouettes/colors.
3. Vary emotion in shot plan per story beat.
4. QA: no two characters share hair+outfit+color combo.
