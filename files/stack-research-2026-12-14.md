# FSE Website — 2026 Stack & Hosting Research

*Date: 2026-12-14 | Mode: Neutral 2026 market research + FSE-specific audit & fit*

---

## 1. Audit of Current `www.fse-la.com` (Verified 2026-12-14)
- **Current platform:** Wix (`Wix.com Website Builder`, `server: Pepyaka` behind Cloudflare). Homepage HTML payload is >630 KB of minified Wix Thunderbolt JS/CSS/JSON.
- **Sitemap inventory:**
  - **22 marketing/service pages** (`/motorsport`, `/mclaren`, `/porsche`, `/european-exotics`, `/automotivecollisionrepair`, `/detailing-vehicle-protection`, `/fse-performance-shop`, `/brake-mechanical-repair`, `/engine-diagnostics`, `/tire-services`, `/preventive-maintenance`, `/routine-maintenance`, `/tune-up-mechanical-services`, `/why-choose-fse-la`, `/contact-us`, `/blog`, plus legal pages).
  - **314 store products across 35 categories** (IPE exhausts, AutoMods skid plates, McLaren brake pads, FSE merch) + Affirm financing.
  - **18 blog posts** (racing updates stalled since 2024).
- **Implication:** This is **not** a 5-page brochure site. The architecture must handle (1) ultra-fast local SEO & exotic-brand visual polish, (2) high-res car/track photo & video media, (3) 314-SKU e-commerce with Affirm financing, and (4) lead capture for service/collision/arrive-and-drive seats.

---

## 2. Neutral 2026 Market Verdict (Premium Marketing + E-Commerce Stack)

