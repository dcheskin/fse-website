# Professional Website Build & Redesign Execution Plan

**Date:** 2026-12-14  
**Scope:** End-to-end, agency-grade SOP for building or rebuilding a production business website (neutral practitioner standard first; project-specific status for `fse-la.com` in the final section).

---

## Direct Answer: Where to Start

**Start with Phase 0 (Ownership & Baseline Audit) and Phase 1 (Business Goal & Scope Lock) — never with a logo, Figma mockup, or code.**

Across agency workflows (`r/webdev`, `r/web_design`) and SEO post-mortems (`r/SEO`, Hacker News), the two most expensive mistakes are:
1. **Designing before content and structure exist** (forces layout rewrites when real copy and product data arrive).
2. **Rebuilding an existing site without a URL/SEO/DNS baseline** (causes instant organic traffic drops, broken inbound links, or broken company email at cutover).

Every phase below ends with a **Hard Gate**. Do not start the next phase until the current gate is signed off.

---

## The 8-Phase Professional Execution Plan

### Phase 0: Ownership, Access & Baseline Audit *(Skip only for a brand-new domain)*
**Goal:** Know everything you currently have so nothing breaks on launch day.

* **Account & Asset Ownership:** Confirm who owns the domain registrar, DNS host, hosting, CMS, e-commerce platform, analytics (GA4), Google Search Console (GSC), and GitHub repo.
* **DNS & Email Snapshot:** Export the full DNS zone file — specifically **MX, TXT (SPF, DKIM, DMARC)** records — so web cutover never kills company email.
* **Full Site Crawl & Content Inventory:** Crawl the existing site to export every live URL, HTTP status code, title tag, meta description, H1, canonical, and internal link.
* **SEO & Analytics Baseline:** Export last 12 months of GSC clicks/impressions/top pages, GA4 conversions, and external backlinks (identify "money pages" that must not lose equity).
* **Hard Gate:** Complete URL/content inventory spreadsheet + verified access to registrar, DNS, GSC, and analytics.

---

### Phase 1: Discovery, Strategy & Scope Lock
**Goal:** Define what the website is supposed to *do* for the business and freeze boundaries.

* **Primary Business Goals & Conversion Actions:** Define the 1–2 actions that matter (e.g., quote request, booked call, online checkout) and how each will be measured.
* **Target Buyers & Trust Signals:** Identify the 2–3 core buyer types, their top objections, and what proof they need (certifications, case studies, specs, pricing transparency, reviews).
* **Competitor Gap Audit:** Review 3–5 direct competitors for positioning, navigation clarity, trust signals, and conversion friction.
* **Scope & Non-Goals:** Explicitly list what is **in v1** and what is **deferred to v2** (prevents scope creep and endless builds).
* **Tech Stack Decision:** Match stack complexity to actual team/maintenance needs — avoid over-engineering a marketing site with heavy frameworks when a fast static/hybrid stack fits better.
* **Hard Gate:** Signed-off 1-page Project Brief (goals, ICP, v1 scope, stack, owners).

---

### Phase 2: Information Architecture (IA) & URL / Redirect Map
**Goal:** Design the skeleton of the site for both humans and search engines.

* **Sitemap:** Map every page, parent/child hierarchy, top navigation (keep to 5–7 items), utility nav, and footer structure.
* **User Journeys:** Verify a cold visitor can understand what the company does in **<5 seconds** and reach the primary CTA in **<=3 clicks**.
* **URL Preservation & 301 Redirect Map:**
  * **Golden Rule:** Keep high-performing URLs identical whenever possible.
  * Map every changed legacy URL **1-to-1** to its closest contextual equivalent via permanent `301` redirect.
  * **Never** blanket-redirect old pages to the homepage (Google treats this as a Soft 404 and drops rankings).
  * Return `410 Gone` for dead pages with zero traffic, zero backlinks, and no replacement.
  * Prevent redirect chains (`A -> B -> C`) and loops.
* **Hard Gate:** Frozen Sitemap + 1-to-1 URL/301 Redirect Map.

---

### Phase 3: Content-First Copy & Asset Production
**Goal:** Write real copy and gather real media *before* visual design so layouts fit reality.

