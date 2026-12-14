# 01 — Motion concept: "Exploded view"

Requested by Dmitrii 2026-12-14: the v0.1 home page read as a copy of the Wix site. He asked for an
animation-heavy, detailed home page with a real concept (reference: jaguarracing.com 3D car).

## Concept
The protagonist is a wheel-and-brake corner — the parts FSE actually makes and services (tire,
forged wheel, caliper, carbon-ceramic rotor, hub). It is drawn live in 3D, not a video or image.

1. **Hero** — the assembled corner spins next to the first half of the tagline. Drag to turn it.
2. **Scroll = pit stop** — the corner comes apart one layer per chapter: tire → forged wheel →
   brake (rotor glows, sparks) → back together with the second half of the tagline and the
   warranty / licence / financing figures.
3. **After the stage** — makes marquee, rotor process (pinned text + photo reveals), service bays
   (horizontal scroll on desktop, swipe on phone), forged wheels, "work light" garage CTA, shop
   news, recognitions and partners.

Site-wide chrome: smooth scroll, shift-light scroll progress, custom cursor, magnetic buttons,
film grain, intro rev-counter (home only), header that hides on scroll down.

## Files
- `src/scripts/wheel3d.ts` — the 3D model, built from code (no model file). Loaded only on the
  home page, only after the page is visible.
- `src/scripts/home.ts` — scroll choreography for the home page (`WIDE` / `TALL` keyframes).
- `src/scripts/site.ts` — site-wide chrome and reveal helpers (`data-reveal`, `data-split`,
  `data-clip`, `data-parallax`, `data-count`, `data-scramble`, `data-marquee`, `data-magnetic`,
  `data-tilt`, `data-drift`, `data-cursor`).
- `src/styles/global.css` — tokens and all motion CSS. Colors still come only from `@theme`.

## Rule exceptions (deliberate)
- **Rule 6, "zero JS by default".** This page is the exception, at the owner's request. The cost:
  about 140 KB of script on every page and about 590 KB more on the home page for 3D (before
  compression). The 3D part is loaded lazily and never blocks the text.
- Scripts are plain Astro `<script>` imports, not framework islands — no UI framework was added.

## Fallbacks (must keep working)
- **No JavaScript, or "reduce motion" switched on:** `html.motion` is never set, so every section
  renders as a normal stacked page with all copy and photos visible. No 3D, no pinning.
- **Script fails to start:** after 5 s `html.failsafe` shows all reveal-hidden content.
- Draft `noindex` logic and the CI noindex check are untouched.

## Copy
All business facts come from `src/config/site.ts`. Body copy is from the live fse-la.com.
Agent-drafted short labels (need owner approval before launch): stage rail labels
(Overview / Tire / Forged wheel / Brakes / Assembled), chapter eyebrows ("01 — The tire" …
"04 — Back together"), process step names (Furnace / CNC machining / CMM measuring), HUD
read-outs (Fig., Yaw, Split, RPM), "Drag to turn", and alt text for the new photos.

## Photos
`bay-mechanical`, `bay-collision`, `bay-detailing`, `bay-motorsport` are FSE's own photos taken
from the live fse-la.com.

## Not done yet
- Inner pages (contact, 404) only get the shared chrome, not their own motion design.
- Not yet tested on a real phone for smoothness; only in a headless browser at phone size.
