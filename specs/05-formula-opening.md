# 05 — Formula opening: rotor, wheel, car, track, page

Status: storyboard approved by the owner on 2026-12-16 ("Render the full animation and build it into the draft site"). Replaces the rotor-to-ring opening (specs/02 and the "Transition" part of specs/04). Built by an AI agent.

## Story (clip 7.8 s, then 1.4 s drawn in the browser)
| Time | Picture |
|---|---|
| 0.0 | Only the rotor; lights rush past because the car is already driving |
| 0.1–1.2 | The rotor heats up and turns red |
| 1.1–1.9 | The rim flies in from behind the camera and locks on |
| 1.7–2.4 | The tire goes on |
| 2.3–4.0 | Camera pulls back: the wheel belongs to a formula car at full speed |
| 4.0–5.3 | The car passes, the camera rises behind it; sparks, red light trail |
| 5.3–7.4 | Take-off; the red light runs one lap of the track from the menu |
| 7.5 | The lap lies flat on black, the car is the red point on the start line |
| then | The browser draws the same lap, flies it into the menu, the page appears from the top, the S draws itself, the headline types in |

No landscape, no trees (owner's request). The car is an original design with "FSE LA" on the side, not a copy of a real team's car.

## Files
- `public/media/opening-wide.*` (wide screens) and `opening-tall.*` (upright screens), no sound, each in three formats (AV1, HEVC, H.264; `encode.sh`). A visitor downloads only one file, always under 2 MB. The tall one has its own camera path, it is not a crop.
- `src/components/Intro.astro` picks the clip; `src/scripts/opening.ts` does the hand-over. `WIDE` / `TALL` there must match `SV` / `CY` in `tools/tire-intro/anim.py`.
- `tools/tire-intro/`: Blender 5.3 scene in Python. `anim.py` = timing and camera, `car.py`, `track.py`, `wheel_scene.py`; `full.sh` renders on the MacBook (can be restarted, skips finished frames), `grade_anim.py` grades. `maps.py` makes the textures; `decal.ttf` is Barlow Medium.

## Rules kept
Once per browser session, home page only; `?intro` replays it. Skip button, Esc, scroll or swipe ends it. Not shown with reduced motion or without JavaScript. If the clip cannot start within 2.5 s, the red point drives the lap by itself and the page opens the same way.

## Open
- Not tested on a real phone yet.
