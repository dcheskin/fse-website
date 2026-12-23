# 07 — Nardo grey, empty stage

Status: asked for by the owner on 2026-12-21 (picked grey no. 4, "Nardo", from the colour previews). Built by an AI agent.

## Now
- The app shows only the logo, the Purchase button and the track menu on a flat sports-car grey (`#929597`) with a soft studio light. Headlines, texts, lists, dotted pictures, the grid and the hairlines are gone.
- The four stops and their addresses stay. Links such as `/services#collision` open the stop itself. Each stop keeps a hidden heading for screen readers.
- The palette is in `src/styles/global.css` and covers the older pages too. The accent is white (`--color-mark`); red stays only in the logo artwork and the opening clip.
- The opening clip is unchanged (black). Its last second flies the lap onto the grey page: the line turns from white to black and the red point turns white.

## Where the removed work is
Commit `847b0de` is the last version with dotted pictures (`src/scripts/field.ts`, `src/lib/car.ts`, `src/data/field.ts`) and page texts (`src/data/app.ts`). Branch `feat/color-looks` has the same pages in every colour that was tried. Texts of the motorsport areas and store categories are still in `src/data/motorsport.ts` and `src/data/store.ts`.

> 2026-12-23: replaced by `specs/08-showcase.md` and `specs/10-store.md`. The stops are now Products, Motorsport, Social.

## Next (the owner's direction)
1. **Showcase**: a full-screen, immersive slide experience moved from the bottom track, quality bar atlasmotion.com. Built, see `specs/08-showcase.md`.
2. **Shop pages, separate from the showcase**: *Services* = motorsport services; *Products* = parts (rotors, exhausts and so on). Purchase will link to these; until then it opens the empty Store and Services stops.
