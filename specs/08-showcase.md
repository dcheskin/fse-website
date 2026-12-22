# 08 · Showcase: the scroll story on Motorsport (home)

Status: asked for by the owner on 2026-12-21/22. Built by an AI agent. References from the owner: atlasmotion.com (the drone part, several palettes on one page), a line-art brake drawing on near-black, and a photo of a white McLaren Senna. The owner asked for models made here, without third-party ones.

## The story
One number `q` drives everything (`src/scripts/showcase.ts`):

| q | Screen | Palette |
|---|---|---|
| 0 | Painted sky and the opening line | blue, peach clouds |
| 0 → 1 | View drops to the track, the car drives in from the right and stops, seen from the side | sunset, green, asphalt |
| 1 → 2 | Camera moves in from the side to the front wheel; the real disc turns into its line drawing in the same place | fades to near-black |
| 2 … 7 | Six rotor scenes: F1X, Fiber, Air, Mirror, Heat, Direct | near-black, bone lines; Heat glows orange |

- Wheel, trackpad, swipe, up/down keys, Page keys and Space play it. One swipe moves one scene at most. The scroll always settles on a scene.
- After the last scene the next scroll opens Store. Scrolling back from Store returns to the last scene. Left/right and the menu change pages at any time; tapping Motorsport starts the story again.
- The dot on the menu track rolls forward with the story. While the whole lap is open, the big words step back.
- Reduced motion: scenes switch without movement. No JavaScript: all texts stand under each other. No WebGL2: the texts and the car stay, the rotor drawing is missing.

## How it is made
- **Car**: our own model, written in Python and rendered in Blender Cycles (`tools/senna/`, final frames on the owner's MacBook). 72 transparent stills, 1920 × 1080: 32 for the drive, 40 for the move to the wheel. No badges on the car.
- **Sky and track**: our own terrain, turned into brush strokes by `terrain.py` and `paint.py`. The ground is redrawn in perspective while the camera moves.
- **Rotor**: real 3D lines drawn live (`rotor.py` → `rotor.pack`, `src/scripts/rotor-art.ts`), no library.
- `pack.py` turns the frames into `src/assets/showcase/car/*.avif` and `src/data/showcase-frames.json`. The camera numbers in `showcase.ts` must stay equal to `state()` in `scene.py`.
- Weight: about 2.8 MB in all, loaded only when Motorsport is on screen, coarse frames first. Pictures go through `?url` and a canvas, not `<Image>`, because they are frames of one moving picture.

## Words (`src/data/showcase.ts`)
Facts come from FSE LA's own posts on fse-la.com. **For the owner to check:**
1. Drafted by an agent: the opening line, the six big words, the small labels and the shortening of the texts.
2. "μ 0.511 at 1,468°F" was a development rotor and pad on the dyno, not a production assembly. The text says so; keep it that way.
3. "About 1.5 pounds lighter" compares one uncoated rotor with one factory rotor.
4. The car's shape is recognisably a McLaren Senna. FSE is not McLaren; decide before launch whether this needs permission or a line of small print.

## Tests
`?shot` in the address exposes `window.__story` (`seek(q)`, `at()`, `loaded`) for screenshots and input tests.

## Next
Shop pages behind Purchase: Services = motorsport services, Products = parts. See `specs/07-nardo-stage.md`.
