# AGENTS.md — FSE Website repo rules

Rules for every AI agent working here. Global rules: `~/sys/AGENTS.md`. Plain-English overview: `docs/HOW-THIS-WORKS.md`.

## Project
- New site for FSE LA (exotic car service, collision, parts, motorsport — Irvine, CA), replacing Wix at `www.fse-la.com`.
- Stack: Astro 7 (static output) + Tailwind 4. Draft hosted on GitHub Pages; launch target Cloudflare Workers (Static Assets).
- Plans/research/status: `files/` (`STATUS.md` ≤ 40 lines). Feature specs: `specs/`.

## Hard rules
1. **Business facts only in `src/config/site.ts`.** Never hardcode phone, address, hours, emails or license # in pages.
2. **Links via `url()` from `src/lib/url.ts`.** Never hand-write internal `href="/..."` (base path differs between Pages and production).
3. **Draft stays `noindex`.** Never remove the noindex logic or the CI noindex check. Only `SITE_ENV=production` drops it.
4. **URLs are contracts.** Keep live Wix slugs identical (`/contact-us`, `/mclaren`, `/automotivecollisionrepair`…). No trailing slashes. Any slug change needs a 301 entry in the redirect map.
5. **Real copy only.** No Lorem Ipsum. Copy from live fse-la.com or approved specs; mark anything drafted by an agent in the PR.
6. **Zero JS by default.** Add client JavaScript only for real interactivity, as an Astro island.
7. **Images** go in `src/assets/img/` and render with `astro:assets` `<Image>` with alt text. Never raw `<img>` for photos; never video files in the repo. Exception (owner-approved 2026-12-14): the home intro clips in `public/media/`, under 2 MB each.
8. **No secrets in Git.** Only `.env.example` with variable names. Nothing secret behind `PUBLIC_` prefixes.
9. **Never weaken checks** (CI, `astro check`, noindex test) to make a build pass.
10. **Design tokens only** from `src/styles/global.css` `@theme`. No random hex colors in pages.
11. Work on a branch → PR → CI green → merge. Before saying done: `npx astro check` (0 errors) + `npm run build` + look at the page.

## High-risk changes (need separate review + live test)
Forms, store/checkout, redirects, DNS, anything touching production env or `noindex`.

## Commands
`npm run dev` · `npx astro check` · `npm run build` · `npm run preview`
