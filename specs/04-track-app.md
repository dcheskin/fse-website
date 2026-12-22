# 04 — Track app: Motorsport, Store, Social

> Page content removed for now (2026-12-21, specs/07-nardo-stage.md). Navigation below still applies.

Status: owner picked the "Zoom" concept on 2026-12-16 and asked for three pages only plus a new transition from the rotor. Built by an AI agent.

## Pages
| Stop on the lap | Address | Content |
|---|---|---|
| Motorsport (start line) | `/` and `/motorsport` | Six areas; each opens its full text from the live site (`/motorsport#race-preparation` etc.) |
| Store | `/fse-performance-shop` | Ten categories; each opens the live Wix store in a new tab |
| Social | `/social` (new) | Instagram, Facebook, Yelp: the accounts linked from fse-la.com |

Other pages (service, specialists, journal, contact) still build at their old addresses, but the app does not link to them. Nothing was deleted, so no redirects are needed.

## Transition from the rotor to the page
> Replaced on 2026-12-16 by specs/05-formula-opening.md.

Ideas considered:
1. **Ring becomes the track (built).** The glowing ring turns into the navigation itself, so the opening explains the site.
2. Window only: the page opens inside the ring and the ring flies past the camera. Strong, but the rotor has no link with what follows. Its best part, the window, is used in 1.
3. Previous version: ring becomes the S, full logo, logo flies to the header. About 3 s of logo before any content.
4. Flash or sparks wipe. Generic.

What happens after the 3 s clip (about 2.3 s):
- 0.1 s the hub dissolves and the race car appears inside the glowing ring;
- 0.4 s the window opens to the full screen behind a wave of heat, while the ring thins, drops and bends into the track;
- 1.0 s the S in the corner draws itself and cools from yellow to red;
- 1.2 s the track cools from the far side towards the start line; the last hot point stays as the red dot;
- 2.1 s the real map takes over in the same place, the view dives to the dot and the headline types in.

Plays once per browser session, home page only; `?intro` replays it. Skip button, Esc, scroll or swipe ends it. Not shown with reduced motion or without JavaScript. If the clip cannot start within 2.5 s the ring lights up by itself.

## Navigation
Scroll, swipe, arrow keys, a tap on a name, dragging the names or dragging the dot. Each stop has its own address; browser Back works. Pointing at the track zooms out to the whole lap.

## Code
`src/layouts/AppLayout.astro` (page), `src/data/app.ts` (content), `src/lib/circuit.ts` (track shape, invented, not a real circuit), `src/scripts/app.ts` (navigation), `src/scripts/opening.ts` (transition, one canvas), `src/styles/app.css`, `src/components/Purchase.astro`, `Intro.astro`. GSAP was removed. Without JavaScript the three pages stack and scroll.

## Agent-drafted copy, please check
- Store: "Parts we fit in our own shop" and "Carbon-ceramic rotors developed in-house, plus wheels, exhaust and suspension."
- Social: "Follow the cars through the shop" and "New builds, race days and parts, posted from our shop in Irvine."
- Purchase menu (2026-12-21, replaces the "Talk to us" contact panel): "Purchase", "Products", "Services", "Close".

## Open
- Not tested on a real phone yet.
- The question box only opens the visitor's email app; no form backend.
