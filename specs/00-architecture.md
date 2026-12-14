# Spec 00 — Architecture (v0.1, 2026-12-14)

## Decisions locked
- Framework: Astro (static build) + Tailwind CSS 4. Zero client JS by default.
- Draft hosting: GitHub Pages at `https://dcheskin.github.io/fse-website/` (decided 2026-12-14: "start self-hosting on GitHub, figure out the rest later").
- Launch hosting: Cloudflare Workers Static Assets on `www.fse-la.com` (from stack research). Same codebase; switch via env vars `SITE_URL`, `SITE_BASE`, `SITE_ENV`.
- URL style: no trailing slash, no `.html` (matches Wix).

## Open (blocks later slices, not v0.1)
1. Parts store: Shopify subdomain vs headless Shopify vs quote-only (314 SKUs + Affirm).
2. CMS: Sanity (recommended) vs Markdown files in repo for blog/services.
3. Account ownership: GitHub / Cloudflare / Shopify under FSE or Dmitrii.
4. Phase 0 exports still missing: DNS/MX snapshot, GSC/GA4 baselines.

## Environments
| Env | Where | Indexing |
|---|---|---|
| Local | `npm run dev` on VPS | n/a |
| Draft | GitHub Pages | `noindex` + CI check |
| Production | Cloudflare, fse-la.com | indexable, only with `SITE_ENV=production` |

## v0.1 acceptance criteria
- [x] Home page with real copy and photos from live site, h1, CTA to quote + call.
- [x] `/contact-us` with phone, both emails, address, hours, Maps link.
- [x] Header with mobile menu (no JS), footer with NAP + policies.
- [x] LocalBusiness (AutoRepair) JSON-LD, canonical, OG tags, sitemap.
- [x] Draft `noindex` + visible draft banner; production build verified without them.
- [x] `astro check` 0 errors; build passes; CI workflow deploys to Pages on `main`.

## Draft-copy notes (agent-written, needs Corey/Dmitrii approval)
- Homepage service card blurbs (Tune-Up, Collision, Detailing, Motorsport) were summarized by the agent; all other homepage text is from the live site.
