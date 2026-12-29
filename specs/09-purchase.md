# 09 · Purchase: rolling letters

Status: chosen by the owner on 2026-12-22 out of twelve prototypes ("4 Rolling letters"). Built by an AI agent. References: a menu set in plain semibold words without frames (font: Inter, tight) and "Staggered Text" on rauno.me/craft (the idea, not a copy).

- **Purchase** is a plain word: Inter Tight 600, no box. Its capitals are exactly as tall as "FSE" and stand on the same line, on every screen size (`.pk` in `app.css`, everything follows `--mark`). Products, Motorsport and Service open under it in the same type.
- **Rolling**: letters leave upwards and new ones come from below, one after another (34 ms apart), turning like a counter, with a soft blur. Purchase ⇄ Close, then Products, Motorsport and Service. Purchase also rolls in once when the page starts. The words can be clicked from the first moment; a second click halfway turns each letter round where it is.
- **FSE** draws itself line by line on every page load (owner, 2026-12-29; CSS only, `top.css`), after the opening when that plays. Nothing under the pointer or when pressed; reduced motion shows it finished. Only its colour still follows the scene behind it.
- `src/scripts/roll.ts` (about 1 KB) uses the browser's own animations, no library. Reduced motion: the words change without moving.
