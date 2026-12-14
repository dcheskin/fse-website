# Status: FSE Website (max 40 lines)

## Open
- 2026-12-14 Project created (`/home/ubuntu/.t3/projects/fse-website`). Audited current `www.fse-la.com` (Wix, 22 pages, 18 blog posts, 314 store SKUs + Affirm).
- 2026-12-14 Stack & hosting research complete: `files/stack-research-2026-12-14.md`.
- 2026-12-14 v0.1 draft built (Astro 7 + Tailwind 4): home, /contact-us, 404, noindex draft, CI deploy workflow. Committed locally; NOT pushed yet.
- Next: decide repo public (free Pages) vs private (GitHub Pro $4/mo) -> create `dcheskin/fse-website`, push, enable Pages.
- Still open:
  1. Parts store approach for the 314 SKUs: Shopify subdomain (`shop.fse-la.com`), Headless Shopify inside main site, or drop/quote-only.
  2. Confirm whether we are keeping `fse-la.com` domain (Cloudflare DNS cutover) and who owns the GitHub/Cloudflare/Shopify accounts (FSE vs Dmitrii).

## Decided
- Draft hosting: GitHub Pages; launch: Cloudflare. Explainer: `docs/HOW-THIS-WORKS.md`.
- Current Wix site will be replaced; 301 redirect map required for all 22 pages + 18 blog posts to preserve SEO.
