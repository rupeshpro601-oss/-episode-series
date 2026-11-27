# 30 Days, 30 Recipes

One dish from a country drawn at random, every day for 30 days — ending with a dinner party serving them all.

Built with the `episode-series` skill (see `skills/episode-series/`).

Also included: the 12 [YouTube skills](https://github.com/ZeroPointRepo/youtube-skills) (`skills/transcript/`, `skills/youtube-full/`, etc.) for pulling transcripts, captions, channel data, and playlists via [TranscriptAPI](https://transcriptapi.com). They need a `TRANSCRIPT_API_KEY` env var to run; `skills/youtube-full/` is the all-in-one if you only keep one.

## Pages

- `day1.html` — Day 1 (Italy), playing `day1.mp4` (intro video, committed in this repo) with a `day1.webm` fallback for browsers that skip mp4. Swap in your own footage any time by replacing those files.
- `template.html` — copy for each new episode and replace `{X}` with the day number (also in `{X-1}` prev link and `day{X}.mp4`).

## Episode workflow

1. Upload the day's video as `day{X}.mp4` (or paste a URL into the `src`).
2. Copy `template.html` to `day{X}.html`, fill in badge/title/premise line.
3. Open `day{X-1}.html` and enable its Next link to `day{X}.html`.
4. With 2+ episodes, add an `index.html` hub listing every day page.
