# 06 — Dot field: the app without photos

> Replaced on 2026-12-21 by specs/07-nardo-stage.md: the dotted pictures and page texts were removed for now.

Status: asked for by the owner on 2026-12-21 ("this style of background", reference: a dot-matrix map; quality bar: atlasmotion.com; "remove all photos for now, just an app, keep our identity"). Built by an AI agent. Previews: `files/dot-field/preview.jpg`, `preview-phone.jpg`.

## What changed
- **No photos anywhere.** The app background is one canvas of dots on a fixed grid. Older pages (service, specialists, journal, contact) show a plain dot grid where photos were. Photo files stay in `src/assets/img`, but nothing loads them (`src/data/photos.ts` explains how to bring them back). The opening clip stays.
- **Three pictures drawn in dots**, one per page:
  | Page | Picture | Real or invented |
  |---|---|---|
  | Motorsport | The circuit from the menu, with its six areas as points on the lap. Pointing at an area drops a pin and lights the dashed line from the start line; opening an area zooms in. | Invented circuit and hills (same shape as the menu track). |
  | Store | A drilled brake rotor, turning slowly; pointing at a category gives it a push. | Drawing, not a specific FSE part. |
  | Social | The coast from Long Beach to Laguna with a pin on the shop, a 10 km ring, scale bar and north arrow. | Real: open elevation data (`tools/dot-map/bake.py`), towns placed by coordinates. Shop placed from the address to within a few hundred metres. |
- **Services page and Purchase menu (2026-12-21):** the "Talk to us" button and its contact panel became "Purchase" (size and square look of the "Order now" button on atlasmotion.com) with two choices: Products (Store) and Services. Services is a new fourth stop on the track, `/services`: a generic side-view sports car in dots (`src/lib/car.ts`, not a specific make) with three points; each opens a short page (text from the live site) with "Get a quote" to `/contact-us`. Phone, email, address and BAR license are no longer shown inside the app, only on the older pages.
- **Look taken from the reference:** tight capital headlines, small spaced capitals for labels, hairlines under the top bar and down the sides, square corners, numbered lists. **Kept from FSE:** the thin FSE mark, the red dot and track menu, the opening clip, Instrument Sans, all copy and addresses.
- Dots near the pointer light up. Changing page sweeps the new picture in from the side you drive to.

## How it works
`src/scripts/field.ts` draws; `src/data/field.ts` holds what is shown (area positions, towns, map corners); labels and dashed lines are page elements in `src/layouts/AppLayout.astro`. Each picture is two small grey maps: distance to the nearest outline (so outlines stay one dot thick at any zoom) and fill density. The dots fade out where the text starts (`--tx`, set in `src/scripts/app.ts`). Redraws only while something moves; the rotor at half frame rate; nothing moves with reduced motion. Without JavaScript the pages stack over a plain dot grid.

## Please check
- Capital headlines replace the earlier "never all capitals" rule of spec 03 (app pages only).
- New small text written by the agent: "01 / 03" counters, "Irvine, CA · Mon – Fri 10am – 6pm" in the top bar (from `site.ts`), map names (Long Beach, Huntington Beach, Newport Beach, Laguna Beach, Santa Ana Mountains, Catalina), "10 km".
- Services: "Service, repair and protection" and "Maintenance and mechanical repair, collision work, detailing and paint protection, all in our Irvine shop."
- The six motorsport areas sit on an invented lap: decoration, not a claim about a real track.

## Open
- Not tested on a real phone. Frame rate measured only in a headless browser.
- Older pages are photo-less but still in the earlier "Night garage" layout; the app links to them only from Services (details, "Get a quote").
