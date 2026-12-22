# 09 · Cyberlag: the logo and Purchase

Status: asked for by the owner on 2026-12-22. Built by an AI agent. References: a menu set in plain semibold words without frames (font: Inter, tight), and "Coin Flip" on recent.design (the idea only, not a copy).

## What you see
- **Purchase** is a plain word: Inter Tight 600, no box. **FSE** is set in the same type, size and baseline, so the two read as one line, on every screen size (`.sb, .pk` in `app.css`, everything follows `--cap`). Products and Services open under it in the same type.
- **Arrival (2.5 s)**: a drilled, vented brake disc spins in like a coin, freezes, tears, and on its last flip is "FSE" in metal, which shrinks into the corner and becomes the logo. Purchase turns in beside it.
- **Opening (0.7 s)**: Purchase flips over and its other side is Close; Products and Services flip in one after the other. Both can be clicked from the first moment. Closing is shorter.
- **Pointing**: the logo does one coin flip, a word leans and slips.

## The lag
1. *Freeze*: the picture holds for a few frames, then jumps to where it should be.
2. *Late bands*: horizontal bands show the body as it was 0.12 s ago.
3. *Materials per band*: polished metal, brake heat (the site's own heat colours), contour lines, characters, solid bar.
4. *Tears and split edges* in FSE red and `--color-ice`.
5. *Tracking marks* follow real points of the letters; the angle and position they show are the true ones.

## How it is made
- `src/scripts/lag-gl.ts`: letters → distance field → solid body, ray-marched in WebGL2 with perspective → second pass for the bands. No library, no video, no images.
- `src/scripts/lag.ts`: choreography. Each act is a pure function of time, so any moment can be reproduced.
- The canvas is only a stand-in. Every act ends pixel for pixel on the real text, which takes over; between acts nothing runs.
- About 10 KB compressed, plus 22 KB for the font. No WebGL2 or reduced motion: the words simply appear.

## Tests
`?shot` in the address exposes `window.__lag`; `__lag.hold(1.2)` freezes the running act at 1.2 s, `__lag.hold()` lets go.

## Still to check
Smoothness on a real iPhone and Android phone; it was only tested in Chromium with software graphics.
