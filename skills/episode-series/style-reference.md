# Style Reference: "Day 1 of 30" Episode Page

Source: the user's Kevin Day 1 page (video embedded as base64, kept out of this
reference for size). Replicate this skeleton and these exact values.

## Skeleton

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Kevin — Day 1 of 30</title>
  <style> /* see values below */ </style>
</head>
<body>
  <main>
    <h1>Day 1 of 30 — Kevin</h1>
    <p>Kevin has 30 days to glow up before prom. This is his starting point.</p>
    <video controls playsinline preload="metadata">
      <!-- source: keep the user's video tag/source verbatim, e.g. src or base64 -->
    </video>
  </main>
</body>
</html>
```

## Exact CSS values

```css
* { box-sizing: border-box; }
body {
  margin: 0; min-height: 100vh; display: grid; place-items: center;
  padding: 24px; background: #101114; color: #f5f5f5;
  font-family: system-ui, -apple-system, Segoe UI, sans-serif;
}
main { width: min(100%, 720px); }
h1 { font-size: clamp(1.3rem, 4vw, 2rem); margin: 0 0 8px; }
p { color: #aaa; margin: 0 0 18px; }
video {
  display: block; width: 100%; max-height: 78vh; background: #000;
  border-radius: 14px; box-shadow: 0 16px 50px #0008;
}
```

## Optional additions used in later pages

Badge (day counter pill):

```css
.badge {
  display: inline-block; padding: 3px 10px; border-radius: 999px;
  background: #1f2128; color: #8ab4ff; font-size: 0.75rem;
  letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 12px;
}
```

Prev/Next nav:

```css
nav { margin-top: 18px; display: flex; gap: 12px; }
nav a {
  flex: 1; text-align: center; padding: 10px; border-radius: 10px;
  background: #1a1c22; color: #f5f5f5; text-decoration: none; font-size: 0.9rem;
}
nav a:hover { background: #24262e; }
nav a.disabled { opacity: 0.35; pointer-events: none; }
```

## Premise-line pattern

One sentence, punchy: "[Name/subject] has [N] days to [goal]. This is [his/her/its/the]
starting point." Later episodes: one line on what happens or what changed that day.
