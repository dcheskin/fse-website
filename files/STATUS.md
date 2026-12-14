# Status: FSE Website (max 40 lines)

## Open
- 2026-12-14 Project created (`/home/ubuntu/.t3/projects/fse-website`). Audited current `www.fse-la.com` (Wix, 22 pages, 18 blog posts, 314 store SKUs + Affirm).
- 2026-12-14 Stack & hosting research complete: `files/stack-research-2026-12-14.md`.
- 2026-12-14 v0.1 draft built (Astro 7 + Tailwind 4): home, /contact-us, 404, noindex draft, CI deploy workflow. Live (public repo): https://dcheskin.github.io/fse-website/ — repo github.com/dcheskin/fse-website.
- 2026-12-14 Home page redesigned as "Exploded view" (live 3D wheel/brake that comes apart on scroll + animated sections). Spec: `specs/01-motion-concept.md`. Branch `feat/motion-concept`.
- 2026-12-14 Opening sequence built (photoreal Blender rotor clip -> glowing ring -> vector FSE logo -> header). Spec: `specs/02-rotor-intro.md`. Branch `feat/rotor-intro`, PR open, NOT merged: waiting for owner OK. Blender source + 90 raw frames also on the MacBook in `~/fse-intro/` (30 MB, safe to delete).
- Still open:
  1. Parts store approach for the 314 SKUs: Shopify subdomain (`shop.fse-la.com`), Headless Shopify inside main site, or drop/quote-only.
  2. Owner approval of agent-drafted short labels on the home page (list in `specs/01-motion-concept.md`); test smoothness on a real phone.
  3. Rotor intro: approve the look, approve the rule-7 exception (two small video files in the repo), test on a real phone. Then the Porsche-Motorsport-style redesign of header/menu/pages (not started).
  4. Confirm whether we are keeping `fse-la.com` domain (Cloudflare DNS cutover) and who owns the GitHub/Cloudflare/Shopify accounts (FSE vs Dmitrii).

## Decided
- Repo public (2026-12-14). Draft hosting: GitHub Pages; launch: Cloudflare. Explainer: `docs/HOW-THIS-WORKS.md`.
- Current Wix site will be replaced; 301 redirect map required for all 22 pages + 18 blog posts to preserve SEO.
