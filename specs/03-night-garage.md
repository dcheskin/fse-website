# 03 — "Night garage" redesign

Owner decision 2026-12-14: the "Exploded view" site (spec 01) felt "too AI, too toy". Keep the rotor
intro (spec 02), replace everything else with a mature, quiet look in the spirit of Porsche Motorsport,
Jaguar Racing and landonorris.com. Approved from the design canvas:
https://claude.ai/artifact/Kj4TJGS5dwWQ2qbGuEzVMq

## Look
- Near-black ground, FSE's own photos edge to edge, large light headlines in sentence case.
- One white button per view for the main action; a glass button for the second one.
- Red only in the logo and small marks (the dot before a label). Never a background.
- Font: Barlow 300 / 400 / 500, self-hosted. Tokens: `src/styles/global.css` `@theme`.
- Motion is slow and rare: the intro, sections fading up once, a slow zoom on photo hover. No smooth-scroll
  library, no custom cursor, no 3D.

## Pages (all keep the live Wix slugs)
| Page | File | Words come from |
|---|---|---|
| Home (plays the intro) | `src/pages/index.astro` | page file + `src/config/site.ts` |
| Tune-up, Collision, Detailing | `src/layouts/ServiceLayout.astro` | `src/data/services.ts` |
| McLaren, Porsche, European exotics | `src/layouts/SpecialistLayout.astro` | `src/data/specialists.ts` |
| Motorsport | `src/pages/motorsport.astro` | `src/data/motorsport.ts` |
| Store | `src/pages/fse-performance-shop.astro` | `src/data/store.ts` |
| Journal | `src/pages/blog.astro` | `src/data/journal.ts` |
| Contact | `src/pages/contact-us.astro` | `src/config/site.ts` |

Photos and their alt text: `src/data/photos.ts`. Big menu content: `src/data/menu.ts`.

## Big menu
`src/components/MenuOverlay.astro`: a `<dialog>` with five large section names on the left and an
accordion of photo cards on the right (modelled on the Porsche Motorsport menu). Script in
`src/scripts/site.ts`. Without JavaScript the menu button jumps to the links in the footer.

## Not moved yet (links open the live site)
- Store products, cart and checkout: category links go to `www.fse-la.com/category/...`.
- Journal articles: each card opens the post on the live site.
- Legal pages in the footer.
- Online quote form: contact page offers call / email until the form is wired (high-risk change, own PR).

## Copy
Page text is taken from the live site (2026-12-14). Agent-written short labels, to be approved by the owner:
"Furnace / CNC machining / Measurement", "Machined in our shop / Road / Off-road", "Talk to us about your
car.", "Tell us the year, make and model of your car and what it needs.", "More services", "Shop by
category", "Read the story", "All stories", menu group names, and page meta titles/descriptions that
differ from the live ones.
