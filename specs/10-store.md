# 10 · The store behind Purchase

Status: asked for by the owner on 2026-12-23. Built by an AI agent.

Two separate interfaces:

| | Showcase | Store |
|---|---|---|
| Job | Who FSE is, what it does | Choose and ask or buy |
| Pages | `/` (Products: the McLaren and rotor story), `/motorsport-showcase` (Motorsport, empty), `/social` (empty) | `/fse-performance-shop` (Products), `/motorsport` (Motorsport), `/services` (Service, empty) |
| Moves by | the track at the bottom | normal scrolling |
| Code | `AppLayout.astro`, `src/data/app.ts` | `ShopLayout.astro`, `src/data/shop.ts` |

They share only the FSE mark and Purchase (`top.css`, `purchase.ts`). The track never leads to the store. FSE leads back to the showcase.

- **Motorsport**: three groups (Car, Track support, Driver). Tap rows to pick them; a bar offers a ready e-mail to info@ with the list, or a call. Nothing is sent or stored by the site. Speed Rebel opens its own site.
- **Products**: FSE rotors first, then the other categories. Everything opens on the live store until the parts store is decided.
- **Service**: added by the owner on 2026-12-23, empty until they say what goes in.
- `/about` (draft address only) forwards to the home page. Old links such as `/motorsport#fabrication` still land on the right row.

**For the owner to check:** the merge of six services into three groups and the short lines are by an agent, from fse-la.com/motorsport and speed-rebel.com. No prices are shown because none are published.

**Open:** the showcase stops Motorsport and Social, and Service in the store, are empty. Road-car repair, collision and detailing are in neither interface; their old pages still exist at their addresses.