### Winner: **Astro + Cloudflare Workers (Static Assets) + Sanity CMS + Shopify**
- **Wins at:** Best value-to-quality, Core Web Vitals / local SEO, zero bandwidth bill surprises, and AI-agent-friendly Git codebase.
- **Hosting (Cloudflare Workers with Static Assets):**
  - *2026 note:* Cloudflare officially recommends **Workers with Static Assets** (`wrangler.jsonc`) over legacy Cloudflare Pages ([Cloudflare Docs](https://developers.cloudflare.com/workers/static-assets/migration-guides/migrate-from-pages-to-workers/)).
  - **Pricing:** Free tier allows commercial use with **unlimited static bandwidth & requests**; Workers Paid is **$5/mo** (30s CPU limit, generous request bundle). Zero egress fees on R2 storage.
- **Framework (Astro):**
  - Ships **0 KB baseline JavaScript** on marketing/service pages (vs 100–300 KB+ React hydration in Next.js), giving near-instant LCP/INP and 95–100 Lighthouse scores out of the box. Interactive widgets (car inquiry forms, gallery lightboxes, cart drawer) hydrate only as isolated React/Preact "islands."
- **CMS (Sanity):**
  - **Free tier:** Up to **20 user seats**, 2 public datasets, 1M CDN requests/mo ([Sanity](https://www.sanity.io/pricing)). Growth is $15/seat/mo only if private datasets or scheduled publishing are needed. Non-technical staff can update race schedules, blog posts, and car inventory without touching code.
- **E-Commerce (Shopify Basic — `shop.fse-la.com` or Storefront API):**
  - **$29/mo billed annually** ($39/mo monthly), 2.9% + 30¢ via Shopify Payments.
  - Native **Affirm** financing (one-click inside Shopify Checkout), automated US sales tax, shipping labels, and 314-SKU inventory management.
  - *Important constraint:* Shopify does not allow replacing its checkout with raw Stripe Checkout; both native Shopify and Headless Storefront API hand off to Shopify Checkout (where Affirm works natively).

### Runner-Up 1: **Next.js + Vercel Pro + Sanity + Shopify Storefront API**
- **Wins at:** Best if FSE plans to build real **web-app features** (customer login portal, service history, race-seat booking dashboard, custom Year/Make/Model parts configurator).
- **Pricing:** Vercel Hobby is **non-commercial only**; commercial sites require **Vercel Pro at $20/mo per developer seat** + bandwidth/function overages.
- **Trade-off:** Higher recurring cost, vendor lock-in to Vercel for Next.js features (ISR, Image Optimization), and heavier client JS than Astro on marketing pages.

### Runner-Up 2: **Webflow + Shopify (`shop.fse-la.com`)**
- **Wins at:** Zero-developer visual editing if Corey or an internal marketer wants to rearrange page layouts without Git or a developer.
- **Pricing:** Webflow CMS/Business plan (~$23–$49/mo) + Shopify Basic ($29–$39/mo).
- **Trade-off:** Vendor lock-in, clunky multi-person publishing, weaker AI-assisted code development workflow, and slower/heavier output than Astro.

---

## 3. Supporting Infrastructure (2026 Standard)

| Layer | Best-Value Pick | Free Tier / Paid Cost | Alternative |
| :--- | :--- | :--- | :--- |
| **DNS, SSL, WAF, Hosting** | **Cloudflare** (DNS + Workers Static Assets) | **$0/mo** (or $5/mo Workers Paid) | Vercel Pro ($20/mo/seat) |
| **Code & CI/CD** | **GitHub** (private repo + auto-deploy previews) | **$0/mo** | GitLab |
| **Images & Video** | **Cloudflare R2** (raw assets, $0 egress) + **Cloudflare Stream** (or **Mux** for 100k free delivery min/mo) | R2: 10 GB free, then $0.0185/GB; Stream: $5/1k min stored + $1/1k min viewed; Mux: 100k free view min/mo | Bunny.net ($1/mo min, $0.01/GB US) |
| **Forms & Spam** | **Cloudflare Turnstile** + **Resend** | Turnstile: **$0/mo**; Resend: **3,000 emails/mo free** (100/day), then $20/mo | Postmark ($15/mo for 10k, top deliverability) |
| **Analytics** | **Cloudflare Web Analytics** + **GA4** (for Google Ads/local SEO) or **Plausible** | CF Analytics + GA4: **$0/mo**; Plausible: ~$9/mo | PostHog (free tier) |
| **Reviews & Local SEO** | Structured JSON-LD (`AutoRepair` + `SportsTeam`), Google Business Profile sync | **$0/mo** | Birdeye (currently unclaimed) |

---

## 4. Monthly Cost Comparison (USD, Verified Dec 2026)

| Setup | Monthly Cost | Best For |
| :--- | :--- | :--- |
| **Cheapest (No Store / Inquiry-Only)** | **$0–$5/mo** (Astro + Cloudflare Workers + Sanity Free + Turnstile + Resend Free) | If FSE drops the Wix parts store or handles parts via quote forms |
| **Best Value (Full Site + 314-SKU Store + Affirm)** | **$29–$44/mo** (Astro + Cloudflare $0–$5 + Sanity Free + Shopify Basic $29/yr or $39/mo + optional $5 Stream) | **Recommended.** Replaces Wix completely with agency-grade speed, SEO, and real e-commerce |
| **Enterprise / App-Heavy (Vercel + Next.js)** | **$55–$85+/mo** (Vercel Pro $20 + Shopify $29–$39 + Sanity/Mux/Resend) | Only needed if building a customer portal or heavy interactive app |

---

## 5. For FSE: Recommended Architecture & Store Decision

1. **Main Site (`www.fse-la.com`) on Astro + Tailwind CSS + Cloudflare Workers (Static Assets):**
   - Separate clear visual worlds under one brand: **Exotic Auto Center** (service, collision, paint, PPF/wraps) and **FSE Racing** (arrive-and-drive seats, fleet, track days, driver development).
   - 100% URL redirect map (`301`) from all 22 existing Wix pages + 18 blog posts so zero Google SEO equity is lost during cutover.
2. **Parts Store Decision (314 SKUs + Affirm):**
   - **Option A (Fastest & cleanest):** Put the 314-SKU store on **`shop.fse-la.com` powered by Shopify Basic** (styled to match the main site) and link seamlessly from the main Astro nav. Zero custom cart/checkout maintenance; Affirm works in 1 click.
   - **Option B (Unified luxury UX):** Keep **`www.fse-la.com/shop`** inside Astro using **Shopify Storefront API** (custom fast Year/Make/Model fitment filter + cart drawer, redirecting to `checkout.fse-la.com` for Shopify + Affirm checkout).
   - **Option C (Inquiry-only):** If the 314 Wix products don't actually drive online checkout volume, replace with a curated "Performance Parts & Carbon-Ceramic Brakes" catalog with quote requests ($0/mo e-commerce cost).
3. **Media:** Host hero track/shop videos on **Cloudflare Stream** or **Mux** (never raw MP4s on GitHub/Vercel) so 4K exotic/track reels load instantly on mobile without killing Lighthouse scores.

---

## 6. Research Notes / Source Gaps
- Verified via live `fse-la.com` HTTP/sitemap inspection, official Cloudflare/Sanity/Shopify pricing & migration docs (2026), and web practitioner comparisons.
- **Failed sources:** `treg` X search returned HTTP 429 rate-limit / non-JSON on retry, and Arctic Shift Reddit API returned empty results for the `r/webdev` query.