* **Page-by-Page Copywriting:** Write real headlines, subheads, value propositions, proof blocks, FAQs, and CTAs for all core templates (Home, Service/Product, About, Contact). **Ban Lorem Ipsum** on key templates.
* **SEO Metadata Parity:** Draft or carry over title tags, meta descriptions, H1s, and structured data (LocalBusiness, Product, FAQ, Organization schema).
* **Media & Data Assets:** Collect high-resolution brand photography, product photos, logos, certifications, pricing/SKU CSVs, and legal pages (Privacy Policy, Terms).
* **Hard Gate:** Approved copy doc + organized asset folder for all v1 core pages.

---

### Phase 4: Low-Fidelity Wireframes & Flow Validation
**Goal:** Lock page layout, hierarchy, and conversion flow without getting distracted by colors or fonts.

* **Grayscale Wireframes:** Build structural layouts for core templates (Desktop + Mobile) using the **real copy** from Phase 3.
* **Interactive States:** Define form fields, error/success states, mobile menu behavior, filters, and checkout/quote flows.
* **Hard Gate:** Layout sign-off. After this gate, structural blocks do not move arbitrarily during visual design.

---

### Phase 5: Visual Direction, Design System & High-Fidelity Templates
**Goal:** Apply brand identity systematically so pages look cohesive and code stays clean.

* **Design Tokens / UI Kit:** Define typography scale, color palette (verified for contrast), spacing grid, button states, cards, and form inputs.
* **Key Template Mockups:** Design responsive high-fidelity views (Desktop, Tablet, Mobile) for each unique template — not every individual page.
* **Utility Over Ego:** Prioritize readability, clear visual hierarchy, and fast scanning over heavy animations or decorative gimmicks.
* **Hard Gate:** Visual design approval on core templates + design system tokens.

---

### Phase 6: Development, CMS & Integrations (Staging Environment)
**Goal:** Build the approved templates cleanly on a password-protected or `noindex` staging URL.

* **Repo & Environment Setup:** Git repository, CI/CD preview deploys, environment variables, staging subdomain blocked from indexing (`X-Robots-Tag: noindex`).
* **Component-Based Build:** Implement the design system as reusable components with semantic HTML.
* **CMS & Data Migration:** Configure content models, import blog posts / SKUs / pages, and update all internal links to point directly to final live URLs (zero internal redirects).
* **Integrations:** Wire forms, CRM/email routing, e-commerce/payments, analytics (GA4/GTM), and consent banner if required.
* **Hard Gate:** Feature-complete staging site populated with real content.

---

### Phase 7: Pre-Launch QA, Performance & Compliance Gate
**Goal:** Catch every technical, UX, SEO, and infrastructure failure before touching live DNS.

* **Performance (Core Web Vitals — 75th percentile targets):**
  * **LCP** (Largest Contentful Paint) `<= 2.5s`
  * **INP** (Interaction to Next Paint) `<= 200ms`
  * **CLS** (Cumulative Layout Shift) `<= 0.1`
  * Optimize images (WebP/AVIF, explicit width/height), preload hero/fonts, enable edge caching.
* **Accessibility (WCAG 2.2 Level AA):**
  * Automated scan (`axe-core` / Lighthouse) + manual keyboard-only navigation + screen reader spot check.
  * Check focus appearance, color contrast, alt text, form labels, and `>= 24x24px` interactive target sizes.
* **Cross-Browser & Device QA:** Test Chrome, Safari (macOS + iOS), Firefox, and Android mobile.
* **SEO & Redirect QA:**
  * Verify every `301` redirect resolves in 1 hop to `200 OK`.
  * Verify `sitemap.xml`, `robots.txt`, canonicals, Open Graph tags, and **confirm staging `noindex` will be stripped in production**.
* **DNS Preparation (24–48h Before Launch):**
  * Lower TTL on primary `A` / `AAAA` / `CNAME` records to `300s` (5 minutes).
  * Pre-provision SSL/TLS certificates on the new host.
  * Double-check MX / SPF / DKIM / DMARC records are untouched.
* **Hard Gate:** Zero P0/P1 QA bugs; launch checklist 100% green.

---

### Phase 8: Controlled Launch & 30-Day Post-Launch Monitoring
**Goal:** Cut over cleanly with zero downtime and verify indexing/conversions immediately.

* **Cutover (Low-Traffic Window, Never Friday Afternoon):**
  * Flip DNS records; verify HTTPS + root-to-www (or www-to-root) canonical redirect.
  * Verify production pages return `200 OK` and **do not** carry `noindex`.
