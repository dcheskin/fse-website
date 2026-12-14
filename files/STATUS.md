# Status: FSE Website (max 40 lines)

## Open
- 2026-12-14 Project created (`/home/ubuntu/.t3/projects/fse-website`). Audited current `www.fse-la.com` (Wix, 22 pages, 18 blog posts, 314 store SKUs + Affirm).
- 2026-12-14 Stack & hosting research complete: `files/stack-research-2026-12-14.md`.
- 2026-12-14 v0.1 draft built (Astro 7 + Tailwind 4): home, /contact-us, 404, noindex draft, CI deploy workflow. Live (public repo): https://dcheskin.github.io/fse-website/ — repo github.com/dcheskin/fse-website.
- 2026-12-14 Home page redesigned as "Exploded view" (live 3D wheel/brake that comes apart on scroll + animated sections). Spec: `specs/01-motion-concept.md`. Branch `feat/motion-concept`.
- 2026-12-14 Opening sequence (photoreal Blender rotor clip -> glowing ring -> vector FSE logo -> header) merged (PR #2) and live on the draft. Spec: `specs/02-rotor-intro.md`. Blender source + 90 raw frames also on the MacBook in `~/fse-intro/` (30 MB, safe to delete).
- 2026-12-14 Owner rejected the "Exploded view" site ("too AI, too toy"); keeps only the intro. New look "Night garage" (dark, photographic, light type, one red mark) approved from the design canvas https://claude.ai/artifact/Kj4TJGS5dwWQ2qbGuEzVMq and built: 12 pages (home, 3 service, 3 specialist, motorsport, store, journal, contact, 404), big Porsche-style menu, intro in front. Spec: `specs/03-night-garage.md`. 3D wheel, smooth-scroll and custom cursor removed.
- Still open:
  1. Parts store approach for the 314 SKUs: Shopify subdomain (`shop.fse-la.com`), Headless Shopify inside main site, or drop/quote-only.
  2. Owner review of the new draft pages + the agent-written short labels (list in `specs/03-night-garage.md`). More photos needed: Porsche, European exotics, journal posts reuse shop photos.
  2a. Not moved yet, links open the live site: journal articles, legal pages, store products. Online quote form not wired (contact page = call / email).
  3. Rotor intro: test on a real iPhone/Android. Rule-7 exception for the two intro clips approved 2026-12-14.
  4. Confirm whether we are keeping `fse-la.com` domain (Cloudflare DNS cutover) and who owns the GitHub/Cloudflare/Shopify accounts (FSE vs Dmitrii).

## Decided
- 2026-12-14 Keep the rotor intro; drop the "Exploded view" look for a mature Porsche-Motorsport-style site.
- Repo public (2026-12-14). Draft hosting: GitHub Pages; launch: Cloudflare. Explainer: `docs/HOW-THIS-WORKS.md`.
- Current Wix site will be replaced; 301 redirect map required for all 22 pages + 18 blog posts to preserve SEO.
