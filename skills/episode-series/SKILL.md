---
name: episode-series
description: Use when the user uploads or shares a video for their "Day X of 30" episode series and wants the episode page (or next episode, series hub, or full page set) built in that series' style. Trigger phrases include "new episode", "day 7 video", "make my series page", "next episode". The video is provided by the user; the agent does all the rest.
version: 1
sharing: private
aliases:
- main
---

# Episode Series Builder

The user runs an episodic journey series ("Day 1 of 30 — Kevin" style). They upload a
video per episode; you build everything else: the episode page(s), series index, and
linked navigation, always in the established style.

## The style (do not drift from it)

The reference page lives in this Skill directory: [style-reference.md](style-reference.md).
Core traits:

- Full HTML document, dark theme: `background: #101114`, text `#f5f5f5`,
  secondary text `#aaa`, `system-ui, -apple-system, Segoe UI, sans-serif`.
- Body centers a `main` column of `min(100%, 720px)` with 24px padding.
- Optional round badge above the title: pill with `background: #1f2128`,
  light-blue text `#8ab4ff`, uppercase, 0.75rem, letter-spacing 0.08em.
- `h1` = "Day [X] of [N] — [Name]", `font-size: clamp(1.3rem, 4vw, 2rem)`, margin-bottom 8px.
- One punchy premise line under it, colored `#aaa`, margin-bottom 18px.
- `<video controls playsinline preload="metadata">`, width 100%, `max-height: 78vh`,
  black background, `border-radius: 14px`, `box-shadow: 0 16px 50px #0008`.
- Optional Prev/Next `<nav>` of full-width links styled `#1a1c22` with 10px radius;
  disabled links get `opacity: 0.35; pointer-events: none`.

## Video handling

- If the user uploads a video file or an already-working HTML page with the video
  embedded (e.g. the Kevin Day 1 example), reuse that video exactly as given.
  Do NOT rebuild, transcode, or extract the base64 data yourself by hand: search for
  the `<video ...>` tag inside the user's page and keep that tag and its source
  verbatim inside your new page's player styling. If the video is a separate file
  the user mentions, wire the player to that filename (e.g. `src="day3.mp4"`).
- A URL pasted by the user goes straight into `src` or, for platforms, an
  `<iframe>` styled like the video element (same width, radius, shadow).

## What "everything else" means per request

1. **New episode from a video**: create/update `day{X}.html` in the series' canvas or
   folder, same style, updating badge, title, premise line, and prev/next links
   (enable the Prev link pointing at day X-1; leave Next disabled/placeholder until
   the next video arrives).
2. **Series hub** (if more than one episode exists or user asks): `index.html` in the
   same style listing every episode as a card/link, newest or chronological per user
   preference, each linking to its day page.
3. **New series**: ask only for what is missing (name, day count, premise), echo it
   into badge/title/premise, and set up Day 1 plus the episode template.
4. **Consistency check**: when a new episode is added, fix any earlier episode's Next
   link (or the hub list) so navigation is never broken.

Keep everything self-contained: inline CSS, no external scripts, CDNs, or fonts.
The user can upload videos from mobile, so never assume access to their computer:
work only from uploaded files, links, or previously built pages.