* **Immediate Smoke Tests (First 60 Minutes):**
  * Submit real test entries on every contact/quote form and verify email + CRM delivery.
  * Run a live end-to-end checkout test (if e-commerce) and refund it.
  * Spot-check top 20 legacy URLs to confirm 301s work live.
  * Verify GA4/GTM events fire once (no double-counting).
  * Submit the new `sitemap.xml` in Google Search Console.
* **Rollback Insurance:** Keep the old host / DNS snapshot intact for **7–14 days** so you can revert fast if a critical issue appears.
* **Weeks 1–4 Monitoring:** Check GSC daily for 404 spikes, Soft 404s, crawl errors, and indexing drops; patch any missed redirects immediately.

---

## Top 7 Redesign Failure Modes (Practitioner Counter-Evidence)

| # | Failure Mode | Real Impact | Prevention |
|---|---|---|---|
| 1 | Leaving staging `noindex` or `robots.txt: Disallow /` live | Entire site de-indexed within days | Production-only env check + launch-hour header curl |
| 2 | Blanket-redirecting old URLs to `/` | Google flags Soft 404s; organic traffic crashes | 1-to-1 301 map in Phase 2 |
| 3 | Designing with Lorem Ipsum | Layouts break when real copy/specs arrive | Content-first Phase 3 gate |
| 4 | Overwriting MX/TXT records during DNS switch | Company email stops receiving/sending | Export & lock MX/SPF/DKIM/DMARC in Phase 0 |
| 5 | Launching without testing live forms/checkout | Silent lead/revenue loss for weeks | Live end-to-end test in Hour 1 |
| 6 | Over-engineering the tech stack | Slow builds, high maintenance, poor INP/LCP | Match stack to actual content/store needs in Phase 1 |
| 7 | Changing URLs unnecessarily | Unneeded ranking turbulence | Keep working URLs identical whenever possible |

---

## For FSE Website (`fse-la.com`) — Where You Are Right Now

Based on [STATUS.md](/home/ubuntu/.t3/projects/fse-website/files/STATUS.md) and [stack-research-2026-12-14.md](/home/ubuntu/.t3/projects/fse-website/files/stack-research-2026-12-14.md):

* **Phase 0 (Audit):** Partially done — `www.fse-la.com` audited (Wix, 22 pages, 18 blog posts, 314 SKUs + Affirm). **Still needed:** GSC/GA4 baseline export + current DNS/MX snapshot + account ownership confirmation.
* **Phase 1 (Strategy & Stack):** Stack research done; waiting on 3 decisions to lock Phase 1:
  1. Confirm stack (**Astro + Cloudflare Workers + Sanity + Shopify** vs Next.js/Vercel vs Webflow).
  2. Confirm parts store strategy for the 314 SKUs (Shopify subdomain `shop.fse-la.com` vs Headless Shopify vs quote-only).
  3. Confirm domain (`fse-la.com`) & who owns GitHub / Cloudflare / Shopify accounts.
* **Next Immediate Phase After Those 3 Decisions:** Complete Phase 0 exports (URL crawl + DNS/MX snapshot) -> build Phase 2 Sitemap + 1-to-1 301 Redirect Map (22 pages + 18 blog posts + SKU URLs).

---

## Verified Sources & Dates

* **Google Search Central — Site Move with URL Changes** (official docs, verified live 2026-12-14): https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes
* **web.dev — Core Web Vitals (LCP <= 2.5s, INP <= 200ms, CLS <= 0.1)** (official docs, verified live 2026-12-14): https://web.dev/articles/vitals
* **W3C — Web Content Accessibility Guidelines (WCAG) 2.2** (official spec, verified live 2026-12-14): https://www.w3.org/TR/WCAG22/
* **Hacker News — Show HN: A Practical Website Redesign Checklist** (2025-07-23): https://news.ycombinator.com/item?id=44659282
* **Practitioner threads synthesized via web search (2025–2026):** `r/webdev`, `r/web_design`, `r/SEO`, `r/bigseo`, and Hacker News redesign post-mortems covering content-first workflows, 301 redirect traps, staging `noindex` failures, DNS TTL/MX preservation, and avoiding over-engineered stacks.
* **Failed source note:** Arctic Shift Reddit API (`arctic-shift.photon-reddit.com`) returned empty results on direct queries; Reddit practitioner threads were covered via internal web search instead.
