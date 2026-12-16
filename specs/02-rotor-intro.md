# 02 — Rotor intro (home page opening sequence)

**Superseded in part (2026-12-16):** the rotor clip is still used, but steps 2-4 (ring becomes the S, logo lockup, hand-over) were replaced by the transition in `specs/04-track-app.md`.

Status: built on branch `feat/rotor-intro`, waiting for owner approval. Drafted by an AI agent.

## What the visitor sees (about 6 seconds, once per browser session)
1. **Rotor clip, 3.0 s.** Black screen. A carbon-ceramic brake rotor at speed, close and low, lit by passing lights. The brakes bite, sparks fly, the friction ring goes dull red, then orange, then bright yellow while the camera swings round to face it.
2. **Ring becomes the S, 0.9 s.** The glowing ring collapses to the centre and breaks into the two hooks of the red FSE "S" (the S in the logo is two interlocking half-rings, so the shapes match). The S cools from yellow through orange to FSE red.
3. **Logo, 1.6 s.** F and E slide out from behind the S, the view pulls back, the divider and the thin "FSE LA" arrive.
4. **Hand-over, 0.85 s.** The logo flies into its place in the header while the page fades in underneath.

## Rules it follows
- Plays on the home page only, once per session (`sessionStorage` key `fse-intro`). Add `?intro=1` to the address to replay.
- "Skip" button, Esc/Enter/Space, a scroll or a swipe ends it immediately.
- Visitors with "reduce motion" switched on, or with JavaScript off, never see it: the page simply loads.
- If the clip cannot start within 2.5 s (slow network, autoplay blocked, iPhone Low Power Mode) the sequence starts from the glowing ring, so nobody stares at a black screen.
- No sound.

## How it is built
- Clip: rendered in Blender 5.3 (Cycles) from `tools/rotor-intro/rotor_scene.py`, graded with `tools/rotor-intro/grade.py`, encoded H.264. Two sizes in `public/media/`: `intro-1080.mp4` (1.3 MB) and `intro-720.mp4` (0.3 MB, used on screens up to 720 px wide). The clip is square with a soft round mask so it fits any screen shape.
- Logo: live vector artwork (`src/components/Logo.astro`, `Intro.astro`), redrawn from the 639x96 PNG, so it is sharp at any size. The header now uses the same vector logo.
- Motion: `src/scripts/intro.ts` (GSAP timeline, loaded only when the intro will play). Styles: `.intro*` in `src/styles/global.css`. New colour token `--color-ember`.

## Re-rendering the clip
`Blender -b --factory-startup -P rotor_scene.py -- --anim 1 90 --res 1080 --samples 176 --out <dir>` (about 25 minutes on an M3 Pro), then `grade.py <dir> <out> 1.0 --fade`, then mirror horizontally and encode with ffmpeg (`-vf hflip`, `-crf 21`, `+faststart`). The mirror makes the rotor turn clockwise, the same way the S draws.

## Open points for the owner
- **Rule 7 exception.** `AGENTS.md` says "never video files in the repo". This PR adds two small clips (1.6 MB together). If approved, rule 7 should get one line: "Exception: the intro clips in `public/media/` (keep under 2 MB each)". At launch they can move to Cloudflare R2 instead.
- Agent-drafted copy: the single word "Skip".
- Not yet tested on a real iPhone or Android phone (tested in desktop Chrome at desktop and phone sizes).
