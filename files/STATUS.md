# Status: FSE Website (max 40 lines)

## Open
- 2026-12-14 Project created (`/home/ubuntu/.t3/projects/fse-website`). Audited current `www.fse-la.com` (Wix, 22 pages, 18 blog posts, 314 store SKUs + Affirm).
- 2026-12-14 Stack & hosting research complete: `files/stack-research-2026-12-14.md`.
- 2026-12-14 v0.1 draft built (Astro 7 + Tailwind 4): home, /contact-us, 404, noindex draft, CI deploy workflow. Live (public repo): https://dcheskin.github.io/fse-website/ — repo github.com/dcheskin/fse-website.
- 2026-12-14 Home page redesigned as "Exploded view" (live 3D wheel/brake that comes apart on scroll + animated sections). Spec: `specs/01-motion-concept.md`. Branch `feat/motion-concept`.
- 2026-12-14 Opening sequence (photoreal Blender rotor clip -> glowing ring -> vector FSE logo -> header) merged (PR #2) and live on the draft. Spec: `specs/02-rotor-intro.md`. Blender source + 90 raw frames also on the MacBook in `~/fse-intro/` (30 MB, safe to delete).
- 2026-12-14 Owner rejected the "Exploded view" site ("too AI, too toy"); keeps only the intro. New look "Night garage" (dark, photographic, light type, one red mark) approved from the design canvas https://claude.ai/artifact/Kj4TJGS5dwWQ2qbGuEzVMq and built: 12 pages (home, 3 service, 3 specialist, motorsport, store, journal, contact, 404), big Porsche-style menu, intro in front. Spec: `specs/03-night-garage.md`. 3D wheel, smooth-scroll and custom cursor removed.
- Bottom nav: no capsule or border, just grey line icons over a soft dark fade at the screen bottom, active icon turns white and redraws, small red dot slides under it. Headlines type in letter by letter (after Rauno's "Animated Typing", rauno.me/craft). Source `tools/app-canvas/build.py`; 3D sprite S kept at the top. Social links only to Instagram; Account sign-in is a design, not connected. No site code changed yet.
- 2026-12-15 Owner dislikes the current site ("too many buttons, standard boards, outdated"). Six new interactive concepts (Dial, Index, Heat, X-ray, Sentence, Lap) on canvas https://claude.ai/artifact/FBBSuAMjuyKt8C1kjbH4xg, waiting for a pick. Source `tools/six-concepts/`, preview `files/six-concepts/preview.jpg`. No site code changed.
- 2026-12-16 Owner picked a mix of Dial + Lap: the track as a small map at the bottom, stops = buttons. Four options (Map, Pocket map, Ground, Road) on canvas https://claude.ai/artifact/G4yrmNJYxL2nEJoAWtvfHo, waiting for a pick. Source `tools/track-map/` (photos in `tools/six-concepts/as/`), preview `files/track-map/preview.jpg`.
- 2026-12-16 Owner prefers Pocket map but wanted cleaner UI. Two refined options (Zoom = only part of the track; Compact = tiny track in a light strip) on canvas https://claude.ai/artifact/MmHiidHx5prVJ26zW9R2fY, owner picked **Zoom**. Source `tools/pocket-map/`, preview `files/pocket-map/preview.jpg`.
- 2026-12-16 Zoom built into the site (`feat/track-app`): home, `/motorsport`, `/fse-performance-shop` and new `/social` are one full-screen app with the track as navigation. New opening: rotor -> glowing ring becomes a window -> ring bends into the track. Spec: `specs/04-track-app.md`. Service, specialist, journal and contact pages still exist at their addresses but nothing in the app links to them; their old menu/look is unchanged.
- 2026-12-16 Track app merged (PR #5) and live on the draft.
- 2026-12-17 New opening approved and built (`feat/formula-opening`): rotor heats up at speed -> rim -> tire -> formula car -> take-off -> red light laps the menu track -> track lands in the menu. Separate computer and phone clips, replaces the ring opening. Spec: `specs/05-formula-opening.md`, storyboard `files/tire-intro/storyboard.jpg`, source `tools/tire-intro/`. Raw frames (about 1 GB): MacBook `~/fse-tire/`, VPS `~/fse-render/`; keep until the owner is happy with the clip.
- Still open:
  1. Parts store approach for the 314 SKUs: Shopify subdomain (`shop.fse-la.com`), Headless Shopify inside main site, or drop/quote-only.
  2. Owner review of the new draft pages + the agent-written short labels (list in `specs/03-night-garage.md`). More photos needed: Porsche, European exotics, journal posts reuse shop photos.
  2a. Not moved yet, links open the live site: journal articles, legal pages, store products. Online quote form not wired (contact page = call / email).
  3. New opening + track navigation: test on a real iPhone/Android. Rule-7 exception for the intro clips (each under 2 MB) approved 2026-12-14.
  4. Confirm whether we are keeping `fse-la.com` domain (Cloudflare DNS cutover) and who owns the GitHub/Cloudflare/Shopify accounts (FSE vs Dmitrii).

## Decided
- 2026-12-14 Keep the rotor intro; drop the "Exploded view" look for a mature Porsche-Motorsport-style site.
- Repo public (2026-12-14). Draft hosting: GitHub Pages; launch: Cloudflare. Explainer: `docs/HOW-THIS-WORKS.md`.
- Current Wix site will be replaced; 301 redirect map required for all 22 pages + 18 blog posts to preserve SEO.
