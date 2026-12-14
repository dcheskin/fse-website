# How This Website Works — Plain-English Guide

*For Dmitrii (Technical Director). No code reading needed. Last updated 2026-12-14.*

## 1. The big picture in one paragraph

The website is a folder of text files on GitHub. A tool called **Astro** reads those files
and "bakes" them into finished, plain web pages (HTML) plus optimized photos. Those finished
pages are copied to a free web server (**GitHub Pages** for now; **Cloudflare** at launch). Visitors
download ready-made pages — there is no database or server code running per visit, so the site is
very fast, very cheap, and has almost nothing to hack.

```
You/agent edit files ──► push to GitHub ──► GitHub Actions robot: check + build ──► GitHub Pages (live draft URL)
```

## 2. What each tool does (and why it was picked)

| Tool | Job | Why |
|---|---|---|
| **Astro** | Turns our files into finished web pages at build time | Ships ~0 JavaScript by default → fastest load, best Google scores. Wix homepage is >630 KB of scripts; ours ships 0 KB of JS. |
| **Tailwind CSS** | Styling (colors, spacing, fonts) | All design rules live in one file, so pages stay consistent. |
| **GitHub** | Stores every version of every file | Full history; any mistake can be undone. |
| **GitHub Actions** | Robot that checks + builds on every change | Broken code can't go live: if checks fail, the publish step never runs. |
| **GitHub Pages** | Free hosting for the **draft** | $0. Draft-only: no 301 redirects, no forms, no store. |
| **Cloudflare** *(later, at launch)* | Real hosting on `fse-la.com` | Real 301 redirects (keeps Google rankings), forms, spam protection, free/$5 per month. Same code, ~5-minute move. |

## 3. The folders (what lives where)

| Path | What it is | Who touches it |
|---|---|---|
| `src/config/site.ts` | **Business facts**: phone, address, hours, emails, license #. Change here → every page updates. | You can edit this directly |
| `src/config/nav.ts` | Top menu items | Agent |
| `src/pages/` | One file = one page. `contact-us.astro` → `/contact-us` | Agent |
| `src/components/` | Reusable blocks (header, footer) | Agent |
| `src/layouts/` | The page "frame": SEO tags, header/footer, draft banner | Agent |
| `src/styles/global.css` | **Design tokens**: brand red, background colors, fonts, button styles | Agent (you approve) |
| `src/assets/img/` | Photos. Astro auto-compresses them (e.g. 535 KB → 226 KB WebP) | Agent |
| `public/` | Files copied as-is (favicon) | Agent |
| `specs/` | Written requirements **before** building each feature | You + agent |
| `files/` | Research, plans, STATUS.md (project memory) | You + agent |
| `docs/` | This guide | Agent |
| `.github/workflows/deploy.yml` | The robot's instructions (check → build → publish) | Agent |
| `AGENTS.md` | Permanent rules for every AI agent working on this repo | You approve changes |
| `package.json` / `package-lock.json` | List of tools + exact locked versions (so builds never randomly break) | Agent |

## 4. Safety rules already built in

1. **Draft is invisible to Google.** Every draft page carries `noindex`. The robot *fails the build* if
   that tag is missing, so the draft can never compete with the live fse-la.com in search.
2. **Production switch is explicit.** Only a build with `SITE_ENV=production` removes `noindex`.
3. **Same URLs as today.** `/contact-us` stays `/contact-us` (no `.html`, no trailing slash) — Google keeps its rankings at launch.
4. **No secrets in the repo.** `.env` files are blocked from Git. Static site = no keys to leak today.
5. **No dead ends.** Pages not rebuilt yet link to the live Wix site.

## 5. How a change happens (the loop you run)

1. You describe the change (or it's in `specs/`).
2. Agent edits files on a branch, runs `astro check` + build locally, shows you a preview link.
3. You look at the preview on phone + desktop. Approve or ask for changes.
4. Merge to `main` → robot checks → robot publishes. ~1–2 minutes.
5. Mistake? Revert that one change in GitHub → old version is back.

## 6. What's built (v0.1) vs. not yet

**Built:** homepage (real FSE copy + photos), `/contact-us`, 404 page, header with mobile menu, footer,
Google business data (LocalBusiness schema), sitemap, draft banner, auto-deploy.

**Not yet (needs decisions or Cloudflare):**
- Service / specialist / motorsport pages (22 Wix pages) — next build slices.
- Blog (18 posts) — import later.
- Quote form — needs Cloudflare Worker + Turnstile + Resend (GitHub Pages can't send email).
- Parts store (314 SKUs + Affirm) — waiting on Shopify decision.
- 301 redirect map — done in Phase 2, applied on Cloudflare at launch.
- Brand fonts, final design pass, real partner/certification logos.

## 7. Commands (for agents; you don't need these)

| Command | Does |
|---|---|
| `npm install` | Install tools |
| `npm run dev` | Live-editing preview |
| `npx astro check` | Type check (must be 0 errors) |
| `npm run build` | Build finished site into `dist/` |
| `SITE_ENV=production SITE_URL=https://www.fse-la.com SITE_BASE=/ npm run build` | Launch build (no `noindex`) |
