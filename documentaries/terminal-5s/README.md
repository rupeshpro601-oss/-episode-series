# The Terminal Man — 5-second micro documentary (Stickora style)

Second micro demo, fully on-format: Stickora palette (dark navy + cream/yellow/red),
unique designed cast, scene variety, safe-zone captions, curiosity-gap ending on the
official brand end card.

Real story: Mehran Karimi Nasseri lost his refugee papers in 1988 and lived in
Paris CDG Terminal 1 for 18 years. Spielberg's *The Terminal* (2004) was based on
his life; he never watched it.

## Files

| File | Role |
|---|---|
| `script.txt` | Beat sheet + cast design sheet (per `brand/CHARACTERS.md` rules: skin hex, hair, era clothing, emotion mapping) |
| `genstory.py` | Renderer: navy-gradient sets, designed characters (not plain silhouettes), Ken Burns, safe-zone captions, end-card compositing, spec-driven thumbnail |
| `demo_5s.mp4` | 9:16, 1080x1920, 30 fps, H.264 yuv420p, `+faststart` |
| `thumbnail.png` | 1280x720 cover built from `thumbnail_spec.json` (hero left / headline panel right, TRUE STORY stamp, FULL FILM badge, nametag) |
| `thumbnail_spec.json` | Thumbnail layout spec — same spec format as the india-feed / nick-leeson packages |
| `stickora_endcard.png` | Official brand end card, composited into beat 5 |
| `SEO.md` | Title options, description, hashtags, pinned comment, structure check |

## The 5 beats

1. **Hook (wide)** — night terminal, departure board. `18 YEARS IN ONE AIRPORT`
2. **Context (closeup)** — the face. `HIS PAPERS VANISHED IN 1988`
3. **Escalation (medium)** — red benches, officer. `NEITHER COUNTRY WOULD TAKE HIM`
4. **Twist setup (detail)** — passport, REFUSE stamp, jet. `HOLLYWOOD MADE HIS STORY A FILM`
5. **Curiosity gap + CTA** — brand end card. `HE NEVER WATCHED THE FILM.`

## Rebuild

```bash
pip install pillow numpy imageio-ffmpeg
python3 genstory.py
```

## Character design sheet (unique to this film — never reused)

- `mehran`: skin `#C9A06A`, grey hair cap + long grey hair + full grey beard
  (`#B8B4AC` / `#949088`), tan long coat `#8A7A5E`, serene expression, silhouette =
  coat + suitcase.
- `officer`: skin `#D9A876`, dark hair, moustache, navy uniform `#26304A` with peaked
  cap, stern expression.
