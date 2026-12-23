# 10 · The store behind Purchase

Status: asked for by the owner on 2026-12-23. Built by an AI agent.

Two separate interfaces:

| | Showcase | Store |
|---|---|---|
| Job | Who FSE is, what it does | Choose and ask or buy |
| Pages | `/` (Motorsport story), `/about`, `/social` | `/fse-performance-shop` (Products), `/motorsport` (Motorsport) |
| Moves by | the track at the bottom | normal scrolling |
| Code | `AppLayout.astro`, `src/data/app.ts` | `ShopLayout.astro`, `src/data/shop.ts` |

They share only the FSE mark and Purchase (`top.css`, `purchase.ts`). The track never leads to the store. FSE leads back to the showcase.

**Now (owner, 2026-12-23): empty.** Products and Motorsport under Purchase are buttons that do nothing yet, and their two pages are blank. Do not fill them until the owner asks. The first version (service list with e-mail, rotor list) is in commit `3e8d184`.

Close, Products and Motorsport start on one left line; the longest word ends at the page margin.

`/services` (draft address only) forwards to `/motorsport`.

**Open:** About and Social are empty. Road-car repair, collision and detailing are in neither interface.
